"""Replay the public MEDITS Aegean check. Optional input rebuilds the bounded extract."""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


BASE = Path(__file__).resolve().parent
EXTRACT = BASE / "sources" / "medits-aegean.zip"
KEY = ("year", "month", "day", "vessel", "haul_number")
FISHERY_BIVALVES = {"Dmb", "Emb"}
ECHINODERM_CATEGORIES = {"Dec", "Eec"}


def filter_release(source):
    manifest = json.loads((BASE / "sources.json").read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest["medits_full_archive"]["sha256"]
    with ZipFile(source) as archive, ZipFile(EXTRACT, "w") as target:
        for member in ("TA.csv", "TB.csv"):
            with archive.open("Demersal/" + member) as stream:
                rows = csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig"))
                text = io.StringIO(newline="")
                writer = csv.DictWriter(text, fieldnames=rows.fieldnames, lineterminator="\n")
                writer.writeheader()
                for row in rows:
                    if (row["country"] == "GRC" and row["area"] == "22"
                            and row["year"] in {"2019", "2020", "2021"}
                            and row["name_of_survey"] == "MEDITS"):
                        writer.writerow(row)
                info = ZipInfo(member, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                target.writestr(info, text.getvalue().encode())


def key(row):
    return tuple(row[f] for f in KEY)


def species_code(row):
    return row["genus"] + row["species"]


def summarize():
    with ZipFile(EXTRACT) as archive:
        tables = [list(csv.DictReader(io.StringIO(archive.read(f).decode())))
                  for f in ("TA.csv", "TB.csv")]
    events, records = tables
    catches = defaultdict(list)
    for row in records:
        catches[key(row)].append(row)
    assert {key(row) for row in events} == set(catches)
    assert len(events) == len(catches)
    assert {row["validity"] for row in events} == {"V"}
    rolled = []
    for event in events:
        rows = catches[key(event)]
        bivalves = [r for r in rows if r["catfau"] in FISHERY_BIVALVES]
        stars = [r for r in rows if species_code(r) == "LEPRPHA"]
        abras = [r for r in rows if species_code(r) == "ABRRLON"]
        # Preserve zero- and unidentified-catch records verbatim in the source archive.
        assert all(float(r["nbtot"]) > 0 for r in stars + abras)
        rolled.append({
            **{f: event[f] for f in KEY + ("gear", "shooting_depth", "hauling_depth",
                                             "hauling_duration", "distance", "number_of_the_stratum")},
            "catch_rows": len(rows),
            "star_individuals": sum(int(float(r["nbtot"])) for r in stars),
            "target_bivalve_rows": len(abras),
            "bivalve_codes": [species_code(r) for r in bivalves],
            "other_echinoderm_records": sum(r["catfau"] in ECHINODERM_CATEGORIES
                                            and species_code(r) != "LEPRPHA" for r in rows),
        })
    periods = {}
    for year in sorted({r["year"] for r in rolled}):
        group = [r for r in rolled if r["year"] == year]
        stats = {}
        for group_name, subset in (("all", group),
                                   ("bivalve_recorded", [r for r in group if r["bivalve_codes"]])):
            stats[group_name] = {}
            for star in (True, False):
                pool = [r for r in subset if bool(r["star_individuals"]) == star]
                stats[group_name]["star_recorded" if star else "star_unlisted"] = {
                    "hauls": len(pool),
                    "named_target_bivalve_hauls": sum(bool(r["target_bivalve_rows"]) for r in pool),
                    "any_bivalve_hauls": sum(bool(r["bivalve_codes"]) for r in pool),
                    "class_only_bivalve_code_hauls": sum("BIVAVIA" in r["bivalve_codes"] for r in pool),
                    "with_other_echinoderm_records": sum(bool(r["other_echinoderm_records"]) for r in pool),
                }
        periods[year] = stats
    results = {
        "attribution": "MEDITS, Greece, DCF. DOI 10.2905/ef36af5d-eb4e-4a9f-9513-82a877fe71fe. "
                       "GSA 22, 2019–2021. Haul summaries derived under CC BY-NC-SA 4.0.",
        "TA_rows": len(events), "TB_rows": len(records),
        "distinct_hauls": len(rolled), "gear_counts": dict(Counter(r["gear"] for r in events)),
        "bivalve_record_codes": dict(sorted(Counter(species_code(r) for r in records
                                                    if r["catfau"] in FISHERY_BIVALVES).items())),
        "by_year": periods, "matched_live_effect": None, "confidence_interval": None,
        "hauls": rolled,
    }
    (BASE / "medits-results.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild-from", type=Path, help="Path to the full 2025 JRC archive")
    args = parser.parse_args()
    if args.rebuild_from:
        filter_release(args.rebuild_from)
    digest = json.loads((BASE / "sources.json").read_text())["archives"][EXTRACT.name]["sha256"]
    assert hashlib.sha256(EXTRACT.read_bytes()).hexdigest() == digest
    output = summarize()
    print(output["TA_rows"], "survey hauls,", output["TB_rows"], "catch rows")
