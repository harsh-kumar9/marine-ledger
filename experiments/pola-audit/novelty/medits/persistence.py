"""Test later feather-star catches at a single preselected pair of hauls per ground."""

import csv
import gzip
import hashlib
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from analyze import analyze, EXTRACT

HERE = Path(__file__).resolve().parent
DESIGN = "badf8b682bf9fa264d30e378d792c3a90793090b49c36a307a259985c0f3cab2"


def distance(r, s):
    a, b, c, d = map(math.radians, [r["latitude"], r["longitude"], s["latitude"], s["longitude"]])
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def selected_pairs():
    profiles = analyze()
    eligible = {
        name
        for name, p in profiles.items()
        if all(p.get(period, {}).get("all", {}).get("eligible") for period in ("earlier", "later"))
    }
    with gzip.open(EXTRACT, "rt") as f:
        raw = list(csv.DictReader(f))
    rows = []
    positive_cells = defaultdict(set)
    for r in raw:
        unit = r["country"] + "/" + r["area"]
        if unit not in eligible:
            continue
        for k in ("latitude", "longitude", "mean_depth_m", "duration_min", "haul_number"):
            r[k] = float(r[k])
        for k in (
            "year",
            "month",
            "day",
            "star_rows",
            "other_echinoderm_rows",
            "all_caught_recorded",
        ):
            r[k] = int(r[k])
        cell = (math.floor(r["latitude"] * 10), math.floor(r["longitude"] * 10))
        r["unit"] = unit
        r["cell"] = cell
        rows.append(r)
        if r["star_rows"]:
            positive_cells[unit, r["year"]].add(cell)
    grounds = defaultdict(list)
    for r in rows:
        if positive_cells[r["unit"], r["year"]] - {r["cell"]}:
            band = math.floor(r["mean_depth_m"] / 50)
            grounds[r["unit"], r["cell"], band].append(r)
    pairs = []
    for (unit, cell, band), pool in sorted(grounds.items()):
        pool.sort(key=lambda r: (r["year"], r["month"], r["day"], r["vessel"], r["haul_number"]))
        early = pool[0]
        late = pool[-1]
        km = distance(early, late)
        if not early["year"] <= 2015 < late["year"] or km > 10:
            continue
        pairs.append(
            {
                "unit": unit,
                "grid": list(cell),
                "depth_band_lower_m": 50 * band,
                "gap_years": late["year"] - early["year"],
                "km": round(km, 5),
                "first": early,
                "last": late,
            }
        )
    return pairs


def exact(groups):
    # Under fixed margins each stratum's overlap count is hypergeometric.
    # Convolve PMFs to calculate the upper tail for their sum.
    dist = [1.0]
    observed = expected = informative = informative_pairs = 0
    for pool in groups.values():
        n = len(pool)
        a = sum(x["first"]["star_rows"] > 0 for x in pool)
        b = sum(x["last"]["star_rows"] > 0 for x in pool)
        observed += sum(x["first"]["star_rows"] > 0 and x["last"]["star_rows"] > 0 for x in pool)
        expected += a * b / n
        if 0 < a < n and 0 < b < n:
            informative += 1
            informative_pairs += n
        pmf = [0.0] * (min(a, b) + 1)
        for k in range(max(0, a + b - n), min(a, b) + 1):
            pmf[k] = math.comb(a, k) * math.comb(n - a, b - k) / math.comb(n, b)
        nxt = [0.0] * (len(dist) + len(pmf) - 1)
        for i, x in enumerate(dist):
            for j, y in enumerate(pmf):
                nxt[i + j] += x * y
        dist = nxt
    assert abs(sum(dist) - 1) < 1e-9
    return dict(
        observed=observed,
        expected=round(expected, 5),
        p_ge_observed=sum(dist[observed:]),
        informative_strata=informative,
        informative_pairs=informative_pairs,
    )


def summary(pairs):
    groups = defaultdict(list)
    spatial = defaultdict(list)
    count = Counter()
    for p in pairs:
        a, b = p["first"], p["last"]
        groups[p["unit"], p["depth_band_lower_m"], a["year"], b["year"]].append(p)
        spatial[p["unit"], p["depth_band_lower_m"], tuple(c // 5 for c in p["grid"])].append(p)
        count[bool(a["star_rows"]), bool(b["star_rows"])] += 1
    return dict(
        pairs=len(pairs),
        repeats=count[True, True],
        early_only=count[True, False],
        late_only=count[False, True],
        neither=count[False, False],
        blocks=len({(p["unit"], tuple(c // 5 for c in p["grid"])) for p in pairs}),
        gaps_year_min_median_max=(
            [
                min(p["gap_years"] for p in pairs),
                statistics.median(p["gap_years"] for p in pairs),
                max(p["gap_years"] for p in pairs),
            ]
            if pairs
            else None
        ),
        median_offset_km=statistics.median(p["km"] for p in pairs) if pairs else None,
        depth_and_year_conditional=exact(groups),
        depth_and_half_degree_conditional=exact(spatial),
    )


def results():
    assert hashlib.sha256((HERE / "persistence-design.json").read_bytes()).hexdigest() == DESIGN
    pairs = selected_pairs()
    return {
        "all": summary(pairs),
        "close_3km": summary([p for p in pairs if p["km"] <= 3]),
        "other_echinoderm_both": summary(
            [
                p
                for p in pairs
                if p["first"]["other_echinoderm_rows"] and p["last"]["other_echinoderm_rows"]
            ]
        ),
        "duration_diff_max5min": summary(
            [p for p in pairs if abs(p["first"]["duration_min"] - p["last"]["duration_min"]) <= 5]
        ),
        "eight_years_or_more": summary([p for p in pairs if p["gap_years"] >= 8]),
        "by_unit": {
            unit: summary([p for p in pairs if p["unit"] == unit])
            for unit in sorted({p["unit"] for p in pairs})
        },
        "pairs": pairs,
    }


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
