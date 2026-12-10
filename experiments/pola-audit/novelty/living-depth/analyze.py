"""Replay within-cruise, within-taxon Pola depth contrasts, with exact fixed-count randomization."""

import csv
import hashlib
import io
import itertools
import json
import math
import statistics
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
CENSUS = HERE.parent / "census/printed.txt"
DESIGN = "100e073bf8b5156ccd29648c2a57eacc99e6ffead0f1a489d2bb1837a659c918"
MEDIAN = statistics.median


def read_groups():
    assert hashlib.sha256((HERE / "design.json").read_bytes()).hexdigest() == DESIGN
    with (HERE / "station-depths.tsv").open() as f:
        station = {
            int(r["station"]): (int(r["year"]), int(r["printed_depth_m"]))
            for r in csv.DictReader(f, delimiter="\t")
        }
    with ZipFile(HERE / "../../sources/pola-dwca.zip") as z:
        events = list(csv.DictReader(io.TextIOWrapper(z.open("event.txt")), delimiter="\t"))
    mismatch = []
    year_mismatches = []
    for e in events:
        n = int(e["locality"][7:])
        assert e["minimumDepthInMeters"] == e["maximumDepthInMeters"] and station[n][0] == int(
            e["eventDate"][:4]
        )
        if station[n][0] != int(e["year"]):
            year_mismatches.append([n, station[n][0], int(e["year"])])
        if station[n][1] != int(e["minimumDepthInMeters"]):
            mismatch.append([n, station[n][1], int(e["minimumDepthInMeters"])])
    assert year_mismatches == [[293, 1894, 1804]]
    assert mismatch == [[27, 1765, 1756]] and len(station) == 55 and len(events) == 54
    groups = defaultdict(list)
    for line in CENSUS.read_text().splitlines():
        if line.startswith("#"):
            continue
        page, s, *tokens = line.split()
        n = int(s)
        year, depth = station[n]
        for t in tokens:
            groups[(year, t.lstrip("*"))].append(
                dict(station=n, depth=depth, marked=t.startswith("*"), page=int(page))
            )
    assert all(len({r["station"] for r in rs}) == len(rs) for rs in groups.values())
    return groups


def mixed(groups):
    return {
        k: rs
        for k, rs in groups.items()
        if any(r["marked"] for r in rs) and any(not r["marked"] for r in rs)
    }


def effects(a, b):
    return MEDIAN(b) - MEDIAN(a), max(b) - max(a)


def observed(groups):
    values = []
    for rs in groups.values():
        a = [r["depth"] for r in rs if r["marked"]]
        b = [r["depth"] for r in rs if not r["marked"]]
        values.append(effects(a, b))
    d, m = zip(*values)
    return {
        "groups": len(d),
        "median_depth_difference_m": MEDIAN(d),
        "max_depth_difference_median_m": MEDIAN(m),
        "n_median_positive": sum(v > 0 for v in d),
        "n_median_negative": sum(v < 0 for v in d),
        "n_max_positive": sum(v > 0 for v in m),
        "n_max_negative": sum(v < 0 for v in m),
        "median_pooled_max_extension_m": MEDIAN(max(0, v) for v in m),
    }


def individual_permutations(rs):
    depths = [r["depth"] for r in rs]
    n_live = sum(r["marked"] for r in rs)
    dist = [Counter(), Counter()]
    for drawn in itertools.combinations(range(len(rs)), n_live):
        selected = set(drawn)
        a = [d for i, d in enumerate(depths) if i in selected]
        b = [d for i, d in enumerate(depths) if i not in selected]
        for counter, stat in zip(dist, effects(a, b)):
            counter[stat] += 1
    return dist


def sum_probability(probabilities):
    # Poisson-binomial PMF. We use exact rational arithmetic across all group assignments.
    dist = [Fraction(1)]
    for p in probabilities:
        nxt = [Fraction(0)] * (len(dist) + 1)
        for i, v in enumerate(dist):
            nxt[i] += v * (1 - p)
            nxt[i + 1] += v * p
        dist = nxt
    return dist


def median_upper(dists, threshold):
    if len(dists) % 2 == 0:
        half = len(dists) // 2

        def probability(d, pred):
            return Fraction(sum(v for x, v in d.items() if pred(x)), sum(d.values()))

        p_lt = [probability(d, lambda x: x < threshold) for d in dists]
        chance = sum(sum_probability(p_lt)[:half])
        # Exactly half the observations fall below threshold. Partition by the
        # largest of those lower observations, lo. The upper median must be at
        # least 2*threshold-lo for the mean of the central pair to qualify.
        for lo in sorted({x for d in dists for x in d if x < threshold}):
            hi = 2 * threshold - lo

            def partition(inclusive):
                poly = [Fraction(1)]
                for d in dists:
                    l = probability(d, (lambda x: x <= lo) if inclusive else (lambda x: x < lo))
                    h = probability(d, lambda x: x >= hi)
                    nxt = [Fraction(0)] * min(len(poly) + 1, half + 1)
                    for i, v in enumerate(poly):
                        nxt[i] += h * v
                        if i + 1 < len(nxt):
                            nxt[i + 1] += l * v
                    poly = nxt
                return poly[half]

            chance += partition(True) - partition(False)
        return chance
    probs = [
        Fraction(sum(v for k, v in d.items() if k >= threshold), sum(d.values())) for d in dists
    ]
    return sum(sum_probability(probs)[len(dists) // 2 + 1 :])


def equal_count_max(rs):
    a = [r["depth"] for r in rs if r["marked"]]
    b = [r["depth"] for r in rs if not r["marked"]]
    n = min(len(a), len(b))
    return Counter(
        max(bb) - max(aa)
        for aa in itertools.combinations(a, n)
        for bb in itertools.combinations(b, n)
    )


def summarize():
    source = json.loads((HERE / "sources.json").read_bytes())
    for fname, digest in source["inputs"].items():
        assert hashlib.sha256((HERE / fname).read_bytes()).hexdigest() == digest
    for row in source["requests"]:
        assert hashlib.sha256((HERE / row["file"]).read_bytes()).hexdigest() == row["sha256"]
    groups = read_groups()
    keep = mixed(groups)
    stations = {r["station"] for rs in keep.values() for r in rs}
    out = observed(keep)
    details = []
    mdist = []
    xdist = []
    equal = []
    for (year, name), rs in sorted(keep.items()):
        a = [r["depth"] for r in rs if r["marked"]]
        b = [r["depth"] for r in rs if not r["marked"]]
        median, maxdiff = effects(a, b)
        local_m, local_x = individual_permutations(rs)
        mdist.append(local_m)
        xdist.append(local_x)
        equal.append(equal_count_max(rs))
        details.append(
            dict(
                year=year,
                historical_taxon=name,
                marked_n=len(a),
                unmarked_n=len(b),
                median_difference_m=median,
                maximum_difference_m=maxdiff,
                occurrences=rs,
            )
        )
    out["primary_p_one_sided"] = float(median_upper(mdist, out["median_depth_difference_m"]))
    out["secondary_max_median_p_one_sided"] = float(
        median_upper(xdist, out["max_depth_difference_median_m"])
    )
    prob_more = [Fraction(sum(v for k, v in d.items() if k > 0), sum(d.values())) for d in xdist]
    out["secondary_n_extending_expected_with_fixed_counts"] = float(sum(prob_more))
    out["secondary_n_extending_p_one_sided"] = float(
        sum(sum_probability(prob_more)[out["n_max_positive"] :])
    )
    # Subsample the observed groups to equal counts, retaining all observed depths
    # on the smaller side. This draw distribution quantifies sampling sensitivity.
    import random

    rng = random.Random(1896)
    possible = []
    for d in equal:
        possible.append([v for v, n in d.items() for _ in range(n)])
    stats = sorted(MEDIAN([rng.choice(d) for d in possible]) for _ in range(100000))
    out["balanced_subsampling_draws"] = len(stats)
    out["balanced_subsampling_median_of_max_differences_m"] = MEDIAN(stats)
    out["balanced_subsampling_central_95_percent_range_m"] = [stats[2499], stats[97499]]
    out["total_taxon_cruises"] = len(groups)
    out["total_station_pairs"] = sum(map(len, groups.values()))
    out["eligible_occurrences"] = sum(map(len, keep.values()))
    out["eligible_marked"] = sum(r["marked"] for rs in keep.values() for r in rs)
    out["eligible_stations"] = len(stations)
    out["all_stations"] = len({r["station"] for rs in groups.values() for r in rs})
    out["fixed_count_configurations"] = math.prod(sum(d.values()) for d in mdist)
    out["contributing_by_cruise"] = {
        str(y): observed({k: v for k, v in keep.items() if k[0] == y})
        for y in sorted({k[0] for k in keep})
    }
    out["omit_cruise"] = {
        str(y): observed({k: v for k, v in keep.items() if k[0] != y})
        for y in sorted({k[0] for k in keep})
    }
    out["omit_station"] = {
        str(n): observed(mixed({k: [r for r in rs if r["station"] != n] for k, rs in keep.items()}))
        for n in sorted(stations)
    }
    # Known conflict: Adriatic station table stars Anomia at 292 but account 63 does not.
    conflict = {
        (y, t): [
            dict(r, marked=False) if (y, t, r["station"]) == (1894, "Anomia.ephippium", 292) else r
            for r in rs
        ]
        for (y, t), rs in keep.items()
    }
    out["using_account_63_condition_at_292"] = observed(mixed(conflict))
    out["omit_adriatic_nassa_pooled_prose"] = observed(
        {k: rs for k, rs in keep.items() if k != (1894, "Nassa.limata")}
    )
    out["explicit_shell_material_examples"] = {
        "1893 Lyonsia.aegeensis": [199, 213, 237],
        "1894 Pecten.bruei": [298, 385],
    }
    out["ledger"] = details
    return out


if __name__ == "__main__":
    print(json.dumps(summarize(), ensure_ascii=False, indent=2))
