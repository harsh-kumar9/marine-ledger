"""Build and replay a haul-level, depth-standardized MEDITS feather-star comparison."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
FULL_SHA256 = "8321af36e0c06a7bd9cea86e17609e0cb8b61091def74434089925423fda2a3f"
DESIGN_SHA256 = "2368118c7742c7992c31958b97232567448a7b8a00a2c4f52d38ac9fe3213399"
KEY = ("country", "area", "year", "month", "day", "vessel", "haul_number")
FIELDS = (
    *KEY,
    "mean_depth_m",
    "duration_min",
    "all_caught_recorded",
    "latitude",
    "longitude",
    "catch_rows",
    "other_echinoderm_rows",
    "star_rows",
)
EXTRACT = HERE / "hauls.csv.gz"


def number(s):
    try:
        return float(s)
    except ValueError:
        return -1


def coord(deg_min):
    n = float(deg_min)
    deg, minutes = divmod(n, 100)
    return deg + minutes / 60


def rebuild(file):
    assert hashlib.sha256(file.read_bytes()).hexdigest() == FULL_SHA256
    events = {}
    with ZipFile(file) as z:

        def table(stem):
            return csv.DictReader(
                io.TextIOWrapper(z.open("Demersal/" + stem + ".csv"), encoding="utf-8-sig")
            )

        for r in table("TA"):
            if r["name_of_survey"] != "MEDITS" or int(r["year"]) < 2008 or r["validity"] != "V":
                continue
            d1, d2 = [number(r[s]) for s in ("shooting_depth", "hauling_depth")]
            depth = (d1 + d2) / 2
            if min(d1, d2) <= 0 or not 80 <= depth <= 500 or number(r["hauling_duration"]) <= 0:
                continue
            k = tuple(r[s] for s in KEY)
            assert k not in events, k
            assert r["shooting_quadrant"] in ("1", "7")
            events[k] = {
                **dict(zip(KEY, k)),
                "mean_depth_m": depth,
                "duration_min": number(r["hauling_duration"]),
                "all_caught_recorded": int(r["recorded_species"] == "3"),
                "latitude": round(coord(r["shooting_latitude"]), 6),
                "longitude": round(
                    (1 if r["shooting_quadrant"] == "1" else -1) * coord(r["shooting_longitude"]), 6
                ),
                "catch_rows": 0,
                "star_rows": 0,
                "other_echinoderm_rows": 0,
            }
        for r in table("TB"):
            if r["name_of_survey"] != "MEDITS":
                continue
            k = tuple(r[s] for s in KEY)
            if k not in events:
                continue
            event = events[k]
            event["catch_rows"] += 1
            if number(r["nbtot"]) <= 0 and number(r["ptot"]) <= 0:
                continue
            if r["genus"] + r["species"] == "LEPRPHA":
                event["star_rows"] += 1
            elif r["catfau"].lower() in ("dec", "eec"):
                event["other_echinoderm_rows"] += 1
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, FIELDS, lineterminator="\n")
    writer.writeheader()
    for key, event in sorted(events.items()):
        if event["catch_rows"]:
            writer.writerow(event)
    EXTRACT.write_bytes(gzip.compress(out.getvalue().encode(), mtime=0))


def band(d):
    if d < 120:
        return 0
    if d < 200:
        return 1
    if d < 350:
        return 2
    return 3


def summarize(rows, repeated_cell=False):
    groups = [[] for _ in range(4)]
    for r in rows:
        groups[band(float(r["mean_depth_m"]))].append(r)
    stats = []
    for pool in groups:
        hits = sum(int(r["star_rows"]) > 0 for r in pool)
        if not repeated_cell:
            den = len(pool)
            num = hits
        else:
            # Each spatial cell contributes its mean across all visited hauls.
            cells = defaultdict(list)
            for r in pool:
                cell = (int(float(r["latitude"]) * 10 // 1), int(float(r["longitude"]) * 10 // 1))
                cells[cell].append(int(r["star_rows"]) > 0)
            den = len(cells)
            num = sum(statistics.mean(values) for values in cells.values())
        stats.append((hits, len(pool), num / den if den else None))
    fractions = [b[2] for b in stats]
    ratio = None
    if all(f is not None for f in fractions) and sum(fractions[:2]) > 0:
        ratio = sum(fractions[2:]) / sum(fractions[:2])
    depths = [float(r["mean_depth_m"]) for r in rows if int(r["star_rows"])]
    return dict(
        depths_positive_median=statistics.median(depths) if depths else None,
        depths_surveyed_median=(
            statistics.median(float(r["mean_depth_m"]) for r in rows) if rows else None
        ),
        years_with_detection=sorted({int(r["year"]) for r in rows if int(r["star_rows"])}),
        positive_hauls=len(depths),
        total_hauls=len(rows),
        bands=stats,
        standardized_deep_to_shelf_ratio=ratio,
        eligible=min(b[1] for b in stats) >= 10
        and len(depths) >= 5
        and len({r["year"] for r in rows if int(r["star_rows"])}) >= 2,
    )


def analyze():
    assert hashlib.sha256((HERE / "design.json").read_bytes()).hexdigest() == DESIGN_SHA256
    manifest = json.loads((HERE / "sources.json").read_bytes())
    assert hashlib.sha256(EXTRACT.read_bytes()).hexdigest() == manifest["hashes"][EXTRACT.name]
    with gzip.open(EXTRACT, "rt") as s:
        rows = list(csv.DictReader(s))
    by_key = defaultdict(list)
    for r in rows:
        unit = r["country"] + "/" + r["area"]
        period = "earlier" if int(r["year"]) <= 2015 else "later"
        by_key[unit, period].append(r)
    results = {}
    for (unit, period), group in sorted(by_key.items()):
        g = results.setdefault(unit, {})
        durations = Counter(float(r["duration_min"]) for r in group)
        g[period] = {
            "all": summarize(group),
            "other_echinoderm": summarize([r for r in group if int(r["other_echinoderm_rows"])]),
            "all_caught_code_3": summarize([r for r in group if int(r["all_caught_recorded"])]),
            "30min": summarize([r for r in group if float(r["duration_min"]) == 30]),
            "60min": summarize([r for r in group if float(r["duration_min"]) == 60]),
            "cell_weighted": summarize(group, True),
            "duration_counts": dict(sorted(durations.items())),
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild-from", type=Path)
    a = parser.parse_args()
    if a.rebuild_from:
        rebuild(a.rebuild_from)
    result = analyze()
    print(json.dumps(result, indent=2, allow_nan=False))
