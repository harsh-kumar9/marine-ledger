"""Report intervening survey years at every grid/depth ground with two positive endpoints."""

import csv
import gzip
import hashlib
import json
import math
from collections import defaultdict
from analyze import EXTRACT
from persistence import HERE, distance, selected_pairs


DESIGN = "62f8a3ffa7bbb06cea8b5cc1d6d8bc3b46e51a2487caedd1833ba2ef675b9141"


def intermediate():
    assert hashlib.sha256((HERE / "intermediate-design.json").read_bytes()).hexdigest() == DESIGN
    pairs = [p for p in selected_pairs() if p["first"]["star_rows"] and p["last"]["star_rows"]]
    with gzip.open(EXTRACT, "rt") as f:
        rows = list(csv.DictReader(f))
    by_ground = defaultdict(list)
    occupied = defaultdict(set)
    for r in rows:
        for k in ["latitude", "longitude", "mean_depth_m"]:
            r[k] = float(r[k])
        for k in ["year", "star_rows", "other_echinoderm_rows"]:
            r[k] = int(r[k])
        area = r["country"] + "/" + r["area"]
        cell = (math.floor(r["latitude"] * 10), math.floor(r["longitude"] * 10))
        key = area, cell, math.floor(r["mean_depth_m"] / 50) * 50
        by_ground[key].append(r)
        if r["star_rows"]:
            occupied[area, r["year"]].add(cell)
    result = []
    for p in pairs:
        first, last = p["first"], p["last"]
        cell = tuple(p["grid"])
        all_rows = by_ground[p["unit"], cell, p["depth_band_lower_m"]]
        years = []
        for y in range(first["year"] + 1, last["year"]):
            select = [r for r in all_rows if r["year"] == y]
            close = [r for r in select if distance(first, r) <= 3]
            years.append(
                dict(
                    year=y,
                    hauls=len(select),
                    positive_hauls=sum(bool(r["star_rows"]) for r in select),
                    close_hauls=len(close),
                    close_positive_hauls=sum(bool(r["star_rows"]) for r in close),
                    other_cell_recorded=bool(occupied[p["unit"], y] - {cell}),
                )
            )
        result.append(
            dict(
                unit=p["unit"],
                cell=cell,
                depth_band_lower_m=p["depth_band_lower_m"],
                first_year=first["year"],
                last_year=last["year"],
                start_position=[first["latitude"], first["longitude"]],
                endpoint_mean_depths_m=[first["mean_depth_m"], last["mean_depth_m"]],
                intervening=years,
            )
        )
    return result


if __name__ == "__main__":
    print(json.dumps(intermediate(), indent=2))
