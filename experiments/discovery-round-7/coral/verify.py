"""Rebuild the depth and event evidence from retained provider responses."""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
EARLIER = HERE.parent.parent / "discovery-round-6" / "attachment"
DWC = "http://rs.tdwg.org/dwc/terms/"


def read(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def source(name):
    return read(SOURCES / (name + ".json.gz"))


def limits(rows):
    def extent(field):
        values = [row[field] for row in rows if row.get(field) is not None]
        return [round(min(values), 5), round(max(values), 5)] if values else None
    return {"rows": len(rows), "depth_midpoint_m": extent("depth"),
            "latitude_deg": extent("decimalLatitude"), "longitude_deg": extent("decimalLongitude")}


def calculate():
    names = ["antillarum", "barbadensis", "zopyros"]
    data = {name: source(name)["results"] for name in names[1:]}
    data[names[0]] = read(EARLIER / "all-antillarum.json.gz")["results"]
    facts = json.loads((EARLIER / "mcz-source-facts.json").read_text())
    moved = {}
    for row in data["antillarum"]:
        designations = facts.get(row.get("catalogNumber"), {}).get("dated_type_designations", [])
        for designation in designations:
            for name in names[1:]:
                if designation["name"] == "Caryophyllia " + name:
                    assert row["institutionCode"] == "MCZ"
                    moved[row["key"]] = name
    assert Counter(moved.values()) == {"barbadensis": 3, "zopyros": 2}
    corrected = {name: [] for name in names}
    for name, rows in data.items():
        for row in rows:
            corrected[moved.get(row["key"], name)].append(row)

    groups = {
        "all": lambda row: True,
        "preserved": lambda row: row.get("basisOfRecord") == "PRESERVED_SPECIMEN",
        "museum_named": lambda row: row.get("basisOfRecord") == "PRESERVED_SPECIMEN"
        and row.get("institutionCode") not in (None, "HEX", "WoRMS Editorial Board"),
        "Harvard": lambda row: row.get("institutionCode") == "MCZ",
    }
    ranges = {}
    for name in names:
        ranges[name] = {
            group: [limits([row for row in variant[name] if keep(row)])
                    for variant in (data, corrected)]
            for group, keep in groups.items()
        }

    paris = {}
    for row in data["barbadensis"]:
        if row.get("institutionCode") != "MNHN":
            continue
        raw = source("paris-" + str(row["key"]))
        identification, = raw["extensions"][DWC + "Identification"]
        assert identification[DWC + "specificEpithet"] == "barbadensis"
        assert identification[DWC + "identifiedBy"] in {"Zibrowius H.", "Zibrowius"}
        assert not identification.get(DWC + "identificationQualifier")
        station = raw[DWC + "fieldNumber"].split("-")[-1]
        paris[station] = [raw[DWC + "catalogNumber"], int(raw[DWC + "individualCount"]),
                          int(raw[DWC + "minimumDepthInMeters"]), int(raw[DWC + "maximumDepthInMeters"])]
    assert paris["DC55"][1:] == [3, 780, 795]
    assert paris["DC73"][1:] == [1, 607, 620]
    assert paris["DC48"][1:] == [2, 250, 300]

    records = source("1969p991")["results"]
    station = Counter()
    for row in records:
        if row.get("fieldNumber") not in {"P991", "PIL991", "Pillsburry 991", "Pillsbury 991"}:
            continue
        midpoint, span = row.get("depth"), row.get("depthAccuracy")
        depth = "unknown" if midpoint is None else f"{midpoint - span:g}-{midpoint + span:g}"
        station[row["institutionCode"] + " " + depth] += 1
    assert station == {"USNM 187-622": 21, "UF 205-308": 4, "UM-RSMAS 292-563": 3, "UM-RSMAS unknown": 1}
    paratype = source("smithsonian46859")
    assert (paratype[DWC + "catalogNumber"], paratype[DWC + "fieldNumber"],
            paratype[DWC + "maximumDepthInMeters"]) == ("USNM 46859", "P991", "622.0")
    assert source("mczgenus")["endOfRecords"] and source("mczgenus")["count"] == 184
    assert not any("corrugata" in str(r).lower() for r in source("mczgenus")["results"])
    by_name = {"berteriana": 0}
    for name in ("cornuformis", "polygona", "paucipalata", "caribbeana", "corrugata", "parvulus"):
        first = source(name)
        entries = first["results"]
        if not first["endOfRecords"]:
            entries += source(name + "2")["results"]
        assert len({r["key"] for r in entries}) == first["count"]
        by_name[name] = len(entries)
    by_name["berteriana"] = sum(len(read(EARLIER / f)["results"]) for f in
                                  ("all-berteriana.json.gz", "all-berteriana-offset300.json.gz"))
    cuba = sum(r.get("depth") == 365.76 and r.get("institutionCode") == "MCZ"
               for r in source("1939station3332")["results"])
    transect = sum(r.get("depth") == 2000 for r in source("1964station61")["results"])
    assert (cuba, transect) == (46, 25)
    return {"changed_gbif_ids": moved, "ranges": ranges, "paris_lots": paris,
            "named_P991_records": dict(station), "transfer_name_search_rows": by_name,
            "Atlantis_controls_same_depth": {"Cuba_1939": cuba, "transect_1964": transect}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="compare against the archived result")
    args = ap.parse_args()
    output = json.dumps(calculate(), indent=2, sort_keys=True) + "\n"
    if args.check:
        if output != (HERE / "results.json").read_text():
            raise SystemExit("results.json differs from the recomputed result")
        print("Five type revisions, three independent MD55 tow depths and the P991 control agree.")
    else:
        print(output, end="")
