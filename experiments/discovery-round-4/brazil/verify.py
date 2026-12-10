"""Recompute the Brazilian coral screen from source snapshots, without network calls."""
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"


def read(name):
    return json.loads((SOURCES / name).read_text())


def km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, [*a, *b])
    h = math.sin((lat2 - lat1) / 2) ** 2
    h += math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371.0088 * 2 * math.asin(math.sqrt(h))


def coordinates(row):
    return row["decimalLatitude"], row["decimalLongitude"]


def closest(coord, points):
    distance, label = min((km(coord, point), label) for label, point in points)
    return {"id": label, "distance_km": round(distance, 2)}


def main():
    manifest = json.loads((ROOT / "sources.json").read_text())
    for filename, item in manifest.items():
        assert hashlib.sha256((SOURCES / filename).read_bytes()).hexdigest() == item["sha256"]
    older_snail_audit = ROOT.parents[1] / "discovery-round-3" / "atlantis"
    with gzip.open(older_snail_audit / "sources" / "snail-gbif.json.gz") as infile:
        all_snails = json.load(infile)
    snails = [r for r in all_snails["results"] if r.get("countryCode") == "BR"]
    coral = read("gbif-coral-box.json")
    coral_ids = {r["key"] for r in coral["results"]}
    assert coral["endOfRecords"] and coral["count"] == len(coral_ids) == 11
    assert {r["key"] for r in read("gbif-coral-synonym-box.json")["results"]} == coral_ids
    assert read("gbif-anemone-box.json")["count"] == 0
    assert len(snails) == 8 and len([r for r in snails if "decimalLatitude" in r]) == 7
    assert not {r.get("year") for r in snails} & {r["year"] for r in coral["results"]}
    coords = sorted({coordinates(r) for r in snails if "decimalLatitude" in r})
    assert len(coords) == 6

    kitahara = read("kitahara-2008-stations.json")
    points = [(r["station"], (r["latitude"], r["longitude"])) for r in kitahara["stations"]]
    assert len({label for label, _ in points}) == 169
    positive = [(label, pair) for label, pair in points if label in kitahara["berteriana_stations"]]
    assert len(positive) == 7
    correction = read("kitahara-2009-station61.json")
    assert correction["date"] == "2002-09-14" and correction["station"] == 61
    assert correction["depth_m"] == 400
    paper_location = dict(points)[61]
    paper_lat, paper_lon = correction["south_dmm"], correction["west_dmm"]
    assert paper_location == (-(paper_lat[0] + paper_lat[1] / 60), -(paper_lon[0] + paper_lon[1] / 60))
    raw = [read(f"gbif-{n}-verbatim.json") for n in [6341, 6500]]
    for field in ["verbatimCoordinates", "minimumDepthInMeters", "eventDate", "recordedBy", "fieldNumber"]:
        assert len({r["http://rs.tdwg.org/dwc/terms/" + field] for r in raw}) == 1
    assert read("gbif-collection-sep14.json")["count"] == 2
    assert read("gbif-mussismilia-deep.json")["results"][0]["key"] == 6581591503
    assert read("gbif-mussismilia-deep.json")["count"] == 1
    observed_location = coordinates(next(r for r in coral["results"] if r["key"] == 6581591345))
    corrected_location = observed_location[0], observed_location[1] - 6
    nearest = []
    for coord in coords:
        members = [r for r in snails if "decimalLatitude" in r and coordinates(r) == coord]
        row = {"site": members[0].get("locality"), "snail_lots": [r["catalogNumber"] for r in members],
               "nearby_cup_coral": closest(coord, [(r["key"], coordinates(r)) for r in coral["results"]])}
        if "13615" in row["snail_lots"]:
            row["nearby_published_coral_station_any_taxon"] = closest(coord, points)
            row["nearby_published_cup_coral_station"] = closest(coord, positive)
        nearest.append(row)
    published = read("kitahara-2009-caryophyllia.json")
    old_counts = {int(k): v for k, v in published["berteriana_counts"].items()}
    assert set(old_counts) == set(kitahara["berteriana_stations"])
    assert published["unresolved_Caryophyllia_sp_counts"]["57"] == 1
    june_catch = read("gbif-collection-jun29.json")
    assert june_catch["count"] == 2
    voucher = next(r for r in june_catch["results"] if r["catalogNumber"] == "6342")
    assert voucher["species"] == "Caryophyllia berteriana"
    assert voucher["identifiedBy"] == "D. O. Pires" and voucher["individualCount"] == 1
    specimen_card = read("gbif-6342-verbatim.json")
    assert specimen_card["http://rs.tdwg.org/dwc/terms/dateIdentified"] == "14.07.2005"
    sampled = published["station57"]
    assert voucher["eventDate"] == sampled["date"] and voucher["depth"] == sampled["depth_m"]
    assert km(coordinates(voucher), dict(points)[57]) < 0.001
    station_rows = {r["station"]: r for r in kitahara["stations"]}
    earlier_north = max(station_rows[i]["latitude"] for i in old_counts)
    earlier_max_depth = max(station_rows[i]["depth_m"] for i in old_counts)
    genus_checks = {n: read(f"extension-station{n}.json") for n in [19, 33, 46]}
    assert all(r["endOfRecords"] for r in genus_checks.values())
    assert [r["count"] for r in genus_checks.values()] == [1, 2, 0]
    assert genus_checks[19]["results"][0]["taxonRank"] == "GENUS"
    assert [r.get("species") for r in genus_checks[33]["results"] if r.get("eventDate")] == [None]
    station57 = {
        "confirmed_public_determination": voucher["identifiedBy"], "voucher": voucher["key"],
        "table_then_linked_stations": [len(old_counts), len(old_counts) + 1],
        "table_then_linked_specimens": [sum(old_counts.values()), sum(old_counts.values()) + 1],
        "table_then_linked_maximum_depth_m": [earlier_max_depth, sampled["depth_m"]],
        "northward_latitude_component_km": round(km((earlier_north, 0), (dict(points)[57][0], 0)), 2),
        "extension_genus_records_by_station": {n: r["count"] for n, r in genus_checks.items()},
    }
    controls = {}
    for site in ["itajai", "canopus", "canopus-denver", "pernambuco", "campos"]:
        all_taxa, cnidaria = (read(f"case-{site}-{taxon}.json") for taxon in ["all", "cnidaria"])
        assert all_taxa["endOfRecords"] and cnidaria["endOfRecords"]
        assert all_taxa["count"] > 0 and cnidaria["count"] == 0
        assert any(r.get("species") == "Opaliopsis atlantis" for r in all_taxa["results"])
        controls[site] = {"all": all_taxa["count"], "cnidaria": cnidaria["count"]}
    return {"gbif_snail_lots": len(snails), "geocoded_snail_sites": len(coords),
            "gbif_coral_rows": coral["count"], "locations": nearest, "case_controls": controls,
            "station57": station57,
            "catalogue_to_paper_km": round(km(observed_location, paper_location), 2),
            "degree_corrected_to_paper_km": round(km(corrected_location, paper_location), 3),
            "etopo_m": {f"{n}W": int(read(f"etopo-{n}w.json")["value"]) for n in (41, 47)}}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False))
