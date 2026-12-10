"""Check the station joins, museum material and calendar transfer from frozen evidence."""
import argparse
import gzip
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from audit_calendar import audit, km, read_rows, tally

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def source(name):
    path = HERE / "sources" / name
    if name.endswith(".gz"):
        return json.loads(gzip.decompress(path.read_bytes()))
    return json.loads(path.read_bytes())


def point_groups(rows, stations):
    sectors = {s["sector"].lower() for s in stations}
    groups = defaultdict(list)
    for r in rows:
        sector = r["locality"].lower()
        if (r["year"] == "2005" and r["institutionCode"] == "INVEMAR" and r["collectionCode"] == "MHNMC"
                and r["catalogNumber"].startswith("MOL-") and sector in sectors):
            groups[(sector,float(r["decimalLatitude"]),float(r["decimalLongitude"]))].append(r)
    return [{"sector": sector, "lat": lat, "lon": lon, "rows": len(rows),
             "target_lots": [[r["catalogNumber"], int(float(r["individualcount"]))] for r in rows
                             if r["scientificName"] == "Opaliopsis atlantis"]}
            for (sector,lat,lon),rows in sorted(groups.items())]


def station_audit(packet):
    matched = {}
    lost = Counter()
    for p in packet["museum_points"]:
        hits = [s for s in packet["stations"] if s["sector"].lower() == p["sector"] and km(p,s) <= 0.040]
        if len(hits) != 1:
            lost[len(hits)] += p["rows"]
            continue
        s = hits[0]
        row = matched.setdefault(s["station"], {"coral":s["cup_coral"], "lots":[], "n":0})
        row["lots"].extend(p["target_lots"])
        row["n"] += p["rows"]
    return matched,lost


def verify(archives):
    manifest = read("sources.json")
    for name, entry in manifest["files"].items():
        assert hashlib.sha256((HERE/"sources"/name).read_bytes()).hexdigest() == entry["sha256"], name
    dates = read("calendar-evidence.json")
    stations = read("stations.json")
    if archives:
        paths = [Path(p) for p in archives]
        assert [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths] == dates["source_sha256"]
        original, updated = map(read_rows, paths)
        assert point_groups(original,stations["stations"]) == stations["museum_points"]
        assert audit(original,updated) == {k:v for k,v in dates.items() if k != "source_sha256"}
    assert dates["event_month_day"] == {"07-02":33436} and dates["undated"] == 1297
    assert dates["dated"] + dates["undated"] == dates["rows"] == 34733
    assert dates["exact_midyear"] == {"ordinary": 30086, "leap": 3350}
    assert dates["original_month_or_day_nonblank"] == 0
    assert dates["unique_lots_in_both"] == len(dates["matches"]) + sum(dates["excluded"].values())
    stats = tally(dates)
    assert (stats["all"]["lots"],stats["all"]["agree_july_2"],stats["all"]["distinct_months"]) == (1406,0,12)
    assert stats["within_one_km"]["lots"] == 1226
    matched, lost = station_audit(stations)
    positive = {station:row for station,row in matched.items() if row["lots"]}
    assert len(stations["stations"])==49 and len(matched)==40 and lost=={0:32}
    assert set(positive) == {"C2","C3","D3","D31"}
    assert sum(n for p in positive.values() for _,n in p["lots"]) == 10
    assert all(p["coral"] for p in positive.values())
    assert sum(p["coral"] for p in matched.values())==9
    assert sum(p["n"] for p in matched.values())==1085
    assert statistics.median(p["n"] for p in matched.values() if not p["lots"])==18.5
    assert statistics.median(p["n"] for p in positive.values())==52
    snail = source("snail-gbif.json.gz")
    assert snail["endOfRecords"] and snail["count"] == len(snail["results"]) == 49
    br = {r["catalogNumber"]:r for r in snail["results"] if r.get("institutionCode")=="MNRJ"}
    assert [(br[i]["individualCount"], br[i]["depth"],br[i]["decimalLongitude"]) for i in ("13615","13616")] == [(2,150,-46.865055),(3,150,-46.865055)]
    site={"lat":br["13615"]["decimalLatitude"], "lon":br["13615"]["decimalLongitude"]}
    assert round(km(site,{"lat":site["lat"],"lon":site["lon"]+40})) == 3959
    assert [int(source("etopo-"+i+".json")["value"]) for i in ("brazil","midatlantic")] == [-147,-4246]
    cv = {r["catalogNumber"] for r in snail["results"] if r.get("countryCode")=="CV"}
    assert len(cv)==8
    ob = source("snail-obis.json.gz")
    assert set(r["id"] for r in ob["results"]) == set(r["id"] for r in source("snail-synonym-obis.json.gz")["results"])
    assert ob["total"] == len(ob["results"]) == 14
    assert {r["catalogNumber"] for r in ob["results"] if r.get("country") == "Colombia"} == {lot for p in positive.values() for lot,_ in p["lots"]}
    assert source("anemone-gbif.json.gz")["count"]==2 and source("anemone-obis.json.gz")["total"] == 0
    assert [r["http://rs.tdwg.org/dwc/terms/scientificName"] for r in (source("vema.json.gz"),source("demeraby.json.gz"))]==["Actinauge richardi"]*2
    table=read("table-census.json")
    assert Counter(r["region"] for r in table) == {"West Atlantic":9,"East Atlantic":7,"Mediterranean":10}
    print("Verified 26 distribution-table rows, Colombian calendar and station matches, Brazilian vouchers and western anemone records.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives",nargs=2,metavar=("LEGACY_ZIP","REISSUE_ZIP"))
    parser.add_argument("--chart",action="store_true")
    args=parser.parse_args()
    if args.chart:
        months=tally(read("calendar-evidence.json"))["all"]["months"]
        print(*(months.get(m,0) for m in range(1,13)))
    else:
        verify(args.archives)
