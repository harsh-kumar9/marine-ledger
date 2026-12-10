"""Replay the field comparisons and blind 17-station transfer using the frozen source snapshots."""

from collections import Counter
from datetime import date
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def distance(a, b):
    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 12742.0176 * asin(sqrt(h))


def position(row):
    return row["decimalLatitude"], row["decimalLongitude"]


def check(write_results=False):
    queries = {k: read(k) for k in read("queries.json")}
    assert all(v["endOfRecords"] and v["count"] == len(v["results"]) for v in queries.values())
    source = read("stations.json")["kitahara_2009"]
    names = lambda file: {r["catalogNumber"]: r for r in queries[file]["results"]}
    july = names("july13-catch.json")
    assert {r["recordedBy"] for r in july.values()} == {"Barco Mar Salada"}
    assert {july[n]["species"] for n in ["6327", "6443"]} == {"Enallopsammia rostrata"}
    calypso = names("calypso1775-catch.json")["2019-3331"]
    assert (calypso["fieldNumber"], calypso["depth"], calypso["eventDate"]) == ("CALYPSO 1961-62/SME1775", 252, "1962-01-19")
    for n, lot in [("55", july["6327"]), ("56", calypso), ("61", names("all-61-deep.json")["6341"])]:
        station = source[n]
        print(f"Station {n} distance {distance((station['lat'], station['lon']), position(lot)):.1f} km, depth delta {lot['depth'] - station['depth']:+.0f} m")
    assert set(names("all-57.json")) == {"6342", "6755"}
    assert set(names("all-61-deep.json")) == {"6341", "6500"}
    assert queries["all-61-shelf.json"]["count"] == 0
    lots = queries["station6693-all-dates.json"]["results"]
    undated = [r for r in lots if r.get("recordNumber") == "6693" and r["eventDate"] == "1998-01-01"]
    assert {r["catalogNumber"] for r in undated} == {"2222", "2234", "2240", "2265", "3074"}
    for r in undated:
        v = read(f"bivalve-{r['key']}-verbatim.json")
        assert v["http://rs.tdwg.org/dwc/terms/eventDate"] == "1998-01-01"
        assert v["http://rs.tdwg.org/dwc/terms/recordNumber"] == "6693"
    matching = [r for r in queries["station6693-catch.json"]["results"] if r.get("recordNumber") == "6693" and r.get("depth") == 430]
    assert len(matching) == 16 and {r["institutionCode"] for r in matching} == {"UNICAMP"}
    old = read("stations.json")
    crust = [old["melo_2006"]["6693"], old["melo_2001"]["465"]]
    coords = [tuple(-r[k][0] - r[k][1] / 60 for k in ("lat_s_dm", "lon_w_dm")) for r in crust]
    print(f"Munida forceps vouchers {distance(*coords):.1f} km apart")
    audit_bivalves(write_results)


def audit_bivalves(write_results):
    dataset = read("holdout-0.json")
    assert dataset["endOfRecords"] and dataset["count"] == len(dataset["results"]) == 284
    stations = read("melo-2006-stations.json")
    eligible = {k: v for k, v in stations.items() if k != "6693"}
    assert len(eligible) == 17
    outcome = []
    for r in dataset["results"]:
        n = r.get("recordNumber")
        if n not in eligible:
            continue
        source = eligible[n]
        km = None
        if r.get("decimalLatitude") is not None and r.get("decimalLongitude") is not None:
            km = distance(position(r), (source["lat"], source["lon"]))
        passed = km is not None and km <= 5 and r.get("depth") is not None and abs(r["depth"] - source["depth"]) <= 1
        delta = (date.fromisoformat(source["date"]) - date.fromisoformat(r["eventDate"])).days
        outcome.append(dict(station=n, gbif=r["key"], catalog=r["catalogNumber"], taxon=r["scientificName"],
                            indexed_date=r["eventDate"], cruise_date=source["date"], delta_days=delta,
                            separation_km=round(km, 3) if km is not None else None, indexed_depth_m=r.get("depth"),
                            cruise_depth_m=source["depth"], strict_match=passed))
    for category, rows in [("all exact station numbers", outcome), ("strict matches", [r for r in outcome if r["strict_match"]]),
                           ("strict date errors", [r for r in outcome if r["strict_match"] and r["delta_days"]])]:
        print(category, len(rows), "stations", len({r["station"] for r in rows}), "dates", Counter(r["indexed_date"] for r in rows))
    print("missing catalogue station numbers", sorted(set(eligible) - {r["station"] for r in outcome}))
    strict_error = [r for r in outcome if r["strict_match"] and r["delta_days"]]
    print("date shifts", Counter(r["delta_days"] for r in strict_error), "unique scientific names", len({r["taxon"] for r in strict_error}))
    if write_results:
        (ROOT / "holdout-results.json").write_text(json.dumps(outcome, ensure_ascii=False, indent=2) + "\n")
    else:
        assert read("holdout-results.json") == outcome
    strict = [r for r in outcome if r["strict_match"]]
    assert len(strict) == 57 and len(strict_error) == 46
    assert {r["indexed_date"][5:] for r in strict_error} == {"01-01"}
    assert len({r["station"] for r in strict_error}) == 6
    upstream = read("specieslink-62-vouchers.json")
    discovery = [r for r in read("station6693-all-dates.json")["results"]
                 if r.get("recordNumber") == "6693" and r.get("phylum") == "Mollusca"]
    origin = {r["catalog"]: (r["station"], r["indexed_date"]) for r in strict}
    origin.update({r["catalogNumber"]: ("6693", r["eventDate"]) for r in discovery})
    assert len(upstream) == len(origin) == 62
    for catalog, (station, indexed_date) in origin.items():
        record = upstream[catalog]
        assert record["class"] == "Bivalvia" and record["collectornumber"] == station
        parts = [int(record[k]) for k in ("yearcollected", "monthcollected", "daycollected")]
        assert date(*parts).isoformat() == indexed_date
    prior = read("holdout-independent-queries.json")
    files = {file.split("-")[2].split(".")[0]: file for file in prior}
    files["6693"] = "station6693-catch.json"
    independent = {}
    for n, file in files.items():
        event = stations[n]
        batch = read(file)
        assert batch["endOfRecords"] and batch["count"] == len(batch["results"])
        records = [r for r in batch["results"] if r.get("recordNumber") == n and
                   r["eventDate"] == event["date"] and r["datasetKey"] != "4a65752a-525b-4fb3-ae0f-5348aaa1e6d8" and
                   r.get("depth") is not None and abs(r["depth"] - event["depth"]) <= 1 and
                   distance(position(r), (event["lat"], event["lon"])) <= 5]
        independent[n] = len(records)
    assert independent == {"6652": 24, "6659": 17, "6661": 9, "6666": 61, "6678": 50, "6681": 41, "6693": 16}
    print(f"Verified {len(strict_error) + len(discovery)} discrepant bivalve vouchers, {sum(independent.values())} cross-collection records and {len(strict) - len(strict_error)} agreeing controls")
    for name, digest in read("checksums.json").items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify retained data without making edits (default)")
    mode.add_argument("--write-results", action="store_true", help="regenerate the derived holdout-results file")
    check(parser.parse_args().write_results)
