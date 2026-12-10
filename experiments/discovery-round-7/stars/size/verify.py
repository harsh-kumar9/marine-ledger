"""Check the sample links and recalculate photo widths from manual landmarks."""
import argparse
import csv
import hashlib
import io
import json
from math import dist
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
HOSTS = HERE.parent / "hosts"
MANIFEST = json.loads((HOSTS / "sources.json").read_text())


def source(name):
    path = HOSTS / "sources" / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == MANIFEST[name]["sha256"], name
    return path


def report():
    with zipfile.ZipFile(source("pc22full")) as z:
        with z.open("Samples_output.csv") as table:
            samples = {r["materialSampleID"]: r for r in csv.DictReader(io.TextIOWrapper(table))}
        with z.open("sample_photos_output.csv") as table:
            photos = {r["img1024"]: r["materialSampleID"] for r in csv.DictReader(io.TextIOWrapper(table))}
    marks = json.loads((HERE / "landmarks.json").read_text())["records"]
    assert set(marks) == {k for k, r in samples.items() if r["scientificName"] == "Astrocyclus caecilia"}
    measurements, large, others = {}, [], []
    # Smithsonian photos carry these tags. The second views in GEOME use photo IDs.
    tagged = {"img130.jpg": "PC22_0130", "img353.jpg": "PC22_0353"}
    for tag, item in marks.items():
        file = item["image"]
        source(file)
        assert tagged.get(file, photos.get(MANIFEST[file]["url"])) == tag
        star = samples[tag]
        host_id = star["associatedTaxa"].removeprefix("host: ")
        host = samples[host_id]
        assert star["eventID"] == host["eventID"]
        assert tag in host["associatedTaxa"].removeprefix("assoc: ").split("|")
        row = measurements[tag] = dict(event=star["eventID"], host_id=host_id,
                                       host=host["scientificName"], width_mm=None)
        if item["disc"] is None:
            continue
        ppm = dist(*item["ruler"]) / item["mm"]
        width = dist(*item["disc"]) / ppm
        row.update(px_per_mm=round(ppm, 3), width_mm=round(width, 2))
        (large if host["genus"] == "Muricea" else others).append((width, tag))
    assert len(large) == 2 and len(others) == 3
    small_m, big_o = min(large)[0], max(others)[0]
    assert max(w for w, tag in others if tag not in {"PC22_0305", "PC22_0309"}) == big_o
    # Worst opposing errors in projected chord and ruler length, varied separately.
    return dict(measurements=measurements,
                min_Muricea_over_max_other=round(small_m / big_o, 3),
                lower_Muricea_mm_at_minus25pct_span_plus5pct_scale=round(small_m*.75/1.05, 2),
                upper_other_mm_at_plus25pct_span_minus5pct_scale=round(big_o*1.25/.95, 2),
                symmetric_proportional_width_error_to_tie=round((small_m-big_o)/(small_m+big_o), 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    result = json.dumps(report(), indent=2, ensure_ascii=False) + "\n"
    if parser.parse_args().check:
        assert (HERE / "results.json").read_text() == result
        print("Verified five projected widths and one unresolved disc across six paired samples.")
    else:
        print(result, end="")
