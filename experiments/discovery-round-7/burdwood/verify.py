"""Reconcile dated Discovery stations, species-level overlap and physical evidence."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
TABLE = json.loads((HERE / "stations.json").read_text())


def read(name):
    with gzip.open(SOURCES / f"{name}.json.gz") as stream:
        return json.load(stream)


def search(*names):
    rows = []
    for name in names:
        page = read(name)
        assert page["offset"] == len(rows)
        rows.extend(page["results"])
    assert page["endOfRecords"] and len(rows) == page["count"]
    assert len({r["key"] for r in rows}) == len(rows)
    return rows


def point(row):
    return row["decimalLatitude"], row["decimalLongitude"]


def distance(a, b):
    y, x = map(math.radians, a)
    lat, lon = map(math.radians, b)
    h = math.sin((y-lat)/2)**2 + math.cos(y)*math.cos(lat)*math.sin((x-lon)/2)**2
    return round(12742 * math.asin(math.sqrt(h)), 2)


def stations():
    log = {}
    for number, day, south, sm, lon, lm in TABLE["log"]:
        pos = -(south + sm / 60), lon + math.copysign(lm / 60, lon)
        log[number] = (f"1936-01-{day:02d}", pos)
    assert list(log) == list(range(1644, 1668))
    return log


def number(row):
    # Permit exact station field variants and explicit locality tags. Preserve suffixes.
    field = row.get("fieldNumber", "")
    match = re.fullmatch(r"(?:DII|D|Station |Stn |St\. )?(\d+)(?:, Bismack St\.)?", field)
    if match:
        return int(match[1])
    for key in ("locationRemarks", "locality", "eventRemarks"):
        match = re.match(r"(?:Discovery )?(?:Station |stn\.)(\d+)(?:,|$)", row.get(key, ""))
        if match:
            return int(match[1])
    return None


def day_check(rows, station):
    selected = [r for r in rows if number(r) == station]
    by_lon = Counter(f'{r["decimalLongitude"]:.3f}' for r in selected)
    return {"all": len(rows), "matched": len(selected), "longitude_counts": by_lon}


def overlap(rows, log, exclude=None, species_only=False):
    by_side = {"west": set(), "east": set()}
    for row in rows:
        if number(row) == exclude or not row.get("speciesKey"):
            continue
        if species_only and row["taxonRank"] != "SPECIES":
            continue
        lon = log[number(row)][1][1] if log else point(row)[1]
        by_side["west" if lon < 0 else "east"].add(row["speciesKey"])
    return by_side["east"] & by_side["west"]


def ross_sea():
    log = stations()
    raw = search("january")
    refreshed = search("janrefresh")
    def identity(row):
        return row["key"], number(row), row["eventDate"], point(row), row.get("speciesKey")
    assert set(map(identity, raw)) == set(map(identity, refreshed))
    early = search("rosscheck")
    assert {r["key"] for r in early} == {
        r["key"] for r in raw if "1936-01-17" <= r["eventDate"] <= "1936-01-25"
    }
    niwa = [r for r in raw if number(r) in log and r["eventDate"] == log[number(r)][0]]
    assert all(r["institutionCode"] == "NIWA" for r in niwa)
    names = {r["speciesKey"]: r["species"] for r in niwa if r.get("speciesKey")}
    audit, affected = {}, []
    for n, (date, position) in log.items():
        rows = [r for r in niwa if number(r) == n]
        if not rows:
            continue
        (published,) = {point(r) for r in rows}
        sign = published[1] * position[1] < 0
        if sign:
            assert abs(abs(published[1])-abs(position[1])) < 0.000051
            assert abs(published[0]-position[0]) < 0.000051
            affected.extend(rows)
        audit[str(n)] = {
            "date": date, "n": len(rows), "as_indexed": published,
            "station": [round(x, 6) for x in position],
            "km": distance(published, position), "reversed": sign,
            "flagged_keys": sorted(r["key"] for r in rows) if sign else [],
        }
    before, after = overlap(niwa, None), overlap(niwa, log)
    display = lambda keys: sorted(names[k] for k in keys)
    vouchers = search("preserved")
    evidence = defaultdict(list)
    disagreements = []
    for row in vouchers:
        station = number(row)
        if station not in log:
            continue
        if row["eventDate"] != log[station][0]:
            disagreements.append(row["key"])
            continue
        if row.get("speciesKey") and row["speciesKey"] in names:
            evidence[station, row["speciesKey"]].append(row)
    matches = {}
    for (n, key), specimens in evidence.items():
        reports = [r for r in niwa if number(r) == n and r.get("speciesKey") == key]
        if not reports:
            continue
        matches[f"{n} {names[key]}"] = {
            "literature": sorted(r["key"] for r in reports),
            "museum": sorted(r["key"] for r in specimens),
            "opposite_sign": any(point(r)[1] * point(reports[0])[1] < 0 for r in specimens),
        }
    return {
        "rows": len(raw), "station_date_linked": len(niwa), "by_station": audit,
        "missing_stations": sorted(set(log) - set(map(int, audit))),
        "affected_rows": len(affected), "affected_species": len({r["speciesKey"] for r in affected}),
        "accepted_species": len(names), "unresolved_rank": [r["key"] for r in niwa if not r.get("speciesKey")],
        "unique_station_species": len({(number(r), r["speciesKey"]) for r in niwa if r.get("speciesKey")}),
        "both_sides_published": display(before), "both_sides_logged": display(after),
        "appeared": display(after-before), "disappeared": display(before-after),
        "species_rank_only": [len(overlap(niwa, index, species_only=True)) for index in (None, log)],
        "omit_station_published_then_log": {
            n: [len(overlap(niwa, index, int(n))) for index in (None, log)] for n in audit
        },
        "preserved_query": len(vouchers), "date_mismatches": disagreements,
        "same_station_date_species": matches, "shared_species_events": len(matches),
    }


def museum():
    qm = search("qmfalk")
    brazil = search("qmbr", "qmbr2")
    box = search("worldb")
    relevant = {r["catalogNumber"]: r for r in qm}
    assert {r["key"] for r in brazil if point_if_known(r) == (-0.866667, -59.9)} == {
        relevant["GH4781.1"]["key"], relevant["GH4781.2"]["key"]
    }
    origins = {190: ("1927-03-24", (-64-56/60, -65-35/60)),
               652: ("1931-03-14", (-54-4/60, -61-40/60)), 1652: stations()[1652]}
    locations = {}
    for lot, row in relevant.items():
        n = number(row)
        if n is None:
            assert lot == "GH4784" and "eventDate" not in row
            locations[lot] = None
            continue
        date, target = origins[n]
        assert date == row["eventDate"]
        result = {"key": row["key"], "station": n, "km_to_station_list": distance(point(row), target)}
        if n == 190:
            result["km_to_Fisher"] = distance(point(row), (target[0], -63-35/60))
        locations[lot] = result
    return {
        "Queensland": locations, "Brazil_query": len(brazil),
        "Burdwood_box": {str(r["key"]): r["scientificName"] for r in box},
        "1652": day_check(search("station1652others"), 1652),
        "190": day_check(search("station190others", "station190page2"), 190),
    }


def point_if_known(row):
    return row.get("decimalLatitude"), row.get("decimalLongitude")


def life():
    events = [dict(zip(TABLE["life_columns"], row, strict=True)) for row in TABLE["life"]]
    assert len(events) == len({(r["expedition"], r["station"]) for r in events})
    pairs = [r for r in events if r["nigrescens_with_zooids"]]
    attached = [r for r in events if r["joined_hodgsoni_form"]]
    assert all(r in pairs and r["hodgsoni"] == "tissue" for r in attached)
    depths = {}
    for name in sorted({r["expedition"] for r in events}):
        sample = [r for r in events if r["expedition"] == name]
        def deepest(rows):
            return round(max(r["depth_max"] * (1.8288 if r["units"] == "fm" else 1) for r in rows), 3)
        depths[name] = [deepest(sample), deepest([r for r in sample if r["hodgsoni"] == "tissue"])]
    return {
        "by_condition": Counter(r["hodgsoni"] for r in events),
        "max_m_all_then_tissue": depths,
        "Terra_Nova_bottles": sum(r["hodgsoni_bottles_if_known"] for r in events if r["expedition"] == "Terra Nova"),
        "shared_stations": len(pairs), "both_tissue": sum(r["hodgsoni"] == "tissue" for r in pairs),
        "direct_contact": {r["station"]: r["joined_hodgsoni_form"] for r in attached},
    }


def register():
    records = search("batch") + search("brange") + search("blot")
    numbers = set()
    for r in records:
        start, *end = map(int, r["catalogNumber"].removeprefix("1993.9.1.").split("-"))
        nums = set(range(start, (end or [start])[0]+1))
        assert not numbers & nums
        numbers |= nums
    assert numbers == set(range(1,23))
    old = [r for r in records if r.get("year", 9999) < 1940]
    nansen = search("vern")
    out = {}
    for r in old:
        suffix = r["catalogNumber"].split(".")[-1]
        polar = search("polar"+suffix)
        assert r["key"] in {x["key"] for x in polar}
        assert all(x["speciesKey"] == r["speciesKey"] and x["decimalLatitude"] <= -45 for x in polar)
        other = [x["decimalLatitude"] for x in polar if x["key"] != r["key"]]
        out[r["catalogNumber"]] = {
            "key": r["key"], "species": r["species"], "station": number(r), "date": r["eventDate"],
            "indexed_position": point(r), "rows_south_of_45S_inclusive": len(polar),
            "next_southern_latitude": min(other, default=None),
            "same_number_in_Nansen_search": sorted(x["key"] for x in nansen if x.get("fieldNumber") in
                                                   {str(number(r)), f"FN {number(r)}"}),
        }
    return {"lots":len(records), "numbers":len(numbers), "dated_pre_1940": out,
            "nansen_search":len(nansen), "missing_dates":sum("year" not in r for r in records)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for manifest in ("manifest.json", "december.json"):
        for src in json.loads((SOURCES / manifest).read_text())["sources"].values():
            blob = (SOURCES / src["file"]).read_bytes()
            assert hashlib.sha256(blob).hexdigest() == src["sha256"], src["file"]
            if src["file"].endswith(".gz"):
                assert hashlib.sha256(gzip.decompress(blob)).hexdigest() == src["input_sha256"]
    report = {"ross": ross_sea(), "catalogue": museum(), "tissue": life(), "register": register()}
    output = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        assert (HERE / "results.json").read_text() == output
        print("Verified Ross Sea stations, species overlap, register conflicts and tissue census.")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
