"""Verify the frozen museum exports and source documents without network access or file changes."""

import argparse
import gzip
import hashlib
import json
from math import asin, cos, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DWC = "http://rs.tdwg.org/dwc/terms/"


def read(file):
    path = ROOT / file
    contents = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    return json.loads(contents)


def rows(name):
    return read(name + ".json.gz")["results"]


def later_type_names(record):
    return {entry["name"].split()[-1] for entry in record["dated_type_designations"]
            if entry["kind"] in {"Holotype", "Paratype"}}


def check():
    manifest = read("sources.json")
    for file, digest in manifest["sha256"].items():
        assert hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == digest, file
    current = read("mcz-source-facts.json")
    original = read("mcz-nine-upstream-pages.json.gz")
    for n, html in original.items():
        assert hashlib.sha256(html.encode()).hexdigest() == current[n]["sha256_html"]

    focal = rows("all-antillarum")
    assert len(focal) == read("all-antillarum.json.gz")["count"] == 76
    harvard = {r["catalogNumber"]: r for r in focal if r.get("institutionCode") == "MCZ"}
    assert len(harvard) == 24
    contrasts = {n: later_type_names(current[n]) for n in harvard if later_type_names(current[n]) - {"antillarum"}}
    assert contrasts == {"CNID-5432-c": {"barbadensis"}, "CNID-5477-f": {"barbadensis"},
                         "CNID-5477-g": {"barbadensis"}, "CNID-5477-b": {"zopyros"}, "CNID-5477-e": {"zopyros"}}
    for n in contrasts:
        assert harvard[n]["species"] == "Caryophyllia antillarum" and "antillarum" in current[n]["current"]
        assert any(next(iter(contrasts[n])) in previous for previous in current[n]["previous"])
    assert all(read(f + ".json.gz")["count"] == 0 for f in ["barbadensis", "barbadensis-key-mcz"])
    sister = {r["catalogNumber"] for r in rows("zopyros")}
    assert {"CNID-5477-c", "CNID-5477-d"} <= sister
    comparator = rows("all-berteriana") + rows("all-berteriana-offset300")
    assert len({r["key"] for r in comparator}) == 357
    control = [current[r["catalogNumber"]] for r in comparator if r.get("institutionCode") == "MCZ"]
    assert len(control) == 40 and not any(later_type_names(r) - {"berteriana"} for r in control)
    assert "berteriana" in read("worms-formosa.json")[0]["valid_name"]
    assert len(current) == 68
    print("Harvard type-to-current-name discrepancies: 5/24 (1 discovery + 4/23 held out). Comparator: 0/40.")

    event = rows("gulf-exact-2018")
    first_rock = "EX1803_20180417T193128_D2_DIVE04_SPEC01GEO_A01"
    sample = {r["catalogNumber"]: r for r in event if r.get("recordNumber") == first_rock}
    assert set(sample) == {"USNM 1507272", "USNM 1517004", "S28554"}
    assert sample["USNM 1507272"]["individualCount"] == 15 and sample["USNM 1507272"]["species"] == "Caryophyllia antillarum"
    assert sample["S28554"]["species"] == "Caryophyllia antillarum" and sample["S28554"]["depth"] == 638.65
    assert sample["S28554"]["occurrenceRemarks"] == "3 live cup corals and 12 dead cup corals"
    assert read("gulf-usnm-verbatim.json")[DWC + "recordNumber"] == first_rock
    assert read("gulf-rock-verbatim.json")[DWC + "recordNumber"] == first_rock
    assert sample["USNM 1517004"]["taxonRank"] == "GENUS"
    assert not any(r.get("species") == "Caryophyllia antillarum" for r in event if "SPEC02GEO" in r.get("recordNumber", ""))
    print("Gulf rock: one collection at 638.65 m, 15 in the species lot, 3 live and 12 dead in the field.")
    sme = [r for r in rows("sme1776") if (r.get("fieldNumber") or "").endswith("SME1776")]
    assert len(sme) == 4
    paris = read("paris-verbatim.json")
    assert paris[DWC + "scientificName"] == "Caryophyllia sp." and int(paris[DWC + "individualCount"]) == 2
    legacy = next(r for r in focal if r["key"] == 2520739319)
    assert legacy["depth"] == 1000 and abs(legacy["decimalLatitude"] + 24.9) < 0.01
    assert not rows("set25-event")
    mnrj = rows("mnrj1996") + rows("mnrj1996-offset300")
    assert len({r["key"] for r in mnrj}) == 480 and not any(r.get("eventDate") == "1996-09-12" for r in mnrj)
    # The original cruise prints identical latitude and a 0.04-minute longitude difference.
    metres = 2 * 6371008.8 * asin(cos(radians(31 + 17.45/60)) * sin(radians(0.04/60) / 2))
    assert 62 < metres < 65
    print(f"Set 25 and set 120 are {metres:.1f} m apart at 145 m. Physical accession for set 25 unresolved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify all retained evidence (default)")
    parser.parse_args()
    check()
