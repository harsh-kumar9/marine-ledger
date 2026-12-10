"""Reconcile the five held-out pages with the station lists and the complete publisher archive."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parents[1]
sys.path.insert(0, str(AUDIT))
import audit

# Three provider species fields preserve only the genus. Each link required reading the other
# field and comparing all names in the station table with all names in that provider event.
REVIEWED = {
    (53, 82): (84, "Verbatim field includes (n.g) perplexum, indexed only to genus."),
    (61, 82): (85, "Leda (Portlandia) lennis Phil. in verbatim field, genus-only index. Same subgenus, authority, station, and position between Isorropodon and Myrina. The printed station table reads tenuis."),
    (71, 227): (161, "Pecten leslae Biv. in verbatim field, genus-only index. Last Pecten in both lists, matching authority, after P. opercularis. Printed station table reads testae."),
}
LIMITATIONS = {
    50: "Species and haul agree. The provider drops the printed variety striatus.",
    57: "Account reads Born. The station table and provider give Bronn.",
}
EXTERNAL_NAMES = {65: "modiola-phaseolina", 67: "dacrydium-vitreum", 68: "pecten-abyssorum"}
AUTHORITY_NOTE = {
    67: "Printed Holböll. The present registry attributes the name to Møller. Candidate accepted concept.",
    68: "Printed Lovén. The present registry attributes the name to G. O. Sars. Candidate accepted concept.",
}


def load(path):
    return json.loads(path.read_text())


def lines(name):
    return [line.split("|") for line in (HERE / name).read_text().splitlines()
            if line.strip() and not line.startswith("#")]


def station_token(token):
    return int(token.strip("*?")), token.startswith("*")


def binomial(name):
    return " ".join(re.sub(r"\([^)]*\)", "", name).split()[:2])


def replay():
    freeze = load(HERE / "freeze.json")
    audit.check_files(HERE, [freeze] + freeze["source_files"])
    audit.check_files(HERE, load(HERE / "sources.json")["inputs"])
    pub_events, pub_rows = audit.publisher_data()
    original = audit.indexed(audit.pilot.complete_rows(load(audit.ROOT / "data/source/obis-pola.json")), "occurrenceID")
    if set(original) != set(pub_rows):
        raise ValueError("The archived OBIS and publisher occurrence identifiers differ")
    by_event = defaultdict(list)
    events = {int(r["locality"].removeprefix("station")): r for r in pub_events.values()}
    for occurrence in pub_rows.values():
        by_event[occurrence["eventID"]].append(occurrence)
        cached = original[occurrence["occurrenceID"]]
        if cached["eventID"] != occurrence["eventID"] or cached["verbatimIdentification"].strip() != occurrence["verbatimIdentification"].strip():
            raise ValueError(f"Provider crosswalk mismatch for {occurrence['occurrenceID']}")
    table = {}
    station_rows = {}
    for page, station, labels in lines("station-readings.txt"):
        station = int(station)
        station_rows[station] = [station_token(label)[0] for label in labels.split()]
        for label in labels.split():
            account, marked = station_token(label)
            if (account, station) in table:
                raise ValueError("Duplicate table reading")
            table[account, station] = int(page), marked
    records = []
    for page, account_text, printed, tokens in lines("accounts.txt"):
        account = int(account_text)
        name = binomial(printed)
        name_ids = sorted({int(cached["aphiaID"]) for key, cached in original.items()
                           if pub_rows[key]["scientificName"] == name and cached.get("aphiaID")})
        if account in EXTERNAL_NAMES:
            key = EXTERNAL_NAMES[account]
            names = load(HERE / f"sources/worms-{key}.json")
            name_ids = sorted({int(r["valid_AphiaID"]) for r in names if r["scientificname"] == name})
            if len(name_ids) != 1:
                raise ValueError(f"Inconsistent WoRMS lookup for {name}")
        for token in tokens.split():
            station, marked = station_token(token)
            table_page, table_live = table.pop((account, station))
            if marked != table_live:
                raise ValueError(f"Cross-section mark disagreement at {account}, {station}")
            event = events.get(station)
            available = by_event[event["eventID"]] if event else []
            candidates = [r for r in available if r["scientificName"] == name or
                          binomial(r["verbatimIdentification"]) == name]
            note = LIMITATIONS.get(account)
            if (account, station) in REVIEWED:
                identifier, note = REVIEWED[account, station]
                candidates = [r for r in available if r["occurrenceID"] == f"Pola_Mollusca_{identifier}"]
                if not candidates:
                    raise ValueError("Missing manually verified provider record")
            if len(candidates) > 1:
                raise ValueError(f"Ambiguous provider match at {account}, {station}")
            equivalent = [r["occurrenceID"] for r in available if int(original[r["occurrenceID"]]["aphiaID"]) in name_ids]
            record = {
                "account_page": int(page), "account_number": account, "printed_name": printed,
                "token": token, "station": station, "account_mark": marked, "table_page": table_page,
                "table_mark": table_live, "station_event": event["eventID"] if event else None,
                "publisher_event_row_count": len(available), "historical_provider_match": None,
            }
            if candidates:
                r = candidates[0]
                cached = original[r["occurrenceID"]]
                record["historical_provider_match"] = {key: r[key] for key in
                    ("occurrenceID", "scientificName", "verbatimIdentification")}
                record["historical_provider_match"].update(indexed_name=cached["scientificName"],
                                                          indexed_aphia_id=cached["aphiaID"])
            else:
                record.update(candidate_accepted_aphia_ids=name_ids, same_concept_provider_ids=equivalent)
                if account in AUTHORITY_NOTE:
                    record["concept_note"] = AUTHORITY_NOTE[account]
            if note:
                record["link_note"] = note
            if token.endswith("?"):
                record["reading_note"] = "The station table confirms the damaged account digit as 36."
            records.append(record)
    if table or len(records) != freeze["pairs"] or len({r["account_number"] for r in records}) != freeze["accounts"]:
        raise ValueError("Census incomplete")
    if sum(r["account_mark"] for r in records) != freeze["live_marks"]:
        raise ValueError("Frozen mark count changed")
    per_page = {}
    for p in sorted({r["account_page"] for r in records}):
        page = [r for r in records if r["account_page"] == p]
        per_page[p] = {"accounts": len({r["account_number"] for r in page}), "pairs": len(page),
                       "historical_name_matches": sum(bool(r["historical_provider_match"]) for r in page),
                       "unmatched_unmarked": sum(not r["historical_provider_match"] and not r["account_mark"] for r in page),
                       "marked": sum(r["account_mark"] for r in page),
                       "unmatched_marked": sum(not r["historical_provider_match"] and r["account_mark"] for r in page)}
    coverage = {}
    for station in station_rows:
        event = events.get(station)
        full = by_event[event["eventID"]] if event else []
        coverage[station] = [{"occurrenceID": r["occurrenceID"], "verbatimIdentification": r["verbatimIdentification"],
                              "scientificName": r["scientificName"], "indexed_name": original[r["occurrenceID"]]["scientificName"],
                              "indexed_aphia_id": original[r["occurrenceID"]]["aphiaID"]} for r in full]
    # The exploratory adjacent-page check is kept outside the prespecified denominators.
    extension = load(HERE / "extension.json")
    for station_list in extension["station_list_tails"]:
        station = station_list["station"]
        published = by_event[events[station]["eventID"]]
        if len(published) != station_list["provider_count"] or len(published) + len(station_list["after_19"]) != station_list["printed_count"]:
            raise ValueError(f"Tail count mismatch at {station}")
        if station != 1 and published[-1]["scientificName"] != "Arca koreni":
            raise ValueError(f"Different last published name at {station}")
    largest = sorted(len(rows) for rows in by_event.values())[-5:]
    if largest != [11, 19, 19, 19, 19]:
        raise ValueError("Archive maximum has changed")
    anomia = [row for row in original.values() if row["aphiaID"] == extension["aphia_id"] or
              "anomia" in row["verbatimIdentification"].lower() or "squamula" in row["verbatimIdentification"].lower()]
    taxon_stations = sorted(int(row["locality"].removeprefix("station")) for row in anomia)
    if taxon_stations != extension["provider_species_stations"] or not any(
            row["occurrenceID"] == extension["retained_species_control_occurrence_id"] and row["locality"] == "station210"
            for row in anomia):
        raise ValueError("Changed Anomia station set or positive control")
    if extension["account_station_tokens"] != extension["station_table_tokens"]:
        raise ValueError("Adjacent-page account contradicts station marks")
    # A positive synonym control from the original study and a subfossil control outside this batch.
    pos = original["Pola_Mollusca_147"]
    if pos["locality"] != "station213" or pos["scientificName"] != "Abra longicallus" or "Syndosmya longicallis" not in pos["verbatimIdentification"]:
        raise ValueError("Station-213 positive control failed")
    if not any("bengasiensis" in r["verbatimIdentification"] for r in by_event[events[36]["eventID"]]):
        raise ValueError("Subfossil control record missing from station 36")
    return {"exploratory_extension": extension, "provider_events": len(pub_events), "provider_occurrences": len(pub_rows), "per_page": per_page,
            "ledger": records, "every_publisher_row_at_reviewed_stations": coverage}


if __name__ == "__main__":
    print(json.dumps(replay(), ensure_ascii=False, indent=2))
