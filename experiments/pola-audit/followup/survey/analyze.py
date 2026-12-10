"""Replay the independent Aegean event-archive checks using Python 3."""

import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile


BASE = Path(__file__).resolve().parent
SOURCES = BASE / "sources"
TARGETS = {"bivalve": 141434, "star": 124226}


def tabular(archive, member):
    with archive.open(member) as stream:
        return list(csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig"),
                                   delimiter="\t", quoting=csv.QUOTE_NONE))


def aphia(row):
    return int(row["scientificNameID"].rsplit(":", 1)[1])


def unique_index(rows, field):
    result = {row[field]: row for row in rows}
    assert len(result) == len(rows), field
    return result


def survey(name, accepted_ids, classifications):
    with ZipFile(SOURCES / (name + ".zip")) as archive:
        records = tabular(archive, "occurrence.txt")
        unique_index(records, "occurrenceID")
        assert {r["occurrenceStatus"] for r in records} == {"present"}
        measures = unique_index(tabular(archive, "extendedmeasurementorfact.txt"), "occurrenceID")
        assert set(measures) == {r["occurrenceID"] for r in records}
        groups = defaultdict(list)
        for r in records:
            groups[r["eventID"]].append(r)
        if name == "kyklades":
            events = unique_index(tabular(archive, "event.txt"), "eventID")
            assert set(events) == set(groups)
        else:
            events = {k: rows[0] for k, rows in groups.items()}
            for rows in groups.values():
                for field in ("eventDate", "decimalLatitude", "decimalLongitude",
                              "minimumDepthInMeters", "maximumDepthInMeters", "locality",
                              "samplingProtocol", "samplingEffort"):
                    assert len({r[field] for r in rows}) == 1, field

    stations = []
    phyla = Counter()
    for key, e in sorted(events.items()):
        rows = groups[key]
        if name == "kyklades":
            taxonomy = rows
        else:
            taxonomy = [classifications[aphia(r)] for r in rows]
        phyla.update(r["phylum"] for r in taxonomy)
        bivalves = [r for r in rows if aphia(r) in accepted_ids["bivalve"]]
        crinoids = [r for r, t in zip(rows, taxonomy) if t["class"] == "Crinoidea"]
        target_stars = [r for r in rows if aphia(r) in accepted_ids["star"]]
        stations.append({
            "event": key, "date": e["eventDate"], "station": e.get("locationID") or e["locality"],
            "latitude": e["decimalLatitude"], "longitude": e["decimalLongitude"],
            "min_depth_m": float(e["minimumDepthInMeters"]),
            "max_depth_m": float(e["maximumDepthInMeters"]),
            "habitat": e.get("habitat") or None,
            "protocol": e["samplingProtocol"], "effort_reported": e.get("samplingEffort") or None,
            "record_count": len(rows),
            "bivalve_rows": sum(t["class"] == "Bivalvia" for t in taxonomy),
            "other_mollusc_rows": sum(t["phylum"] == "Mollusca" for t in taxonomy) - len(bivalves),
            "echinoderm_rows": sum(t["phylum"] == "Echinodermata" for t in taxonomy),
            "other_echinoderm_rows_excluding_crinoids":
                sum(t["phylum"] == "Echinodermata" for t in taxonomy) - len(crinoids),
            "target_bivalve_ids": [r["occurrenceID"] for r in bivalves],
            "target_bivalve_reported_density_per_m2": [
                measures[r["occurrenceID"]]["measurementValue"]
                for r in bivalves if measures[r["occurrenceID"]]["measurementType"] == "abundance"
            ],
            "target_bivalve_live_confirmed": None,
            "target_star_ids": [r["occurrenceID"] for r in target_stars],
            "all_crinoid_records": [{"id": r["occurrenceID"], "name": r["scientificName"],
                                      "aphia": aphia(r)} for r in crinoids],
        })

    def coverage(station_subset):
        return {
            "stations": len(station_subset),
            "reported_target_bivalve": sum(bool(s["target_bivalve_ids"]) for s in station_subset),
            "reported_target_star": sum(bool(s["target_star_ids"]) for s in station_subset),
            "reported_any_crinoid": sum(bool(s["all_crinoid_records"]) for s in station_subset),
            "reported_any_crinoid_and_target_bivalve":
                sum(bool(s["all_crinoid_records"] and s["target_bivalve_ids"]) for s in station_subset),
            "other_mollusc_and_noncrinoid_echinoderm":
                sum(bool(s["other_mollusc_rows"] and s["other_echinoderm_rows_excluding_crinoids"])
                    for s in station_subset),
        }

    return {
        "occurrences": len(records), "source_names": len({r["scientificName"] for r in records}),
        "occurrence_rows_by_phylum": dict(sorted(phyla.items())),
        "all_events": coverage(stations),
        "events_reporting_any_bivalve": coverage([s for s in stations if s["bivalve_rows"]]),
        "events_reporting_any_mollusc": coverage([s for s in stations
                                                   if s["other_mollusc_rows"] or s["target_bivalve_ids"]]),
        "matched_live_effect": None, "confidence_interval": None, "stations": stations,
    }


def main():
    for file, meta in json.loads((BASE / "sources.json").read_text())["archives"].items():
        assert hashlib.sha256((SOURCES / file).read_bytes()).hexdigest() == meta["sha256"], file
    ids = {}
    for name, target in TARGETS.items():
        synonyms = json.loads((SOURCES / f"worms-synonyms-{target}.json").read_text())
        assert all(row["valid_AphiaID"] == target for row in synonyms)
        ids[name] = {target, *(row["AphiaID"] for row in synonyms)}
    with ZipFile(SOURCES / "cretan-taxonomy.zip") as archive:
        taxonomy = {r["AphiaID"]: r for member in archive.namelist()
                    for r in json.loads(archive.read(member))}
    assert all(r["valid_AphiaID"] not in TARGETS.values() or r["AphiaID"] in set.union(*ids.values())
               for r in taxonomy.values())
    results = {name: survey(name, ids, taxonomy) for name in ["kyklades", "benthoscretan"]}
    (BASE / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    for name, data in results.items():
        print(name, data["all_events"])


if __name__ == "__main__":
    main()
