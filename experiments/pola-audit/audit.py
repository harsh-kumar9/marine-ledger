"""Replay the manual scan reviews against the full source archive and frozen catalog queries."""
import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import pilot


def check_files(base, entries):
    for item in entries:
        if hashlib.sha256((base / item["file"]).read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Changed input: {item['file']}")


def indexed(rows, field):
    result = {r[field]: r for r in rows}
    if len(result) != len(rows) or not all(result):
        raise ValueError(f"Missing or duplicate {field}")
    return result


def publisher_data():
    with zipfile.ZipFile(HERE / "sources/pola-dwca.zip") as archive:
        def rows(name):
            data = archive.read(name + ".txt").decode("utf-8")
            return list(csv.DictReader(io.StringIO(data), delimiter="\t", quoting=csv.QUOTE_NONE))
        events = indexed(rows("event"), "id")
        occurrences = indexed(rows("occurrence"), "occurrenceID")
    for row in occurrences.values():
        if row["id"] != row["eventID"] or row["id"] not in events:
            raise ValueError("Broken event link in occurrence extension")
    return events, occurrences


def catalog_coverage(requests):
    coverage = {}
    for item in requests:
        name = Path(item["file"]).name
        if "1893" not in name:
            continue
        data = pilot.read_json(HERE / item["file"])
        if name.startswith("obis-"):
            rows = pilot.complete_rows(data)
        else:
            rows = data["results"]
            if len(indexed(rows, "key")) != data["count"] or not data["endOfRecords"]:
                raise ValueError(f"Incomplete search: {name}")
        coverage[name] = {
            "total": len(rows),
            "source": item["url"],
            "localities": dict(sorted(Counter(r.get("locality") or "(unspecified)" for r in rows).items())),
            "ids": [r.get("id") or r["key"] for r in rows]
        }
    return coverage


def station_counts(bivalve_marks, feather_star_stations):
    cells = {"marked_listed": [], "marked_unlisted": [], "unmarked_listed": [], "unmarked_unlisted": []}
    for station, marked in bivalve_marks.items():
        mark = "marked" if marked else "unmarked"
        listing = "listed" if station in feather_star_stations else "unlisted"
        cells[f"{mark}_{listing}"].append(station)
    return cells


def assemblage():
    data = pilot.read_json(HERE / "assemblage.json")
    events = {tuple(row[1:5]): row[0] for row in data["bivalve_1893"]}
    if len(events) != len(data["bivalve_1893"]):
        raise ValueError("Ambiguous bivalve station metadata")
    joined = {events[tuple(record)] for record in data["feather_star_1893"]}
    inventory = {int(s): present for page in data["numbered_echinoderm_inventory"].values()
                 for s, present in page.items()}
    if (len(joined) != len(data["feather_star_1893"]) or set(events.values()) != set(inventory)
            or joined != {s for s, present in inventory.items() if present}):
        raise ValueError("Feather-star account and station inventory disagree")
    keys = pilot.read_json(ROOT / "experiments/station-extraction/transfer.json")
    older_stations = {1, 9, 36, 62}
    if set(inventory) | older_stations != set(keys["32372956"]["Syndosmya longicallis"]):
        raise ValueError("1893 cohort does not partition the 14-station account")
    adriatic = data["adriatic_1894"]
    marks = {int(t.lstrip("*")): t.startswith("*") for t in adriatic["bivalve_station_tokens"]}
    return {
        "Aegean_1893": station_counts({r[0]: r[5] for r in data["bivalve_1893"]}, joined),
        "Adriatic_1894": station_counts(marks, set(adriatic["feather_star_stations"])),
    }


def replay():
    requests = pilot.read_json(HERE / "requests.json")["requests"]
    check_files(HERE, requests)
    extra = HERE / "defrancia"
    check_files(extra, pilot.read_json(extra / "requests.json")["requests"])
    corpus = ROOT / "experiments/station-extraction"
    check_files(corpus, pilot.read_json(corpus / "sources.json")["inputs"])
    source = ROOT / "data/source"
    pilot.checked_manifest(source)
    rows = pilot.complete_rows(pilot.read_json(source / "obis-pola.json"))
    gate = pilot.calibrate(source, rows, pilot.read_json(ROOT / "data/ocr-corrections.json"))
    if not gate["gate_passed"]:
        raise ValueError("Original calibration failed")
    by_id = indexed(rows, "occurrenceID")
    events, provider = publisher_data()
    if set(by_id) != set(provider):
        raise ValueError("Publisher and OBIS occurrence IDs differ")
    for occurrence_id, row in by_id.items():
        original = provider[occurrence_id]
        if (original["eventID"] != row["eventID"]
                or events[original["id"]]["locality"] != row["locality"]
                or original["verbatimIdentification"].strip() != row["verbatimIdentification"].strip()):
            raise ValueError(f"Crosswalk differs for {occurrence_id}")

    review = pilot.read_json(HERE / "review.json")
    recovered = {(r["name"], r["station"]): r for r in review["reviewed_matches"]}
    residual = {(r["name"], r["station"]): r for r in review["table_reviews"]}
    ledger = []
    for batch in ("gold.json", "transfer.json"):
        for page, names in pilot.read_json(corpus / batch).items():
            for name, stations in names.items():
                for station in stations:
                    pair = (name, station)
                    entry = {"page": int(page), "name": name, "station": station}
                    hits = pilot.matches(name, station, rows)
                    if len(hits) == 1:
                        hit = hits[0]
                        method = "exact"
                    elif not hits and pair in recovered:
                        reviewed = recovered.pop(pair)
                        hit = by_id[reviewed["id"]]
                        if hit["verbatimIdentification"] != reviewed["verbatim"] or hit["locality"] != f"station{station}":
                            raise ValueError(f"Reviewed link changed: {pair}")
                        method = "reviewed_variant"
                    elif not hits and pair in residual:
                        reading = residual.pop(pair)
                        entry.update(reading, method="unrepresented_in_provider",
                                     event=review["stations"][str(station)])
                        ledger.append(entry)
                        continue
                    else:
                        raise ValueError(f"Needs review: {page} {pair}, {len(hits)} exact matches")
                    entry.update(method=method, occurrence_id=hit["occurrenceID"], obis=pilot.OBIS + hit["id"],
                                 indexed_name=hit["scientificName"])
                    ledger.append(entry)
    if recovered or residual:
        raise ValueError("Unused manual reviews")

    stations = {}
    for station, printed in review["stations"].items():
        local = [r for r in rows if r["locality"] == "station" + station]
        stations[station] = {
            "publisher_events": [r["id"] for r in events.values() if r["locality"] == "station" + station],
            "publisher_occurrences": sorted(r["occurrenceID"] for r in local)
        }
    event = events[stations["197"]["publisher_events"][0]]
    lat = pilot.degree(review["stations"]["197"]["latitude_dms_n"])
    lon = pilot.degree(review["stations"]["197"]["longitude_dms_e"])
    # Great-circle distance on a 6371 km sphere, at the shared latitude.
    other_lon = float(event["decimalLongitude"])
    if lat != float(event["decimalLatitude"]):
        raise ValueError("Station latitude changed")
    angle = math.cos(math.radians(lat)) * math.sin(math.radians(other_lon - lon) / 2)
    distance = 2 * 6371 * math.asin(abs(angle))
    return {
        "scope": review["scope"], "calibration_correct": gate["correct_positive"],
        "publisher_events": len(events), "publisher_occurrences": len(provider),
        "reviewed_pairs": len(ledger), "link_counts": dict(Counter(r["method"] for r in ledger)),
        "residual_life_status": dict(Counter(r["status_at_collection"] for r in ledger if "status_at_collection" in r)),
        "station_coverage": stations,
        "station_197": {"publisher_verbatim": event["verbatimCoordinates"], "printed_longitude": lon,
                        "indexed_longitude": other_lon, "distance_km": round(distance, 1)},
        "bivalve_and_feather_star": assemblage(),
        "other_catalog_checks": catalog_coverage(requests), "assertions": ledger
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, ensure_ascii=False))
