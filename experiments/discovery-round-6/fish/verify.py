"""Recompute the catch-effort contrasts from the printed REVIZEE station lists."""
import bisect
import itertools
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def joined():
    source = json.loads((ROOT / "benthos.json").read_text())
    coral = {i for group in ("octocorals", "hexacorals") for stations in source[group].values() for i in stations}
    sponge = set(source["sponge"])
    other = {i for stations in source["other_hook_or_pargueira_invertebrates_by_group"].values() for i in stations}
    rows = json.loads((ROOT / "station-transcription.json").read_text())
    assert [r["station"] for r in rows] == list(range(1,46)) + list(range(95,142))
    for r in rows:
        i = r["station"]
        season = int(r["date"].split("/")[-1])
        r["year"] = season
        r["sector"] = bisect.bisect_right((16,33) if season == 1996 else (111,126), i) + 1
        r["trip"] = f"{season}-{r['sector']}"
        r["band"] = bisect.bisect_right([150,200,250,300,400],r["depth_m"])
        r["any"] = i in coral | sponge
        r["coral"], r["sponge"], r["other"] = i in coral, i in sponge, i in other
        r["kg1000"] = 1000 * r["fish_kg"] / r["hooks"]
        h, m = map(int, r["soak"].split(":"))
        r["kg1000hr"] = r["kg1000"] * 60 / (h*60+m)
        r["occupied1000"] = 1000 * r["fish_hooks"] / r["hooks"]
        for key in ("latitude_S","longitude_W"):
            deg, minute = r[key].replace(",",".").split("°")
            r[key+"_decimal"] = float(deg) + float(minute)/60
    return rows


def doubled_centered_ranks(values):
    n = len(values)
    return [2 * sum(w < v for w in values) + sum(w == v for w in values) - n for v in values]


def comparison(rows, indicator="any", response="kg1000", by=("trip","band")):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in by)].append(r)
    total = lambda rs, field: sum(r[field] for r in rs)
    positive, other = ([r for r in rows if r[indicator]==b] for b in (True,False))
    result = {"N":len(rows), "positive":len(positive), "other":len(other),
              "positive_mean":statistics.mean(r[response] for r in positive),
              "other_mean":statistics.mean(r[response] for r in other)}
    diffs, weights, used, observed, dist = [], [], 0, 0, Counter({0:1})
    effects = []
    for name, rs in sorted(groups.items()):
        a = [r for r in rs if r[indicator]]
        b = [r for r in rs if not r[indicator]]
        if not a or not b:
            continue
        used += len(rs)
        w = len(a)*len(b)/len(rs)
        d = total(a,response)/len(a) - total(b,response)/len(b)
        weights.append(w)
        diffs.append(d*w)
        vals = [r[response] for r in rs]
        scores = doubled_centered_ranks(vals)
        observed += sum(score for r,score in zip(rs,scores) if r[indicator])
        # Exact subset-sum distribution even where a stratum has many hauls.
        choices = [Counter() for _ in range(len(a)+1)]
        choices[0][0] = 1
        for score in scores:
            for j in range(len(a),0,-1):
                for val,n in choices[j-1].items():
                    choices[j][val+score] += n
        new = Counter()
        for val,n in dist.items():
            for v,m in choices[-1].items():
                new[val+v] += n*m
        dist = new
        effects.append({"stratum":name,"n_positive":len(a),"n_other":len(b),"difference":round(d,3)})
    result.update({"mixed_strata":len(weights),"mixed_N":used,
                   "weighted_conditional_difference":sum(diffs)/sum(weights) if weights else None,
                   "rank_score":observed,"permutations":sum(dist.values()),
                   "two_sided_exact_rank_p":sum(c for v,c in dist.items() if abs(v)>=abs(observed))/sum(dist.values()),
                   "stratum_effects":effects})
    return result


def km(a,b):
    lat1,lon1,lat2,lon2 = map(math.radians,[a["latitude_S_decimal"],a["longitude_W_decimal"],b["latitude_S_decimal"],b["longitude_W_decimal"]])
    chord = math.sin((lat2-lat1)/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 12742 * math.asin(math.sqrt(chord))


def revisits(rows):
    sets = [[r for r in rows if r["year"]==y] for y in (1996,1997)]
    def nearest(r, candidates):
        valid = [(km(r,s),s["station"]) for s in candidates if s["sector"]==r["sector"] and abs(s["depth_m"]-r["depth_m"])<=25]
        return min((v for v in valid if v[0]<=20),default=(None,None))
    links = {r["station"]:nearest(r, sets[1-i]) for i in [0,1] for r in sets[i]}
    pairs = []
    lookup = {r["station"]:r for r in rows}
    for a in sets[0]:
        d,j = links[a["station"]]
        if j is None or links[j][1]!=a["station"]:
            continue
        b = lookup[j]
        change = None
        if a["any"] != b["any"]:
            change = (a["kg1000"]-b["kg1000"]) * (1 if a["any"] else -1)
        pairs.append({"station96":a["station"],"station97":j,"km":round(d,2),"positive96":a["any"],"positive97":b["any"],"positive_minus_other_kg1000":change})
    diffs = [p["positive_minus_other_kg1000"] for p in pairs if p["positive_minus_other_kg1000"] is not None]
    n = sum(d!=0 for d in diffs)
    k = sum(d>0 for d in diffs)
    return {"pairs":pairs,"matched":len(pairs),"discordant":len(diffs),"positive_year1996":sum(p["positive96"] and not p["positive97"] for p in pairs),
            "paired_mean":statistics.mean(diffs) if diffs else None,"higher":k,"non_ties":n,
            "sign_test_two_sided":min(1, 2*sum(math.comb(n,i) for i in range(min(k,n-k)+1))/2**n)}


def compute():
    rows = joined()
    result = {"primary":comparison(rows)}
    for name, indicator in [("coral","coral"),("sponge","sponge")]:
        result[name] = comparison(rows,indicator)
    for response in ("kg1000hr","occupied1000"):
        result[response] = comparison(rows,response=response)
    for year in (1996,1997):
        result[str(year)] = comparison([r for r in rows if r["year"]==year])
    result["other_benthic_record_as_control"] = comparison([r for r in rows if r["any"] or r["other"]])
    result["season_depth_only"] = comparison(rows,by=("year","band"))
    result["cruise_only"] = comparison(rows,by=("trip",))
    result["revisits"] = revisits(rows)
    result["coverage"] = {"hooks":sum(r["hooks"] for r in rows),"fish_kg":sum(r["fish_kg"] for r in rows),
                          "fish_hooks":sum(r["fish_hooks"] for r in rows),"other_only":sum(r["other"] and not r["any"] for r in rows)}
    return result


if __name__=="__main__":
    results = json.loads(json.dumps(compute()))
    if "--check" in sys.argv:
        assert results == json.loads((ROOT/"results.json").read_text())
        print("Verified REVIZEE fish contrasts and matched comparisons.")
    else:
        print(json.dumps(results,indent=2))
