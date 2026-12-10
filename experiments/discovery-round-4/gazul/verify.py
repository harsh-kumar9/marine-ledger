"""Parse the frozen primary tables, validate source identities and bound sample overlap offline."""
from collections import Counter
import gzip
import hashlib
import html
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"


def read(name):
    return gzip.decompress((SRC / (name + ".gz")).read_bytes()).decode()


def text(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value)).split())


def table(article, number):
    section = article.split(f'id="T{number}"', 1)[1].split("</table>", 1)[0]
    rows = re.findall(r"<tr\b[^>]*>([\s\S]*?)</tr>", section)
    cell = r"<t[dh](?:\s[^>]*?)?\s*/>|<t[dh](?:\s[^>]*?)?>([\s\S]*?)</t[dh]>"
    return [[text(c) for c in re.findall(cell, r)] for r in rows]


def incidence(percent, n):
    value = float(percent or 0)
    hits = round(value * n / 100)
    assert abs(hits * 100 / n - value) <= 0.051
    return hits


def parse_coordinates(value):
    m = re.fullmatch(r"(\d+)°([\d.]+)′([NWS])", value)
    return (int(m[1]) + float(m[2])/60) * (1 if m[3] == "N" else -1)


def distance_from_point(start, end, point):
    """Metres from the reported midpoint to the straight dredge segment in a local plane."""
    lat, lon = point
    xy = lambda a, b: ((b - lon)*111195*math.cos(math.radians(lat)), (a - lat)*111195)
    x, y = xy(*start)
    x2, y2 = xy(*end)
    dx, dy = x2 - x, y2 - y
    u = min(1, max(0, -(x*dx + y*dy)/(dx**2 + dy**2)))
    return round(math.hypot(x + u*dx, y + u*dy))


def main():
    manifest = json.loads((HERE/"sources.json").read_text())
    for name, digest in manifest["snapshot_sha256"].items():
        assert hashlib.sha256((SRC/name).read_bytes()).hexdigest() == digest, name
    article = read("utrilla-2020.html")
    abundances = table(article, 2)
    assert abundances[0][6:9] == ["BC/SK (12 samples)", "DA (8 samples)", "BT (7 samples)"]
    assert abundances[2][:-1] == ["N", "%D", "%F", "Rank", "%F"]*2 + ["N", "%D"]
    anemone, = json.loads(read("ices-focus.json"))
    verbatim = {k.rsplit("/", 1)[-1]: v for k,v in json.loads(read("gbif-host-verbatim.json")).items()}
    gbif, = json.loads(read("gbif-host-search.json"))["results"]
    assert json.loads(read("gbif-snail-search.json"))["count"] == 0
    assert anemone["tblSampleID"] == int(verbatim["occurrenceID"]) == int(gbif["occurrenceID"])
    assert anemone["tblStationID"] == int(verbatim["eventID"]) == int(gbif["eventID"])
    assert anemone["aphiaID"] == 100930 and anemone["dead_Alive"] == "A"
    assert verbatim["eventDate"] == "00:00.0" and gbif.get("eventDate") is None
    assert anemone["sample"] == "DIVE02_01" and anemone["obsDate"].startswith("2016-09-23")
    records = json.loads(read("ices-gazul-2016.json"))
    assert all(r["placeName"] == "GAZUL" for r in records)
    assert sum(r["tblSampleID"] == 293516 for r in records) == 1
    midpoint = (float(anemone["middleLatitude"]), float(anemone["middleLongitude"]))
    deployments = {}
    expedition = None
    for row in table(article, 1):
        if row[0].startswith(("INDEMARES", "ATLAS")):
            expedition = row[0]
        for n, code in enumerate(row):
            if not re.fullmatch(r"DA\d+", code):
                continue
            lat, lon, d, end_lat, end_lon, end_d, site = row[n+1:n+8]
            start = [parse_coordinates(v) for v in [lat, lon]]
            end = [parse_coordinates(v) for v in [end_lat, end_lon]]
            deployments[code] = {"start": start, "end": end, "start_depth_m": int(d), "end_depth_m": int(end_d),
                                 "cruise": expedition, "area": site,
                                 "metres_from_2016_ICES_reported_midpoint_to_dredge_segment": distance_from_point(start, end, midpoint)}
    assert set(deployments) == {"DA2","DA5","DA6","DA7","DA8","DA9","DA10","DA11"}
    assert all("0610" in d["cruise"] for d in deployments.values())
    diary = json.loads((SRC/"ship-diary-transcription.json").read_text())
    assert set(diary["date_by_gear"]) == set(deployments)
    for code, date in diary["date_by_gear"].items():
        deployments[code]["cruise_diary_date"] = date
    log_tracks = diary["station_table_dms_degrees_decimal_minutes"]
    assert log_tracks["DA7"] == log_tracks["DA8"]
    assert deployments["DA7"]["start"] != deployments["DA8"]["start"]
    assert deployments["DA7"]["end"] != deployments["DA8"]["end"]
    checks = []
    for row in abundances:
        if row[0] != "Epitoniidae":
            continue
        species = " ".join(row[1].split()[:2])
        for gear, n, offset in [("grab/core",12,6),("dredge",8,11)]:
            live = incidence(row[offset+2], n)
            shells = incidence(row[offset+4], n)
            checks.append({"taxon": species, "gear": gear, "samples": n,
                           "living_individuals": int(row[offset] or 0), "live_positive": live,
                           "shell_positive": shells, "shell_without_living_record_min": max(0, shells-live),
                           "shell_without_living_record_max": min(shells,n-live)})
    def summary(rows):
        fields = ["live_positive","shell_positive","shell_without_living_record_min","shell_without_living_record_max"]
        return {field: sum(r[field] for r in rows) for field in fields}
    focal = [r for r in checks if r["taxon"] == "Opaliopsis atlantis"]
    assert len(checks)==18 and len(focal)==2
    assert sum(r["living_individuals"] for r in focal)==1
    photo = text(read("utrilla-da7-photo.html"))
    assert "0610 cruise, dredge DA7, 495 m (8.8 mm)" in photo
    assert "Utrilla, Olga" in photo and "Gofas, Serge" in photo
    out = {"dredge_candidates_for_living_snail": deployments, "field_identified_photo": {
           "station": "DA7", "date": "2010-06-24", "depth_m": [491,495], "length_mm": 8.8,
           "life_status": "unspecified in photo record", "independent_same_haul_control": "Reteporella victori holotype MNCN 25.03/3996"},
           "host_event": {k: anemone[k] for k in ["sampleKey","stationID","tblStationID","tblSampleID","obsDate","dead_Alive","startLatitude","startLongitude","endLatitude","endLongitude","depthUpper","depthLower","geometryType"]},
           "gazul_ices_2016_rows_by_dive":dict(Counter(r["stationID"] for r in records)),
           "family":summary(checks),"focal":summary(focal),"other_eight_taxa":summary([r for r in checks if r not in focal]),
           "species_by_gear":checks}
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
