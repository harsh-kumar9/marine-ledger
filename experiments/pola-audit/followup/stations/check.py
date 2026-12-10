"""Compare visually transcribed positions to the unmodified provider event table."""
import csv
import io
import json
import math
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def degrees(s):
    return sum(int(v) / 60**i for i, v in enumerate(s.split(":")))


def distance(lon, lat, other_lon, other_lat):
    a, b, c, d = map(math.radians, (lon, lat, other_lon, other_lat))
    h = math.sin((b-d)/2)**2 + math.cos(b)*math.cos(d)*math.sin((a-c)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(h))


def replay():
    with zipfile.ZipFile(HERE / "../../sources/pola-dwca.zip") as archive:
        def table(name):
            return csv.DictReader(io.StringIO(archive.read(name+".txt").decode()), delimiter="\t", quoting=csv.QUOTE_NONE)
        events = {r["locality"]: r for r in table("event")}
        occurrences = defaultdict(list)
        for r in table("occurrence"):
            occurrences[r["eventID"]].append(r["occurrenceID"])
    out = []
    for line in (HERE/"printed.txt").read_text().splitlines():
        if line.startswith("#"):
            continue
        page, station, east, north = line.split()
        row = events.pop("station"+station, None)
        result = dict(page=int(page), station=int(station), printed_E=east, printed_N=north)
        out.append(result)
        if row is None:
            result["status"] = "no provider event"
            continue
        result.update(event=row["eventID"], verbatim=row["verbatimCoordinates"],
                      provider_E=float(row["decimalLongitude"]), provider_N=float(row["decimalLatitude"]),
                      occurrence_ids=occurrences[row["eventID"]])
        if east == "Ebenda" or ".." in east:
            result["status"] = "locality reference" if east == "Ebenda" else "track endpoints"
            continue
        km = distance(degrees(east), degrees(north), result["provider_E"], result["provider_N"])
        result.update(km=round(km,4), status="over one nautical mile" if km > 1.852 else "within one nautical mile")
    if events:
        raise ValueError("Unreviewed provider events: "+str(events.keys()))
    return out


if __name__ == "__main__":
    print(json.dumps(replay(), ensure_ascii=False, indent=2))
