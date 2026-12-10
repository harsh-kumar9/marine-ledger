"""Check original queries, three deposited localities and station-level comparisons."""
import argparse
from collections import defaultdict, Counter
import gzip
import hashlib
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "sources"


def distance(a, b):
    y, x = map(math.radians, a)
    lat, lon = map(math.radians, b)
    h = math.sin((y-lat)/2)**2 + math.cos(y)*math.cos(lat)*math.sin((x-lon)/2)**2
    return round(12742*math.asin(math.sqrt(h)), 1)


def position(r):
    return r["decimalLatitude"], r["decimalLongitude"]


def read():
    data = {}
    for key, spec in json.loads((SOURCE / "manifest.json").read_text()).items():
        raw = gzip.decompress((SOURCE / (key + ".json.gz")).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == spec["sha256_raw"], key
        data[key] = json.loads(raw)
    return data


data = read()


def rows(*pages):
    records = []
    for name in pages:
        page = data[name]
        assert page["offset"] == len(records)
        records.extend(page["results"])
    assert page["endOfRecords"] and len(records) == page["count"] == len({r["key"] for r in records})
    return records


def grouped(records, field, pattern):
    out = defaultdict(list)
    for r in records:
        m = re.fullmatch(pattern, r.get(field, ""))
        if m and int(m[1]):
            out[r["eventDate"][:10], int(m[1])].append(r)
    return out


def single(group):
    (pos,) = {position(r) for r in group}
    return pos


def ob():
    a = rows("otherZ")
    b = rows("otherM")
    n = rows("otherN", "otherN300", "otherN600")
    june = rows("juneOb")
    first = [r for r in a if r.get("occurrenceRemarks", "").startswith("Vessel: Ob' / SAE 3;")]
    second = [r for r in b if r.get("occurrenceRemarks") == "Обь" and r["locationRemarks"] == "САЭ 3"]
    z = grouped(first, "occurrenceRemarks", r"Vessel: Ob' / SAE 3; Voyage: ; Station: (\d+)")
    m = grouped(second, "verbatimLocality", r"(\d+)")
    niwa = {r["key"]: r for r in n+june}
    field = grouped(niwa.values(), "fieldNumber", r"Ob (\d+)")
    audit = {}
    for event in sorted(z.keys() & m.keys()):
        date, code = event
        records, museum = z[event], m[event]
        keys = {r.get("speciesKey") for r in records} & {r.get("speciesKey") for r in museum} - {None}
        p, q = single(records), single(museum)
        comparison = single(field[event]) if event in field else None
        if comparison and date.startswith("1958-06"):
            for r in (p, q):
                assert abs(comparison[0]-r[0]) < .00006 and abs(abs(comparison[1])-abs(r[1])) < .00006
        audit[str(code)] = {
            "date": date, "ZIN_observations": p, "ZIN_museum": q, "NIWA": comparison,
            "counts": [len(records), len(museum), len(field[event])],
            "n_shared_species": len(keys),
            "same_species": sorted({r["species"] for r in museum if r.get("speciesKey") in keys}),
            "observation_keys": sorted(r["key"] for r in records),
            "museum_keys": sorted(r["key"] for r in museum),
            "NIWA_keys": sorted(r["key"] for r in field[event]),
            "km_between_hemispheres": distance(p, (p[0], -p[1])),
        }
    june_groups = [v for v in audit.values() if v["date"].startswith("1958-06") and v["NIWA"]]
    conflicts = [v for v in june_groups if v["ZIN_observations"][1]*v["NIWA"][1] < 0]
    assert all(v["n_shared_species"] for v in conflicts)
    old = [r for r in first if any(r["key"] in v["observation_keys"] for v in conflicts)]
    new = [r for r in second if any(r["key"] in v["museum_keys"] and v["ZIN_museum"][1] > 0 for v in conflicts)]
    route = {k: single(v) for k, v in grouped(june, "fieldNumber", r"Ob (\d+)").items()}
    other = [r for r in rows("northOb") if r.get("institutionCode") == "IORAS"
             and "RV Ob" in (r.get("eventRemarks") or r.get("recordedBy", ""))]
    by_number = defaultdict(list)
    for r in other:
        by_number[r["fieldNumber"]].append(r)
    assert set(by_number) == {"479", "480"}
    assert all(r["eventDate"] == "1958-06-16" for r in other)
    p, q = (position(by_number[k][0]) for k in ("479", "480"))
    return {
        "original_counts": [len(a), len(b), len(n), len(june)], "Ob_ZIN_counts": [len(first),len(second)],
        "matched_rows_before_species_filter": [sum(v["counts"][j] for v in audit.values()) for j in (0,1)],
        "events": audit, "june_numbered_NIWA": len(route),
        "june_NIWA_west": sum(p[1] < 0 for p in route.values()),
        "june_ZIN_obs_conflicts": len(old), "june_ZIN_museum_conflicts": len(new),
        "june_obs_conflict_species": len({r["speciesKey"] for r in old if r.get("speciesKey")}),
        "june_obs_missing_species": [r["key"] for r in old if not r.get("speciesKey")],
        "IORAS": {k: {r["key"]: position(r) for r in v} for k,v in by_number.items()},
        "same_day_km_as_entered_then_west": [distance(p,q), distance(p,(q[0],-q[1]))],
    }


def low():
    genes = []
    for f in sorted((HERE.parent / "sources").glob("rna*.gb.gz")):
        for record in gzip.decompress(f.read_bytes()).decode().split("//\n"):
            if '/specimen_voucher="AU:120 2C01"' in record:
                assert '/lat_lon="63 S 62 E"' in record and 'Off Low Island' in record
                genes.append(re.search(r"ACCESSION +(\w+)", record)[1])
    assert sorted(genes) == ["AB605063", "AB605112", "AB605159"]
    all_rows = rows("low2")
    located = [r for r in all_rows if "decimalLongitude" in r]
    sector = [r for r in located if 0 < r["decimalLongitude"] < 90]
    mirrors = rows("low7")
    assert {r["key"] for r in mirrors} | {144777421} == {r["key"] for r in sector}
    assert all(position(r) == (-63,62) for r in mirrors)
    (candidate,) = [r for r in all_rows if r.get("fieldNumber") == "Op120.1F"]
    assert candidate["depth"] == 192 and candidate["verbatimLocality"] == "Low Island-Station 67-192m"
    assert data["low4"]["key"] == candidate["key"]
    same_day = rows("low5")
    assert {r["key"] for r in rows("low6")} <= {r["key"] for r in same_day}
    printed = -63-3.99/60, 62+24.47/60
    return {"genes": sorted(genes), "occurrences": len(all_rows), "georeferenced": len(located),
            "between_zero_and_90E": sorted(r["key"] for r in sector),
            "near_reflected_printed_position": len(rows("low3")),
            "AUM_candidate": candidate["key"], "AUM_position": position(candidate),
            "same_date_region": len(same_day), "same_date_AUM": len(rows("low6")),
            "same_date_192m": sum(r.get("depth") == 192 for r in same_day),
            "km_to_AUM_rounded": distance((-63,62),position(candidate)),
            "km_to_AUM_paper_E_then_W": [distance((printed[0],sign*printed[1]), position(candidate)) for sign in (1,-1)]}


def station460():
    sets = {k:rows(k) for k in ("date1","date2","w1958","e1958","st460","sponge")}
    sp = {r["key"]:r for r in sets["sponge"]}
    assert sp[1056978192]["fieldNumber"] == "460" and sp[1056978192]["typeStatus"] == "Holotype"
    assert "Stn 460, Elephant Island" in data["spholotype"].values()
    assert "056 23 00.0000 E" in data["nhm460"].values()
    return {"coverage":{k:len(v) for k,v in sets.items()},
            "sponge_positions":{k:position(v) for k,v in sp.items() if "decimalLongitude" in v},
            "date1_stations":Counter(r.get("fieldNumber") or r.get("verbatimLocality") or
                                    r.get("occurrenceRemarks","unknown") for r in sets["date1"])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    out = {"Low_Island":low(), "Ob":ob(), "station460":station460(),
           "Crossref_updates":data["checkshift"]["message"]["total-results"]}
    payload = json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+"\n"
    if parser.parse_args().check:
        assert payload == (HERE/"results.json").read_text()
        print("Verified Low Island, Ob station series, station 460 holotype conflict and source hashes.")
    else:
        print(payload,end="")


if __name__ == "__main__":
    main()
