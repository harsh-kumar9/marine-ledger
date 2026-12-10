"""Replay the station 243 comparison from local scans, human readings and the full archive."""
import csv
import hashlib
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
POLA = BASE.parent.parent
ARCHIVE = POLA / "sources/pola-dwca.zip"
OBIS = POLA.parents[1] / "data/source/obis-pola.json"


def read_ledger(filename):
    with (BASE / filename).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def dwca_table(archive, filename):
    with archive.open(filename) as member:
        return list(csv.DictReader(io.TextIOWrapper(member, encoding="utf-8-sig"), delimiter="\t"))


def main():
    for source in json.loads((BASE / "source-manifest.json").read_text())["inputs"]:
        assert hashlib.sha256((BASE / source["file"]).read_bytes()).hexdigest() == source["sha256"], source

    with zipfile.ZipFile(ARCHIVE) as archive:
        events = dwca_table(archive, "event.txt")
        occurrences = dwca_table(archive, "occurrence.txt")
    indexed = json.loads(OBIS.read_text())
    assert len(events) == 54 and len(occurrences) == len(indexed["results"]) == indexed["total"] == 292
    by_id = {r["occurrenceID"]: r for r in occurrences}
    by_portal_id = {r["occurrenceID"]: r for r in indexed["results"]}
    assert len(by_id) == 292 and by_id.keys() == by_portal_id.keys()

    tables = read_ledger("station-243.tsv")
    accounts = read_ledger("live-accounts.tsv")
    event, = [r for r in events if r["locality"] == "station243"]
    rows = [r for r in occurrences if r["eventID"] == event["eventID"]]
    assert [r["occurrenceID"] for r in rows] == [t["archive_id"] for t in tables if t["archive_id"]]
    assert [int(t["position"]) for t in tables] == list(range(1, 23))
    assert Counter(t["page"] for t in tables) == {"21": 8, "22": 14}
    assert [a["position"] for a in accounts] == [
        t["position"] for t in tables if t["page"] == "22" and t["live_mark"] == "1"
    ]
    assert all("*243" in a["account_station_tokens"].split() for a in accounts)
    assert sum(bool(a["station_243_number"]) for a in accounts) == 4
    assert all(not a["station_243_number"] or a["station_243_number"] == "1" for a in accounts)

    checked = []
    for t in tables[:8]:
        row = by_id[t["archive_id"]]
        portal = by_portal_id[t["archive_id"]]
        assert portal["eventID"] == row["eventID"]
        checked.append({
            "position": int(t["position"]), "tableName": t["table_name"], "occurrenceID": row["occurrenceID"],
            "verbatimIdentification": row["verbatimIdentification"], "indexedProviderName": row["scientificName"],
            "providerAphiaID": int(row["scientificNameID"].rsplit(":", 1)[1]),
            "obisAcceptedName": portal["scientificName"], "obisAphiaID": portal["aphiaID"],
            "portal": "https://obis.org/occurrence/" + portal["id"],
        })
    # The two Berthella alternatives and genus-only positive control are possible search keys.
    # Keep the extinct homonym separate from Poli's name and check for either representation.
    lookup_ids = {140812, 1446148, 138364, 1640979, 1638676, 394334, 246021, 466744, 527201, 139410, 152002}
    lookup_ids.update(int(a["modern_aphia"]) for a in accounts if a["modern_aphia"])
    assert not lookup_ids.intersection({r["providerAphiaID"] for r in checked} | {r["obisAphiaID"] for r in checked})
    controls = []
    for a in accounts:
        if not a["other_station_control"]:
            continue
        row = by_id[a["other_station_control"]]
        portal = by_portal_id[row["occurrenceID"]]
        assert row["eventID"] != event["eventID"]
        controls.append({
            "station243Position": int(a["position"]), "occurrenceID": row["occurrenceID"], "eventID": row["eventID"],
            "verbatimIdentification": row["verbatimIdentification"], "indexedProviderName": row["scientificName"],
            "obisAcceptedName": portal["scientificName"], "portal": "https://obis.org/occurrence/" + portal["id"],
        })

    boundaries = []
    for page, station, next_station, count in [(22, 267, 271, 11), (23, 298, 301, 8)]:
        edge = [r for r in occurrences if r["eventID"].endswith(f"_station{station}")]
        assert len(edge) == count
        boundaries.append({
            "pageEnding": page, "lastStation": station, "followingPageStartsAt": next_station, "listContinues": False,
            "printedCount": count, "archivedRows": [r["occurrenceID"] for r in edge],
            "lastArchivedIdentification": edge[-1]["verbatimIdentification"],
        })

    print(json.dumps({
        "events": len(events), "occurrences": len(occurrences), "station243Event": event,
        "tableCount": len(tables), "archiveCount": len(rows), "omitted": len(tables) - len(rows),
        "liveMarkedOmitted": len(accounts), "station243AllArchiveRows": checked, "otherStations": controls,
        "additionalPageBoundaries": boundaries,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
