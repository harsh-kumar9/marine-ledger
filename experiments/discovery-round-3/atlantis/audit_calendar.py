"""Rebuild the audit of the legacy Colombian archive and the later Makuriwa release."""
import argparse
import calendar
import csv
import datetime as dt
import hashlib
import io
import json
import math
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path


def read_rows(path):
    with zipfile.ZipFile(path) as archive:
        with archive.open("occurrence.txt") as source:
            return list(csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig"), delimiter="\t"))


def unique_lots(rows, pattern):
    lots = defaultdict(list)
    for row in rows:
        match = re.fullmatch(pattern, row["catalogNumber"], re.I)
        if match:
            lots[int(match[1])].append(row)
    return {key: values[0] for key, values in lots.items() if len(values) == 1}


def km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, [a["lat"], a["lon"], b["lat"], b["lon"]])
    chord = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 12742.0176*math.asin(math.sqrt(chord))


def coordinates(row):
    try:
        return {"lat": float(row["decimalLatitude"]), "lon": float(row["decimalLongitude"])}
    except (TypeError, ValueError):
        return None


def binomial(row):
    parts = row["scientificName"].strip().casefold().split()
    if len(parts) >= 2 and re.fullmatch("[a-z-]+", parts[1]) and parts[1] not in {"sp", "spp", "cf", "aff"}:
        return tuple(parts[:2])


def audit(old, new):
    dated = [r for r in old if r["eventDate"]]
    by_day = Counter(row["eventDate"][5:10] for row in dated)
    midpoint = Counter()
    for row in dated:
        stamp = dt.datetime.fromisoformat(row["eventDate"].replace("Z", "+00:00"))
        start = dt.datetime(stamp.year, 1, 1, tzinfo=dt.timezone.utc)
        end = start.replace(year=start.year + 1)
        if stamp == start + (end - start) / 2:
            midpoint["leap" if calendar.isleap(stamp.year) else "ordinary"] += 1
    older = unique_lots([r for r in old if r["institutionCode"] == "INVEMAR" and r["collectionCode"] == "MHNMC"], r"MOL-(\d+)")
    newer = unique_lots(new, r"INV MOL\s*(\d+)")
    shared = sorted(older.keys() & newer.keys())
    matches = []
    excluded = Counter()
    for key in shared:
        a, b = older[key], newer[key]
        if binomial(a) is None or binomial(a) != binomial(b):
            excluded["binomial"] += 1
            continue
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b["eventDate"]):
            excluded["date_precision"] += 1
            continue
        date = dt.date.fromisoformat(b["eventDate"])
        if a["year"] != str(date.year) or not a["eventDate"]:
            excluded["year_or_missing_legacy_date"] += 1
            continue
        origin, destination = coordinates(a), coordinates(b)
        distance = km(origin,destination) if origin and destination else None
        matches.append({"lot": key, "legacy": a["eventDate"][:10], "reissue": date.isoformat(), "distance_km": round(distance,5) if distance is not None else None})
    return {
        "rows": len(old), "dated": len(dated), "undated": len(old)-len(dated),
        "event_month_day": dict(by_day), "exact_midyear": dict(midpoint), "original_month_or_day_nonblank": sum(bool(r["month"] or r["day"]) for r in dated),
        "original_year_matches": sum(r["year"] == r["eventDate"][:4] for r in dated),
        "original_year_blank": sum(not r["year"] for r in dated),
        "distinct_names_with_dates": len({r["scientificName"] for r in dated if r["scientificName"]}),
        "reissue_rows": len(new), "unique_legacy_mollusc_lots":len(older), "unique_reissue_mollusc_lots":len(newer),
        "unique_lots_in_both":len(shared), "excluded":dict(excluded), "comparable": len(matches), "matches":matches,
    }


def tally(packet):
    rows = packet["matches"]
    exact = [r for r in rows if r["distance_km"] is not None and r["distance_km"] <= 1]
    def summarize(group):
        dates = [dt.date.fromisoformat(r["reissue"]) for r in group]
        return {"lots":len(group), "agree_july_2":sum(r["legacy"]==r["reissue"] for r in group),
                "distinct_reissued_dates":len(set(dates)), "distinct_months":len({d.month for d in dates}),
                "month_end":sum(d.day==calendar.monthrange(d.year,d.month)[1] for d in dates),
                "months":dict(sorted(Counter(d.month for d in dates).items()))}
    return {"all":summarize(rows),"within_one_km":summarize(exact)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("legacy_zip",type=Path)
    parser.add_argument("reissue_zip",type=Path)
    parser.add_argument("--save",type=Path)
    args = parser.parse_args()
    packet = audit(read_rows(args.legacy_zip),read_rows(args.reissue_zip))
    packet["source_sha256"] = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (args.legacy_zip,args.reissue_zip)]
    if args.save:
        args.save.write_text(json.dumps(packet, indent=2)+"\n")
    print(json.dumps({k:v for k,v in packet.items() if k!="matches"},indent=2))
    print(json.dumps(tally(packet),indent=2))
