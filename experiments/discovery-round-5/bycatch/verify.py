"""Reconstruct Brazilian specimen links and geographical controls from snapshots."""

from collections import Counter
from pathlib import Path
from itertools import chain
import gzip
import hashlib
import json
import math
import re
import sys

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"


def archive(name, ext="json"):
    body = gzip.decompress((SRC / (name + "." + ext + ".gz")).read_bytes()).decode()
    return json.loads(body) if ext == "json" else body


def terms(name):
    return {
        k.rsplit("/", 1)[-1]: v
        for k, v in archive(name).items()
        if k.startswith("http://rs.tdwg.org/dwc/terms/")
    }


def geo_km(lat, lon, lat2, lon2):
    y, y2 = map(math.radians, (lat, lat2))
    x = math.radians(lon2 - lon)
    h = math.sin((y2 - y) / 2) ** 2 + math.cos(y) * math.cos(y2) * math.sin(x / 2) ** 2
    return round(12742 * math.asin(math.sqrt(h)), 2)


def separated(a, b):
    return geo_km(
        a["latitude"], a["longitude"], b["decimalLatitude"], b["decimalLongitude"]
    )


def degmin(s):
    d, m = s.replace(",", ".").split("°")
    return -(float(d) + float(m) / 60)


def station_audit(museum, stations):
    paper = archive("kitahara-2009", "txt")
    pattern = r"(\d+)\s+(\d+°[\d,]+)’+\s+(\d+°[\d,]+)’+\s+(\d+)\s+\w+\s+([\d/—-]+)\s+BASTOS, 2004"
    matches = re.findall(pattern, paper)
    assert len(matches) == paper.count("BASTOS, 2004") == 8
    result = {}
    for number, lat, lon, depth, date in matches:
        day, month, year = date.split("/")
        prefix = "20" + year + "-" + month + ("-" + day if day.isdigit() else "")
        number = int(number)
        location = {"latitude": degmin(lat), "longitude": degmin(lon)}
        assert (
            separated(
                location,
                {
                    "decimalLatitude": stations[number]["latitude"],
                    "decimalLongitude": stations[number]["longitude"],
                },
            )
            == 0
        )
        ondate = [r for r in museum if r.get("eventDate", "").startswith(prefix)]
        near = [
            r
            for r in museum
            if r.get("decimalLatitude") is not None and separated(location, r) <= 2
        ]
        candidate = [
            r
            for r in ondate
            if r in near
            and r.get("depth") == int(depth)
            and day.isdigit()
            and r in programme(museum)
        ]
        result[number] = {
            "printed_date": date,
            "depth_m": int(depth),
            **location,
            "all_date_candidates": len(ondate),
            "nearby_in_year": [
                [
                    r["catalogNumber"],
                    r.get("eventDate"),
                    r.get("depth"),
                    r["scientificName"],
                ]
                for r in near
            ],
            "strict_catalogue_numbers": [r["catalogNumber"] for r in candidate],
        }
    return result


def programme(rs):
    return [
        r
        for r in rs
        if "proa" in r.get("locality", "").casefold()
        or "observador" in r.get("eventID", "").casefold()
    ]


def associations(museum):
    subset = programme(museum)
    by_id = {r["catalogNumber"]: r for r in subset}

    def info(n):
        r = by_id[n]
        return {
            k: r.get(k)
            for k in [
                "key",
                "catalogNumber",
                "fieldNumber",
                "eventDate",
                "scientificName",
                "recordedBy",
                "decimalLatitude",
                "decimalLongitude",
                "depth",
                "occurrenceRemarks",
                "identifiedBy",
                "dateIdentified",
            ]
        }

    source, child = terms("v6442"), terms("v7469")
    assert (
        "aderido" in source["occurrenceRemarks"]
        and "6442 (Thouarella sp.)" in child["occurrenceRemarks"]
    )
    assert all(
        source[k] == child[k]
        for k in [
            "fieldNumber",
            "verbatimCoordinates",
            "eventDate",
            "recordedBy",
            "minimumDepthInMeters",
        ]
    )
    assert child["scientificName"].split()[:2] == ["Caryophyllia", "antillarum"]
    links = {n: info(n) for n in ["6435", "6444", "6437", "6442", "7469", "6414"]}
    references = archive("ant-sw")
    country = archive("ant-br")
    obis = archive("ant-obis")
    assert all(
        d["count"] == len(d["results"]) and d["endOfRecords"]
        for d in (references, country)
    )
    assert obis["total"] == len(obis["results"])
    atlas = archive("revizee-2004", "txt")
    assert re.search(r"Caryophyllia antillarum Wells, 1971\s+25 \(1\)", atlas)
    haul = re.search(r"025\s+12/9/1996\s+3\s+(31°17,45)’\s+(49°42,33)’\s+(145)", atlas)
    assert haul
    lat = degmin(haul.group(1))
    published = -(25 + 16 / 60)
    return {
        "mnrj_year": len(museum),
        "programme": len(subset),
        "programme_with_nonempty_remarks": sum(
            bool(r.get("occurrenceRemarks")) for r in subset
        ),
        "madrepora_lots_with_primnoella": [
            r["catalogNumber"]
            for r in subset
            if r.get("species") == "Madrepora oculata"
            and "primnoella" in r.get("occurrenceRemarks", "").lower()
        ],
        "detailed_lots": links,
        "cup_coral_range": {
            "published_2012_southern_limit": published,
            "voucher_degrees_south": abs(by_id["7469"]["decimalLatitude"] - published),
            "voucher_km_south_in_latitude": geo_km(
                by_id["7469"]["decimalLatitude"], 0, published, 0
            ),
            "older_report_2004_haul_25": {
                "date": "1996-09-12",
                "latitude": lat,
                "longitude": degmin(haul.group(2)),
                "depth_m": int(haul.group(3)),
                "km_farther_south_than_2012": geo_km(lat, 0, published, 0),
            },
            "regional_gbif": [
                [r["key"], r.get("catalogNumber"), r.get("decimalLatitude")]
                for r in references["results"]
            ],
            "country_gbif": [
                [r["key"], r.get("locality"), r.get("decimalLatitude")]
                for r in country["results"]
            ],
            "regional_obis": [
                [r["occurrenceID"], r.get("eventDate"), r["decimalLatitude"]]
                for r in obis["results"]
            ],
            "accepted_aphia_id": archive("ant-worms")[0]["valid_AphiaID"],
            "registered_synonyms": [r["scientificname"] for r in archive("ant-syn")],
        },
    }


def compilation_checks(stations):
    text = archive("kitahara-2009", "txt")
    earlier = archive("kitahara-thesis", "txt")
    original = archive("pires-1997", "txt")
    taxa = {}
    for species, end in [
        ("Cladocora debilis", "Cladopsammia manuelensis"),
        ("Lophelia pertusa", "Madracis sp."),
        ("Javania cailleti", "Lophelia pertusa"),
    ]:
        section = text.split(species, 1)[1].split(end, 1)[0]
        pairs = [
            (int(n), int(q))
            for n, q in re.findall(r"(\d+)\s*\((\d+)(?:\)|(?=;))", section)
        ]
        repeated = [list(p) for p, count in Counter(pairs).items() if count > 1]
        taxa[species] = {
            "entry_count": len(pairs),
            "distinct_stations": len({n for n, _ in pairs}),
            "repeated_pairs": repeated,
            "raw_sum": sum(q for n, q in pairs),
            "sum_counting_identical_pairs_once": sum(q for n, q in set(pairs)),
        }
        if species == "Javania cailleti":
            jav_stations = [n for n, v in pairs]
    assert re.search(r"Cladocora\s+debilis\s+200\s+136\b[^\n]+\b75\b", earlier)
    assert re.search(r"Cladocora\s+debilis\s+165\s+163\b[^\n]+\b159\b", earlier)
    assert re.search(r"Lophelia\s+pertusa\s+400-800\s+169\b[^\n]+\b2\b", earlier)
    voucher = terms("javania-verbatim")
    assert (
        "MNRJ 02384" in original and "24°23.02" in original and "044°24.08" in original
    )
    assert "20 Jul 1987" in original and "34°23,02" in text and "20/07/87" in text
    assert voucher["catalogNumber"] == "2384" and voucher["individualCount"] == "55"
    later = stations[158]
    museum = next(
        r for r in archive("javania")["results"] if r["catalogNumber"] == "2384"
    )
    controls = archive("1987date")
    same = [
        r
        for r in controls["results"]
        if (r.get("decimalLatitude"), r.get("decimalLongitude"), r.get("depth"))
        == (museum["decimalLatitude"], museum["decimalLongitude"], museum["depth"])
    ]
    last = min(
        (stations[n] for n in jav_stations if n != 158), key=lambda r: r["latitude"]
    )
    return {
        "java_original": {
            "museum_record": museum["key"],
            "museum_count": museum["individualCount"],
            "same_day_museum_cnidarian_lots": controls["count"],
            "same_position_depth_date_lots": [r["catalogNumber"] for r in same],
            "paper_station_number": 158,
            "primary_1997_position": [degmin("24°23.02"), degmin("44°24.08")],
            "survey_vs_original_km": geo_km(
                later["latitude"],
                later["longitude"],
                degmin("24°23.02"),
                degmin("44°24.08"),
            ),
            "survey_vs_current_museum_km": separated(later, museum),
            "survey_depth_m": later["depth_m"],
            "bathymetry_at_survey": archive("etopo-station158")["value"],
            "bathymetry_at_museum": archive("etopo-2384")["value"],
            "other_southernmost_station": last["station"],
            "other_southernmost_latitude": last["latitude"],
            "change_survey_southern_limit_km_latitude": geo_km(
                later["latitude"], 0, last["latitude"], 0
            ),
        },
        "printed_station_count_checks": taxa,
        "cladocora_75_specimens_station_36_or_136_separation_km": geo_km(
            stations[36]["latitude"],
            stations[36]["longitude"],
            stations[136]["latitude"],
            stations[136]["longitude"],
        ),
    }


def main():
    for source in json.loads((HERE / "sources.json").read_text())["files"]:
        assert (
            hashlib.sha256((SRC / source["file"]).read_bytes()).hexdigest()
            == source["sha256"]
        ), source["file"]
    pages = [archive("mnrj-2002-0"), archive("mnrj-2002-300")]
    museum = list(chain.from_iterable(p["results"] for p in pages))
    assert (
        len(museum) == len({r["key"] for r in museum}) == pages[0]["count"]
        and pages[1]["endOfRecords"]
    )
    baseline = (
        HERE.parents[1] / "discovery-round-4/brazil/sources/kitahara-2008-stations.json"
    )
    stations = {r["station"]: r for r in json.loads(baseline.read_text())["stations"]}
    out = {
        "bastos_stations": station_audit(museum, stations),
        "association_screen": associations(museum),
        "compilation": compilation_checks(stations),
    }
    result = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if (HERE / "results.json").read_text() != result:
            raise SystemExit(
                "Brazilian station and attachment results differ from the archived calculation"
            )
        print("Brazilian specimen, attachment and range comparisons reproduced.")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
