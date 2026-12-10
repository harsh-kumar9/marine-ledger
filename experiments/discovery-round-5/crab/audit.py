"""Audit the archived public crab records, with no network calls or dependencies."""

import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET


HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
OLDER = HERE.parents[1] / "discovery-round-4" / "west" / "sources"
BASES = set("ACGT")
SITES = [231, 306, 444, 513, 546]


def genbank(file):
    with gzip.open(file, "rb") as stream:
        return {e.findtext("GBSeq_primary-accession"): e for e in ET.parse(stream).getroot()}


def local(ref, query, late_gap=False):
    """Smith–Waterman, linear gaps, plus optional alternative alignment of tied indels."""
    trace = [bytearray(len(query) + 1)]
    prev = [0] * (len(query) + 1)
    best_score = end_i = end_j = 0
    for i, a in enumerate(ref, 1):
        cur = [0] * (len(query) + 1)
        moves = bytearray(len(query) + 1)
        for j, b in enumerate(query, 1):
            diagonal = prev[j - 1] + (2 if a == b and a in BASES else -2)
            up, left = prev[j] - 5, cur[j - 1] - 5
            score = cur[j] = max(0, diagonal, up, left)
            if score:
                if late_gap and score == up:
                    moves[j] = 2
                elif score == diagonal:
                    moves[j] = 1
                else:
                    moves[j] = 2 if score == up else 3
            if score > best_score:
                best_score, end_i, end_j = score, i, j
        trace.append(moves)
        prev = cur
    pairs, i, j = [], end_i, end_j
    while trace[i][j]:
        op = trace[i][j]
        pairs.append((i if op != 3 else None, ref[i-1] if op != 3 else "-", query[j-1] if op != 2 else "-"))
        i -= int(op != 3)
        j -= int(op != 2)
    return best_score, list(reversed(pairs))


def reverse(s):
    return s.translate(str.maketrans("ACGT", "TGCA"))[::-1]


def best_orientation(ref, q):
    plus = local(ref, q)
    minus = local(ref, reverse(q))
    return plus if plus[0] >= minus[0] else minus


def summary(aln):
    score, cols = aln
    matches = sum(a == b and a in BASES for _, a, b in cols)
    subs = sum(a in BASES and b in BASES and a != b for _, a, b in cols)
    return {"paired_acgt": matches + subs, "substitutions": subs,
            "gap_columns": sum("-" in [a, b] for _, a, b in cols), "score": score}


def best_window(alignment, n=300):
    scores = [int(a == b and a in BASES) for _, a, b in alignment[1]]
    if len(scores) < n:
        return None
    count = best = sum(scores[:n])
    for i in range(n, len(scores)):
        count += scores[i] - scores[i-n]
        best = max(count, best)
    return best


def family_screen(ref):
    k = 12
    kmers = {ref[i:i+k] for i in range(len(ref)-k+1)}
    hits, family_counts = [], {}
    for file in sorted(SOURCES.glob("*.tsv.gz")):
        count = 0
        with gzip.open(file, "rt") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                count += 1
                q = row["nuc"].upper().replace("-", "")
                passing = []
                for seq in (q, reverse(q)):
                    n = sum(seq[i:i+k] in kmers for i in range(len(seq)-k+1))
                    if n >= 160:
                        passing.append(local(ref, seq))
                if passing:
                    a = max(passing, key=lambda x: x[0])
                    hits.append({key: row[key] for key in ("processid", "family", "identification", "country/ocean", "coord", "insdc_acs", "marker_code")}
                                | {"best_matches_per_300": best_window(a), **summary(a)})
        family_counts[file.name.split(".")[0]] = count
    return {"family_rows": family_counts, "seed_candidates": len(hits), "candidates": hits}


def outgroups(fl, african):
    groups = {name: [] for name in ("Liocarcinus corrugatus", "Necora puber")}
    for f in sorted(SOURCES.glob("*.tsv.gz")):
        with gzip.open(f, "rt") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["species"] in groups and row["marker_code"] == "COI-5P":
                    groups[row["species"]].append(row["nuc"].upper().replace("-", ""))
    rows = {}
    for name, records in {"Bathynectes piperitus": [african], **groups}.items():
        counts = {str(i): Counter() for i in SITES}
        retained = 0
        for q in sorted(set(records)):
            a = best_orientation(fl, q)
            calls = {i: b for i, _, b in a[1]}
            if all(calls.get(i) in BASES for i in SITES):
                retained += 1
                for i in SITES:
                    counts[str(i)][calls[i]] += 1
        rows[name] = {"records":len(records), "distinct_sequences":len(set(records)),
                      "distinct_sequences_complete":retained, "states":counts}
    return rows


def result():
    gb = genbank(OLDER / "gb-seqs.xml.gz")
    def seq(acc):
        return gb[acc].findtext("GBSeq_sequence").upper()
    ref, kc = seq("KT365693"), seq("JN800677")
    screen = family_screen(ref)
    control = genbank(SOURCES / "liocarcinus-mitogenome.xml.gz")["PX672816"]
    geno = control.findtext("GBSeq_sequence").upper()
    controls = {}
    for feat in control.findall(".//GBFeature[GBFeature_key='CDS']"):
        gene = feat.findtext(".//GBQualifier[GBQualifier_name='gene']/GBQualifier_value")
        if gene in ("COX1", "CYTB"):
            start, end = map(int, feat.findtext("GBFeature_location").split(".."))
            controls[gene] = summary(best_orientation(geno[start-1:end], kc))
    ties = []
    for late_gap in (False, True):
        a = local(ref, kc, late_gap)
        m = {i: b for i, _, b in a[1] if i}
        ties.append({"alignment_score": a[0], "sites": [m.get(i) for i in SITES],
                     "Florida_ref_220_240":ref[219:240], "KC_at_220_240": "".join(m.get(i,"?") for i in range(220,241))})
    # Crop multi-feature records to the annotated rRNA; an accession can also encode other genes.
    tests = {"FloridaCOI": (ref,kc), "IrishCOI": (seq("JQ305966"),kc),
             "GuineaBissauCOI": (seq("PP133839"),kc), "AlboranH3": (seq("FM208814"),seq("JN800691")),
             "Florida16S": (seq("KT365526")[:615],seq("JN800535")),
             "Alboran16S": (seq("FM208770")[:633],seq("JN800535")),
             "Naples16S": (seq("PV138951")[:455],seq("JN800535")),
             "Florida28S": (seq("KT365627"),seq("JN800653"))}
    mirror = next(r for r in csv.DictReader(gzip.open(SOURCES/"Polybiidae.tsv.gz","rt"),delimiter="\t") if r["insdc_acs"]=="JN800677")
    return {"outgroup_calls": outgroups(ref, seq("PP133839")), "family_screen": screen, "mitogenome_PX672816_controls": controls, "KC_reference_positions": SITES,
            "KC_tied_alignments":ties, "independent_marker_comparisons":{k:summary(best_orientation(*v)) for k,v in tests.items()},
            "KC_28S_records_identical":seq("JN800653")==seq("JN800629"),
            "KC_body": {k:mirror[k] for k in ("processid","museumid","country/ocean","coord","inst","marker_code","insdc_acs")},
            "BOLD_sequence_equals_KC_primary":mirror["nuc"].upper()==kc}


if __name__ == "__main__":
    computed = result()
    if "--check" in sys.argv:
        assert computed == json.loads((HERE/"results.json").read_text()), "Crab results changed"
        print("Archived crab comparisons match.")
    else:
        print(json.dumps(computed, indent=2))
