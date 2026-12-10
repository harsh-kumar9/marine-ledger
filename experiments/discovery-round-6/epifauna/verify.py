"""Reconstruct historical station joins and bounded external checks, without network access."""
import bisect
import csv
import gzip
import hashlib
import itertools
import json
import math
import re
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
FISH = ROOT.parent / "fish"


def read(path):
    return json.loads(path.read_text())


def catalog(name):
    return json.loads(gzip.decompress((SOURCES / (name + ".json.gz")).read_bytes()))


def conditioned_overlap(stations, recorded, host):
    """Probability every focal report hits a host, conditional on the cruise/depth margins."""
    groups = defaultdict(list)
    for row in stations:
        i = row["station"]
        year = int(row["date"].split("/")[-1])
        sector = bisect.bisect_right((16, 33) if year == 1996 else (111, 126), i)
        band = bisect.bisect_right((150, 200, 250, 300, 400), row["depth_m"])
        groups[year, sector, band].append(i)
    prob = Fraction(1)
    margins = []
    for key, ids in sorted(groups.items()):
        k, h = len(recorded.intersection(ids)), len(host.intersection(ids))
        if k:
            margins.append({"year_sector0_depthband0":key, "n":len(ids), "host":h, "focal":k})
            prob *= Fraction(math.comb(h, k), math.comb(len(ids), k))
    return {"n":len(stations), "co_recorded":sorted(host & recorded),
            "host_total":sum(r["station"] in host for r in stations),
            "focal_strata":margins, "probability_all_given_margins":str(prob)}


def brazil():
    fish = read(FISH / "station-transcription.json")
    benthos = read(FISH / "benthos.json")
    taxa = read(ROOT / "hook-specimens.json")
    corals = benthos["octocorals"]
    prim = set(corals["Primnoella cf biserialis"] + corals["Primnoella sp."])
    beb = set(corals["Bebryce cf cinerea"])
    all_corals = set().union(*corals.values(), *benthos["hexacorals"].values())
    inverts = all_corals.union(benthos["sponge"], *benthos["other_hook_or_pargueira_invertebrates_by_group"].values())
    comparisons = {}
    events = {}
    for name, counts in taxa.items():
        if name == "source":
            continue
        focal = set(map(int, counts))
        events[name] = [{**{k:r[k] for k in ("station","date","depth_m","hooks","latitude_S","longitude_W")},
                         "reported_specimens":counts[str(r["station"])]} for r in fish if r["station"] in focal]
        comparisons[name] = {}
        for hname, host in (("Primnoella", prim), ("Bebryce", beb)):
            comparisons[name][hname] = {
                "all":conditioned_overlap(fish, focal, host),
                "invertebrate_reported":conditioned_overlap([r for r in fish if r["station"] in inverts], focal, host)}
    return {"events":events,"posthoc_comparisons":comparisons,"trawl_pool":{"taxon":"Cephalodiscus?","specimens":10,
            "positive_stations":None,"survey_design_southern_hauls":57+56}}


def catalogues():
    assert catalog("match-explicit")["usageKey"] == 2254434
    assert catalog("aphia")[0]["AphiaID"] == 264904
    responses = {k:catalog(k) for k in ("ceph-sw","ceph-names","ptero-sw","ptero-br","dated","event7","event114")}
    assert all(v["endOfRecords"] and len(v["results"]) == v["count"] for v in responses.values())
    lots = []
    dwc = "http://rs.tdwg.org/dwc/terms/"
    for name in ("qm1","qm2"):
        raw = catalog(name)
        lots.append({k:raw[dwc+k] for k in ("catalogNumber","verbatimLatitude","verbatimLongitude","locality",
                     "eventDate","locationRemarks","country","decimalLatitude","decimalLongitude")})
    assert {r["key"] for r in responses["ptero-br"]["results"]} == {catalog(k)["key"] for k in ("qm1","qm2")}
    assert {r["key"] for r in responses["ceph-names"]["results"]} == {catalog(k)["key"] for k in ("qm1","qm2")}
    nearby = [r for r in responses["dated"]["results"] if re.search(r"(?:\b652\b|\bDII0652\b)", " ".join(
        str(r.get(k,"")) for k in ("fieldNumber","locality","eventID","locationRemarks","locationID","verbatimLocality")))]
    position = [-54-4/60,-61-40/60]
    p,q = map(math.radians,position)
    a,b = map(math.radians,[float(lots[0]["decimalLatitude"]),float(lots[0]["decimalLongitude"])])
    distance = 12742*math.asin(math.sqrt(math.sin((a-p)/2)**2 + math.cos(a)*math.cos(p)*math.sin((b-q)/2)**2))
    obis = catalog("ceph-obisglob")
    assert len(obis["results"]) == obis["total"]
    in_box = [r["id"] for r in obis["results"] if r.get("decimalLatitude") is not None and
              r.get("decimalLongitude") is not None and -40 <= r["decimalLatitude"] <= -20 and -58 <= r["decimalLongitude"] <= -35]
    return {"gbif_counts":{k:v["count"] for k,v in responses.items()},"qm_source_fields":lots,
            "station_652_coordinate":position,"displacement_km":round(distance,1),
            "same_day_652_controls":len(nearby),"independent_british_lot":[r["key"] for r in nearby if r["key"]==1057352816],
            "class_box_country_codes":sorted({r["countryCode"] for r in responses["ptero-sw"]["results"]}),
            "obis_global":obis["total"],"obis_survey_box_ids":in_box,"mapped_qm_obis_ids":[r["occurrenceID"] for r in obis["results"]
            if r.get("occurrenceID","").split(":")[-1] in {lot["catalogNumber"] for lot in lots}]}


def ranks(values):
    return [sum(x < v for x in values) + (sum(x == v for x in values)+1)/2 for v in values]


def gulf():
    d = read(ROOT/"gulf-cover.json")
    star = d["star_qualified"]
    assert len(star)==9 and len(d["octocorals"])==10
    # Exchange sites only within each three-site region. The permutation holds the
    # star and coral marginal ranks fixed and samples the 216 allowed labelings.
    regions = [[i for i,reg in enumerate(d["region"]) if reg==name] for name in dict.fromkeys(d["region"])]
    orders = list(itertools.product(*(itertools.permutations(group) for group in regions)))
    yr = ranks(star)
    scores = {}
    for name, vals in {**d["octocorals"], "Depth midpoint (exploratory covariate)":d["depth_midpoint_m"]}.items():
        xr = ranks(vals)
        obs = sum(x*y for x,y in zip(xr,yr))
        perm = [sum(xr[i]*yr[j] for ids,shuffled in zip(regions,order) for i,j in zip(ids,shuffled)) for order in orders]
        center = statistics.mean(perm)
        scores[name] = {"spearman":round(statistics.correlation(xr,yr),4),
                        "spearman_without_site_9":round(statistics.correlation(ranks(vals[:-1]),ranks(star[:-1])),4),
                        "two_sided_region_permutation":str(Fraction(sum(abs(s-center)>=abs(obs-center)-1e-9 for s in perm),len(perm))),
                        "sites_positive_cover":sum(v>0 for v in vals)}
    final_cover = read(ROOT/"gulf-final-cover.json")
    four_cruise = {name:round(statistics.correlation(ranks(vals),ranks(final_cover["Astrocyclus"])), 4)
                   for name,vals in final_cover.items() if name not in {"source","Astrocyclus"}}
    with gzip.open(SOURCES/"m3-coral-survey.csv.gz", "rt", newline="") as handle:
        reader = csv.DictReader(handle)
        next(reader)  # ERDDAP units row
        records = list(reader)
    holdout = {"records":len(records),"distinct_photo_ids":len({r["SampleID"] for r in records}),
               "taxa":sorted({r["ScientificName"] for r in records}),
               "with_associated_taxa":sum(bool(r["AssociatedTaxa"]) for r in records),
               "with_image_url":sum(bool(r["ImageURL"]) for r in records)}
    return {"sites":len(star),"quadrats":sum(d["photos_1c"]+d["photos_m2"]), "rank_tests":scores,
            "four_cruise_spearman_includes_1997":four_cruise,"1998_holdout_coverage":holdout}


def main():
    manifest = read(SOURCES/"manifest.json")
    for filename, meta in (manifest["catalogues"] | manifest["additional_downloads"]).items():
        assert hashlib.sha256(gzip.decompress((SOURCES/filename).read_bytes())).hexdigest() == meta["raw_sha256"]
    for filename, meta in manifest["publication_pages"].items():
        assert hashlib.sha256((SOURCES/filename).read_bytes()).hexdigest() == meta["extract_sha256"]
    result = json.dumps({"brazil":brazil(),"catalogues":catalogues(),"gulf":gulf()},indent=2,ensure_ascii=False)+"\n"
    if "--check" in sys.argv:
        assert result == (ROOT/"results.json").read_text()
        print("Verified Brazilian epifauna, station 652, Gulf photographs and source hashes.")
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
