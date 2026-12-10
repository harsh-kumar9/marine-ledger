"""Replay the western museum and barcode study from archived responses."""

import csv
import gzip
import hashlib
import io
import json
import math
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"


def raw(name):
    return gzip.decompress((SOURCES / name).read_bytes())


def data(name):
    return json.loads(raw(name + ".json.gz"))


def rows(name):
    result = data(name)
    assert len(result["results"]) == result.get("total", result.get("count"))
    return result["results"]


def distance(a, b):
    y, x = (math.radians(a[k]) for k in ("decimalLatitude", "decimalLongitude"))
    lat, lon = (math.radians(b[k]) for k in ("decimalLatitude", "decimalLongitude"))
    h = (
        math.sin((y - lat) / 2) ** 2
        + math.cos(y) * math.cos(lat) * math.sin((x - lon) / 2) ** 2
    )
    return round(12742 * math.asin(math.sqrt(h)), 2)


def hauls():
    day = rows("cuba3330")

    def station(r):
        return r.get("otherCatalogNumbers", "").removeprefix("station number=")

    snail = next(r for r in day if r.get("occurrenceID") == "MCZ:Mala:187988")
    corals = rows("cup")
    near = min(corals, key=lambda r: distance(r, snail))
    control = next(r for r in corals if r.get("occurrenceID") == "MCZ:IZ:CNID-3715")
    previous = HERE.parents[1] / "discovery-round-3/atlantis/sources/snail-gbif.json.gz"
    florida = [
        r
        for r in json.loads(gzip.decompress(previous.read_bytes()))["results"]
        if r.get("institutionCode") in ("USNM", "UF")
    ]
    return {
        "day_and_rectangle_rows": len(day),
        "explicit_3330_station_number_field": [
            r["occurrenceID"] for r in day if station(r) == "3330"
        ],
        "cnidarians": [
            {
                "gbif": r["key"],
                "name": r["scientificName"],
                "station_field": station(r),
                "km_from_holotype": distance(snail, r),
            }
            for r in day
            if r.get("phylum") == "Cnidaria"
        ],
        "obis_derivative": [
            (r["occurrenceID"], r["datasetID"], r["scientificName"])
            for r in rows("obis-atl-date")
        ],
        "same_day_target_coral": sum(r.get("speciesKey") == 2259218 for r in day),
        "regional_target_coral_rows": {
            "GBIF": len(corals),
            "OBIS": len(rows("obis-cup")),
        },
        "closest_target_coral": [
            near["key"],
            near.get("eventDate"),
            station(near),
            distance(near, snail),
        ],
        "same_expedition_target_coral": [
            control["key"],
            control["recordedBy"],
            station(control),
            control["eventDate"],
            distance(snail, control),
        ],
        "florida": [
            {
                "gbif": r["key"],
                "catalogue": r["catalogNumber"],
                "remarks": r.get("occurrenceRemarks"),
                "type": r.get("typeStatus"),
                "date": r.get("eventDate"),
                "nearest_cup_coral_km": min(distance(r, c) for c in corals),
            }
            for r in florida
        ],
    }


def museum():
    eastern, western = rows("mara"), rows("long")

    def catalogues(rset):
        return {
            (r["institutionCode"], r["catalogNumber"])
            for r in rset
            if r.get("institutionCode") and r.get("catalogNumber")
        }

    sm = data("si-genus")["response"]
    assert len(sm["rows"]) == sm["rowCount"]
    wanted = {
        r["catalogNumber"].split()[-1]
        for r in eastern
        if r.get("institutionCode") == "USNM"
    }
    titles, alternate, matched = Counter(), {}, set()
    for row in sm["rows"]:
        content = row["content"]
        numbers = {
            v["content"]
            for v in content["freetext"].get("identifier", [])
            if v["label"] == "USNM Number"
        }
        for number in numbers & wanted:
            assert number not in matched
            matched.add(number)
            titles[row["title"]] += 1
            names = content["indexedStructured"]["scientific_name"]
            if any("longispina" in n for n in names):
                alternate[number] = {"title": row["title"], "names": names}
    assert matched == wanted
    tow_sets = {}
    for label, records in [("maravigna", eastern), ("longispina", western)]:
        events = {}
        for record in records:
            if "Bedford" not in record.get("institutionCode", ""):
                continue
            key = record["datasetKey"] + "/" + record["eventID"]
            tow = events.setdefault(
                key,
                {
                    "date": record["eventDate"],
                    "lat": record["decimalLatitude"],
                    "lon": record["decimalLongitude"],
                    "occurrence_ids": [],
                },
            )
            assert tow["date"] == record["eventDate"]
            tow["occurrence_ids"].append(record["occurrenceID"])
        tow_sets[label] = events
    return {
        "bedford_survey_events": tow_sets,
        "bedford_tows_with_both_labels": sorted(
            tow_sets["maravigna"].keys() & tow_sets["longispina"].keys()
        ),
        "western_box_under_eastern_name_GBIF": len(eastern),
        "submitted_names": dict(Counter(r["scientificName"] for r in eastern)),
        "western_box_under_eastern_name_OBIS": len(rows("obis-mara")),
        "under_western_name_GBIF": len(western),
        "overlap_on_institution_and_catalogue": sorted(
            catalogues(eastern) & catalogues(western)
        ),
        "smithsonian_genus_rows": sm["rowCount"],
        "smithsonian_matched": len(matched),
        "smithsonian_titles": dict(titles),
        "also_indexed_under_longispina": alternate,
        "chace_cuba": [
            (r["occurrenceID"], r["otherCatalogNumbers"], r["key"])
            for r in eastern
            if r.get("catalogNumber") in ("CRU-10860", "CRU-10861")
        ],
        "florida_molecular_vouchers": [
            (r["catalogNumber"], r["key"])
            for r in western
            if r.get("institutionCode") == "UF"
            and r.get("catalogNumber") in ("9383-Arthropoda", "15140-Arthropoda")
        ],
        "worms_accepted_id": {
            k: data(k)[0]["valid_AphiaID"]
            for k in ("mara-name", "superba-name", "long-name")
        },
    }


def align(reference, query):
    """Prefer the lowest mismatch rate, then greatest overlap (minimum 300 bp)."""
    best = None
    for strand, s in [
        ("+", query),
        ("-", query.translate(str.maketrans("ACGT", "TGCA"))[::-1]),
    ]:
        for start in range(300 - len(s), len(reference) - 299):
            left, right = max(0, start), min(len(reference), start + len(s))
            overlap = right - left
            differences = sum(
                a != b
                for a, b in zip(reference[left:right], s[left - start : right - start])
            )
            score = (differences / overlap, -overlap)
            if best is None or score < best[0]:
                best = (score, start, s, strand)
    score, start, s, strand = best
    assert score[0] < 0.05 and strand == "+"
    return start, s


def bold_table(name):
    return list(
        csv.DictReader(io.StringIO(raw(name + ".tsv.gz").decode()), delimiter="\t")
    )


def barcodes():
    records = ElementTree.fromstring(raw("gb-seqs.xml.gz")).findall("GBSeq")
    cohort = {}
    for r in records:
        acc = r.findtext("GBSeq_primary-accession")
        desc = r.findtext("GBSeq_definition")
        qualifiers = {
            q.findtext("GBQualifier_name"): q.findtext("GBQualifier_value")
            for q in r.findall(".//GBQualifier")
        }
        if ("(COI)" in desc or "(COX1)" in desc) and (
            qualifiers.get("geo_loc_name") or acc == "PP133839"
        ):
            cohort[acc] = (
                r.findtext("GBSeq_sequence").upper(),
                r.findtext("GBSeq_organism"),
                qualifiers.get("geo_loc_name"),
                qualifiers.get("specimen_voucher"),
            )
    reference = cohort["KT365693"][0]
    aligned = {acc: align(reference, r[0]) for acc, r in cohort.items()}
    east = [
        acc
        for acc, (_, species, _, _) in cohort.items()
        if species == "Bathynectes maravigna"
    ]
    west = [
        acc
        for acc, (_, species, _, _) in cohort.items()
        if species == "Bathynectes longispina"
    ]
    assert west == ["KT365693"]
    left = max(aligned[acc][0] for acc in east + west)
    right = min(aligned[acc][0] + len(aligned[acc][1]) for acc in east + west)

    def window(start, s):
        assert start <= left and start + len(s) >= right
        result = s[left - start : right - start]
        assert set(result) <= set("ACGTN")
        return result

    seqs = {acc: window(*a) for acc, a in aligned.items()}
    florida = seqs[west[0]]
    eastern_window = [seqs[a] for a in east]
    mask = [
        i
        for i in range(right - left)
        if all(s[i] in "ACGT" for s in [florida] + eastern_window)
    ]
    sites = [
        i
        for i, x in enumerate(florida)
        if i in mask and all(s[i] == eastern_window[0][i] != x for s in eastern_window)
    ]

    def diff(a, b):
        return sum(a[i] != b[i] for i in mask)

    bold = bold_table("bold")
    extra = [
        r
        for r in bold
        if r["species"] == "Bathynectes maravigna"
        and r["marker_code"] == "COI-5P"
        and r["insdc_acs"] not in cohort
    ]
    checks = []
    for r in extra:
        s = window(*align(reference, r["nuc"].upper().replace("-", "")))
        assert all(s[i] in "ACGT" for i in mask)
        checks.append(
            {
                "process": r["processid"],
                "specimen": r["sampleid"],
                "country": r["country/ocean"],
                "differences_from_florida": diff(florida, s),
                "matches_all_five": all(s[i] == eastern_window[0][i] for i in sites),
            }
        )
        seqs[r["processid"]] = s
    east_all = eastern_window + [seqs[r["processid"]] for r in extra]
    bins = {}
    for code in ("AAC9108", "AGE8185"):
        members = bold_table(code)
        known = {r["processid"] for r in bold}
        bins[code] = {
            "public_records": len(members),
            "additional_ids": sorted({r["processid"] for r in members} - known),
        }
    return {
        "genbank_genus_nucleotide": len(records),
        "genbank_coi_species_comparison": {"east": len(east), "west": len(west)},
        "one_based_reference_window_inclusive": [left + 1, right],
        "unambiguous_sites_in_window": len(mask),
        "masked_positions": [
            left + i + 1 for i in range(right - left) if i not in mask
        ],
        "positions": [
            {
                "position": left + i + 1,
                "Florida": florida[i],
                "eastern": eastern_window[0][i],
                "piperitus": seqs["PP133839"][i],
                "Florida_codon": reference[
                    (left + i) // 3 * 3 : (left + i) // 3 * 3 + 3
                ],
                "eastern_codons": sorted(
                    {s[i - (left + i) % 3 : i - (left + i) % 3 + 3] for s in east_all}
                ),
            }
            for i in sites
        ],
        "GenBank_reference_placements": {
            a: {
                "reference_start_one_based": p + 1,
                "length": len(s),
                "geo": cohort[a][2],
                "voucher": cohort[a][3],
                "window_differences_from_Florida": diff(florida, seqs[a]),
            }
            for a, (p, s) in aligned.items()
        },
        "BOLD_genus_rows": len(bold),
        "BOLD_nonduplicating_eastern": checks,
        "BOLD_complete_cluster_checks": bins,
        "eastern_pairwise_differences": dict(
            sorted(Counter(diff(a, b) for a, b in combinations(east_all, 2)).items())
        ),
        "eastern_vs_florida_differences": dict(
            sorted(Counter(diff(a, florida) for a in east_all).items())
        ),
        "different_eastern_window_haplotypes": len(
            {tuple(s[i] for i in mask) for s in east_all}
        ),
    }


def main():
    for source in json.loads((HERE / "sources.json").read_text())["files"]:
        assert (
            hashlib.sha256((SOURCES / source["file"]).read_bytes()).hexdigest()
            == source["sha256"]
        ), source["file"]
    result = (
        json.dumps(
            {
                "western_hauls": hauls(),
                "western_crab_labels": museum(),
                "crab_COI": barcodes(),
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    if "--check" in sys.argv:
        if result != (HERE / "results.json").read_text():
            raise SystemExit("Western audit differs from results.json")
        print("Western museum and barcode audit reproduced.")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
