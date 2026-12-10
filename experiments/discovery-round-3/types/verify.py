"""Replay the Vienna audit. Use --remeasure with Pillow to recompute the saved image components."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"


def archive(name):
    return gzip.decompress((SOURCES / (name + ".gz")).read_bytes())


def plain(element):
    return " ".join("".join(element.itertext()).split())


def components(file, cutoff):
    """Find connected foreground marks in a cropped shell photograph with a dark background."""
    from PIL import Image, ImageDraw, ImageFilter
    source = Image.open(SOURCES / (file + ".png")).convert("L")
    pixels = source.filter(ImageFilter.MedianFilter(3)).point(lambda v: 255 if v >= cutoff else 0)
    bounds = []
    while (extent := pixels.getbbox()) is not None:
        y = extent[1]
        x = next(i for i in range(extent[0], extent[2]) if pixels.getpixel((i, y)))
        ImageDraw.floodfill(pixels, (x, y), 127)
        bbox = pixels.point(lambda n: 255 if n == 127 else 0).getbbox()
        bounds.append(bbox)
        pixels = pixels.point(lambda n: 0 if n == 127 else n)
    return bounds


def measure(specs, bounds):
    rows = []
    for specimen in specs:
        panel = specimen["panel"]
        bar = specimen.get("shared_bar_panel", panel)
        x, y = specimen["bar_seed_xy"]
        estimates = []
        for cutoff in (26, 38, 55):
            parts = bounds[panel][str(cutoff)]
            shell = max(parts, key=lambda b: (b[2]-b[0]) * (b[3]-b[1]))
            marks = bounds[bar][str(cutoff)]
            near_seed = [b for b in marks if b[0] <= x < b[2] and b[1] <= y < b[3]]
            scale = min(near_seed, key=lambda b: (b[2]-b[0]) * (b[3]-b[1]))
            assert min(scale[2]-scale[0], scale[3]-scale[1]) < max(scale[2]-scale[0], scale[3]-scale[1]) / 4
            axis = {"width": 0, "height": 1}[specimen["measure"]]
            shell_pixels = shell[axis+2]-shell[axis]
            bar_pixels = max(scale[2]-scale[0], scale[3]-scale[1])
            unit = specimen["bar_mm"]
            estimates.append(((shell_pixels-2)*unit/(bar_pixels+2), shell_pixels*unit/bar_pixels,
                              (shell_pixels+2)*unit/(bar_pixels-2), shell_pixels, bar_pixels))
        _, mid, _, shell_pixels, bar_pixels = estimates[1]
        rows.append({"panel": panel, "measure": specimen["measure"], "shell_pixels": shell_pixels,
                     "scale_bar_pixels": bar_pixels, "figure_mm": round(mid, 2),
                     "image_reading_envelope_mm": [round(min(v[0] for v in estimates), 2),
                                                    round(max(v[2] for v in estimates), 2)],
                     "comparison_mm": specimen.get("comparison_mm")})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remeasure", action="store_true")
    bounds = json.loads((ROOT / "bounds.json").read_text())
    if parser.parse_args().remeasure:
        for panel, levels in bounds.items():
            for threshold, expected in levels.items():
                actual = [list(b) for b in components(panel, int(threshold))]
                assert actual == expected, (panel, threshold)
    manifest = json.loads((ROOT / "sources.json").read_text())
    for name, expected in manifest["snapshot_sha256"].items():
        assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == expected, name
    for source in manifest["sources"]:
        hashes = dict(source.get("file_sha256", {}))
        if "file" in source:
            hashes[source["file"]] = source["sha256"]
        for name, expected in hashes.items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    audit = json.loads((ROOT / "audit.json").read_text())
    doc = ElementTree.fromstring(archive("vienna-pola-types.xml"))
    figs = {int(fig.attrib["id"][1:]): plain(fig.find("caption")) for fig in doc.iter("fig")}
    assert set(figs) - {1} == set(range(2, 16))
    assert {r["figure"] for r in audit["reviews"]} == set(figs) - {1}
    paragraphs = [plain(p) for p in doc.iter("p")]
    for r in audit["reviews"]:
        assert r["caption_check"] in figs[r["figure"]], r
        assert any(r["account_check"] in p for p in paragraphs), r
    tbl = next(t for t in doc.iter("table-wrap") if t.attrib["id"] == "T2")
    row = next([plain(td) for td in tr] for tr in tbl.iter("tr") if plain(tr[0]) == "199")
    assert "Südöstlich" in row[1] and "southwest" in row[1] and row[2] == "36°9'N, 23°50'E"
    assert "southwest of Kythira" in figs[14]
    assert any(p.startswith("Original localities. Station 199, southwest") for p in paragraphs)
    assert any("NHMW 13014: 1 syntype, station 1; NHMW 13015: 9 syntypes, station 213" in p for p in paragraphs)
    assert "syntype NHMW 13014a, Station 213" in figs[8]
    getty = archive("ml-type-getty.html").decode()
    for expected in ("36.2514", "23.0181", "Cerigo"):
        assert expected in getty
    island_lat, island_lon = 36.2514, 23.0181
    station_lat, station_lon = 36 + 9/60, 23 + 50/60
    assert station_lat < island_lat and station_lon > island_lon
    ph1, ph2 = map(math.radians, (island_lat, station_lat))
    dlon = math.radians(station_lon-island_lon)
    half = math.sin((ph2-ph1)/2)**2 + math.cos(ph1)*math.cos(ph2)*math.sin(dlon/2)**2
    distance = 2*6371.009*math.asin(math.sqrt(half))
    bearing = math.degrees(math.atan2(math.sin(dlon)*math.cos(ph2),
                            math.cos(ph1)*math.sin(ph2)-math.sin(ph1)*math.cos(ph2)*math.cos(dlon))) % 360
    for term in ("13014", "13015", "pseudacanthodes", "Lyonsia"):
        assert b"No results were found" in archive("ml-type-div-" + term + ".html")
    assert b"NHMW-ZOO-MO-0081100-ETH-043" in archive("ml-type-div-Helix.html")
    print(json.dumps({"figure_population": len(figs)-1, "figure_treatment_reviews": len(audit["reviews"]),
                      "reference_point_to_station_km": round(distance, 1),
                      "bearing_degrees_true": round(bearing, 1),
                      "measurements": measure(audit["image_measurements"], bounds)}, indent=2))


if __name__ == "__main__":
    main()
