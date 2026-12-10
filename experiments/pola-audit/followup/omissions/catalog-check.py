"""Replay date/box (all taxa) and name/year (worldwide) searches on the frozen API responses."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
DATES = {36:"1890-09-02", 194:"1893-07-22", 197:"1893-07-26", 210:"1893-08-01",
         213:"1893-08-12", 214:"1893-08-12", 237:"1893-08-31"}


def results(portal, suffix):
    file = f"{portal}-{suffix}.json"
    path = HERE/"sources"/file
    if not path.exists():
        path = HERE/"../../sources"/file
    j = json.loads(path.read_bytes())
    rows = j["results"]
    assert len(rows) == j["count" if portal == "gbif" else "total"], path
    return rows


def replay():
    candidates = [(r["station"],r["printed_name"],r["candidate_accepted_aphia_ids"][0], "fixed pages")
                  for r in json.loads((HERE/"results.json").read_bytes())["ledger"] if r["historical_provider_match"] is None]
    candidates += [(194,"Anomia ephippium L.",138748,"adjacent-page extension"),
                   (210,"Anomia ephippium L.",138748,"catalog positive control")]
    ledger = []
    for station, name, aphia, role in candidates:
        date = DATES[station]
        record = dict(station=station, printed=name, aphia=aphia, date=date, role=role)
        for portal in ("gbif","obis"):
            day = results(portal,date)
            year = results(portal,f"{aphia}-{date[:4]}")
            def at_station(r):
                # The full dated/bounded result sets were also reviewed for records with no Pola station identifier.
                return r.get("locality") == f"station{station}" or (r.get("eventID") or "").endswith(f"_station{station}")
            record[portal] = {
                "day_box_all_rows":len(day), "day_box_at_station_any_taxon":sum(at_station(r) for r in day),
                "world_taxon_year_all_rows":len(year),
                "world_taxon_year_at_station":[r["occurrenceID"] for r in year if at_station(r)],
                "world_taxon_year_other_providers":[[r.get("occurrenceID"),r.get("locality"),r.get("eventDate")] for r in year
                                                     if not (r.get("occurrenceID") or "").startswith("Pola_Mollusca_")],
            }
        ledger.append(record)
    return ledger


if __name__ == "__main__":
    print(json.dumps(replay(),ensure_ascii=False,indent=2))
