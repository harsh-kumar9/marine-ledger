"""Replay counts and station matches using the locally archived source packet."""
from __future__ import annotations

import gzip
import hashlib
import json
import math
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads((ROOT / path).read_text())


def geodesic_km(first, second):
    def position(values):
        lat_deg, lat_min, west_deg, west_min = values
        return math.radians(lat_deg + lat_min / 60), -math.radians(west_deg + west_min / 60)

    lat1, lon1 = position(first)
    lat2, lon2 = position(second)
    a = math.sin((lat2 - lat1) / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2)**2
    return 2 * 6371.0088 * math.asin(math.sqrt(a))


class Article(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)


def main():
    manifest = read_json("source-manifest.json")
    for source in manifest:
        path = ROOT / source["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source["sha256"], path.name

    evidence = read_json("evidence.json")
    pola = evidence["pola"]
    rosters = [set(pola["echinoderm_rosters"][str(s)]) for s in pola["eastern_oyster_stations_pooled"]]
    assert set.intersection(*rosters) == {"Dorocidaris papillata"}
    for synonym, accepted in {"anomia-squamula": "Heteranomia squamula", "nassa-limata": "Tritia lima",
                              "dorocidaris-papillata": "Cidaris cidaris", "cidaris-affinis": "Stylocidaris affinis"}.items():
        assert read_json(f"sources/worms-{synonym}.json")[0]["valid_name"] == accepted

    ingolf = evidence["ingolf"]
    sites = [s["station"] for s in ingolf["jensen_spine_stations"]]
    matchup = {site: [name for name, inventory in ingolf["mortensen_stations_reported_for_cidarids"].items()
                      if site in inventory] for site in sites}
    assert matchup == {1: ["Dorocidaris papillata"], 16: ["Stereocidaris ingolfiana"],
                       55: [], 89: ["Stereocidaris ingolfiana"]}

    parent = read_json("sources/gbif-parent-370.json")
    for station, child in [(16, "372"), (89, "373")]:
        assert f"ECH-{child} (st. {station})" in parent["occurrenceRemarks"]
    dated = read_json("sources/gbif-ingolfiana-1895-96.json")
    assert dated["endOfRecords"] and dated["count"] == len(dated["results"]) == 11
    lots = {r["otherCatalogNumbers"]: r for r in dated["results"] if r.get("institutionCode") == "NHMD"}
    positions = list(evidence["station_16"]["positions_degrees_minutes_north_west"].values())
    lot = lots["ECH-000372"]
    assert lot["catalogNumber"] == "NHMD000089942" and lot["eventDate"] == "1895-06-05"
    assert abs(lot["decimalLatitude"] - (65 + 43/60)) < 1e-6
    assert abs(lot["decimalLongitude"] + (26 + 58/60)) < 1e-6
    assert lots["ECH-000373"]["catalogNumber"] == "NHMD000089943"
    distances = [round(geodesic_km(positions[0], x), 1) for x in positions[1:]]
    assert distances == [28.3, 51.1]
    indexed = read_json("sources/globi-hs.json")
    assert len(indexed["data"]) == 6
    assert all(r[indexed["columns"].index("target_taxon_name")] not in {
        "Tritia lima", "Stereocidaris ingolfiana", "Cidaris cidaris"} for r in indexed["data"])
    article = Article()
    with gzip.open(ROOT / "../../pola-audit/novelty/literature/sources/gofas.html.gz", "rt") as f:
        article.feed(f.read())
    words = " ".join(" ".join(article.text).split())
    assert "Cibicidoides sp. attached" in words and "MNCN 15.05/60140P" in words
    assert "1 live-taken specimen and 6 shells" in words
    assert "Parastichopus regalis (Cuvier, 1817) 265 2" in words
    print(f"Validated {len(manifest)} source files. Shared Pola taxon: {set.intersection(*rosters).pop()}.")
    print(f"Ingolf candidate matches: {matchup}. Station 16 offsets (km): {distances}.")


if __name__ == "__main__":
    main()
