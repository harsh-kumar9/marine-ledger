"""Inspect broad date searches and global species/year searches for the station 243 extension."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def replay():
    rows = {}
    for path in sorted((HERE/"sources").glob("*-1894*.json")):
        if not path.name.startswith(("obis-","gbif-")):
            continue
        j = json.loads(path.read_bytes())
        records = j["results"]
        assert len(records) == j.get("total",j.get("count"))
        rows[path.stem] = {
            "total":len(records),
            "station_243":[r["occurrenceID"] for r in records if r.get("locality") == "station243"
                           or (r.get("eventID") or "").endswith("_station243")],
            "other_providers":[[r.get(k) for k in ("occurrenceID","eventDate","locality","country")]
                               for r in records if not (r.get("occurrenceID") or "").startswith("Pola_Mollusca_")]
        }
    assert len(rows) == 20
    return rows


if __name__ == "__main__":
    print(json.dumps(replay(),ensure_ascii=False,indent=2))
