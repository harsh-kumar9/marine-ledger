"""Independently align museum crab barcodes using local dynamic programming."""

from collections import Counter
from xml.etree import ElementTree as ET
from pathlib import Path
import csv, gzip, io

SOURCES = Path(__file__).resolve().parent / "sources"
gb = {
    e.findtext("GBSeq_primary-accession"): e
    for e in ET.fromstring(gzip.decompress((SOURCES / "gb-seqs.xml.gz").read_bytes()))
}
bold = list(
    csv.DictReader(
        io.StringIO(gzip.decompress((SOURCES / "bold.tsv.gz").read_bytes()).decode()),
        delimiter="\t",
    )
)
seq = lambda a: gb[a].findtext("GBSeq_sequence").upper()


def sw(ref, query):
    # Full dynamic programming, free local ends, independent of position assumptions.
    n, m = len(ref), len(query)
    prev = [0] * (m + 1)
    best = (0, 0, 0)
    trace = [bytearray(m + 1)]
    for i in range(1, n + 1):
        cur = [0] * (m + 1)
        moves = bytearray(m + 1)
        x = ref[i - 1]
        for j in range(1, m + 1):
            y = query[j - 1]
            d = prev[j - 1] + (
                2 if x == y else (-2 if x in "ACGT" and y in "ACGT" else 0)
            )
            up = prev[j] - 5
            left = cur[j - 1] - 5
            h = max(d, up, left, 0)
            cur[j] = h
            if h:
                moves[j] = 1 if h == d else 2 if h == up else 3
            if h > best[0]:
                best = (h, i, j)
        trace.append(moves)
        prev = cur
    _, i, j = best
    pairs = {}
    gaps = 0
    while trace[i][j]:
        d = trace[i][j]
        if d == 1:
            pairs[i] = query[j - 1]
            i -= 1
            j -= 1
        elif d == 2:
            i -= 1
            gaps += 1
        else:
            j -= 1
            gaps += 1
    return pairs, gaps


def put(ref, q):
    rc = q.translate(str.maketrans("ACGTN", "TGCAN"))[::-1]
    p, g = sw(ref, q)
    rev, rg = sw(ref, rc)
    return (p, g, "+") if len(p) >= len(rev) else (rev, rg, "-")


ref = seq("KT365693")
cohort = {
    a: seq(a)
    for a, z in gb.items()
    if "Bathynectes maravigna" in z.findtext("GBSeq_definition")
    and ("oxidase" in z.findtext("GBSeq_definition"))
}
extra = {
    r["processid"]: r["nuc"].replace("-", "").upper()
    for r in bold
    if r["species"] == "Bathynectes maravigna" and not r["insdc_acs"]
}
p = {k: put(ref, v) for k, v in (cohort | extra).items()}


def common(ids):
    sites = set.intersection(
        *[
            {i for i, b in p[k][0].items() if b in "ACGT" and ref[i - 1] in "ACGT"}
            for k in ids
        ]
    )
    diffs = [
        (i, ref[i - 1], next(iter({p[k][0][i] for k in ids})))
        for i in sorted(sites)
        if len({p[k][0][i] for k in ids}) == 1 and ref[i - 1] != p[ids[0]][0][i]
    ]
    cnt = Counter(sum(ref[i - 1] != p[k][0][i] for i in sites) for k in ids)
    print(
        len(ids),
        len(sites),
        min(sites),
        max(sites),
        diffs,
        "pairwise_on_complete_sites",
        sorted(cnt.items()),
    )
    return sites, diffs


common(list(cohort))
common(list(extra))
common(list(p))
print(
    "per barcode",
    [
        (k, len(v), g, ori, sum(a != ref[i - 1] for i, a in v.items() if a in "ACGT"))
        for k, (v, g, ori) in p.items()
    ],
)
for a, limit in [
    ("FM208770", 633),
    ("PV138951", 455),
    ("JN800535", 592),
    ("PP118351", 550),
]:
    ref16 = seq("KT365526")[:615]
    pairs, gaps, ori = put(ref16, seq(a)[:limit])
    ss = [(i, b) for i, b in pairs.items() if b in "ACGT" and ref16[i - 1] in "ACGT"]
    print("16S", a, len(ss), sum(b != ref16[i - 1] for i, b in ss), gaps, ori)
