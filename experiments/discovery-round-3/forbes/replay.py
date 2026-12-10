"""Reconcile Forbes's separately transcribed primary-source rows with HCMR v2.4."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
ARCHIVE = BASE / "sources/mollusca-forbes-v2.4.zip"


def source_rows(name):
    return [line.split("|") for line in (BASE / name).read_text().splitlines()
            if line and not line.startswith("#")]


def extension(archive, name):
    with archive.open(name) as raw, io.TextIOWrapper(raw, encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def printed_status(live):
    if live == "0?":
        return "uncertain_zero"
    return "zero_live" if live == "0" else "positive_live"


def main(check=False):
    with ZipFile(ARCHIVE) as archive:
        events = extension(archive, "event.txt")
        occurrences = extension(archive, "occurrence.txt")
        counts = extension(archive, "extendedmeasurementorfact.txt")
    assert len(events) == 17
    assert {r["measurementType"] for r in counts} == {"ObservedIndividualCount"}
    assert all("occurrenceID" not in r and "scientificName" not in r for r in counts)
    by_event = defaultdict(dict)
    for record in occurrences:
        archive_name = record["taxonRemarks"].removeprefix("Name as in original file: ")
        key = record["eventID"]
        if archive_name in by_event[key]:
            # Multiple source names in shallower events can refer to one printed spelling.
            by_event[key][archive_name] = None
        else:
            by_event[key][archive_name] = record
    samples = {}
    for station, depth, loc, date in source_rows("slips.txt"):
        endpoints = [int(n) for n in depth.split("-")]
        # Match the numerical depth interval, independently of the archive row order.
        match = [e for e in events if abs(float(e["minimumDepthInMeters"]) - endpoints[0] * 1.8288) < 0.011
                 and abs(float(e["maximumDepthInMeters"]) - endpoints[-1] * 1.8288) < 0.011]
        assert len(match) == 1, station
        if endpoints[0] >= 100:
            e = match[0]
            samples[station] = dict(fathoms=endpoints[0], date_print=date, locality_print=loc,
                                    provider_id=e["eventID"], date_provider=e["eventDate"],
                                    metres=float(e["minimumDepthInMeters"]), table=[], notes=[])
    for station, name, live, dead in source_rows("printed.txt"):
        sample = samples[station]
        lookup = name.removeprefix("? ")
        if name == "3 species of Criseis ?":
            lookup = "Criseis"
        record = by_event[sample["provider_id"]].get(lookup)
        assert record or name == "unnamed continuation of Cleodora", (station, name)
        sample["table"].append(dict(name=name, live=live, dead=dead, status=printed_status(live),
                                    provider_id=record["occurrenceID"] if record else None,
                                    provider_status=record["occurrenceStatus"] if record else None,
                                    provider_remarks=record["occurrenceRemarks"] if record else None))
    for station, name, status, quantity, match_name in source_rows("notes.txt"):
        sample = samples[station]
        match = by_event[sample["provider_id"]].get(match_name.strip())
        assert match or name == "another zoophyte"
        sample["notes"].append(dict(name=name, status=status, material_or_quantity=quantity,
                                    provider_id=match["occurrenceID"] if match else None,
                                    provider_remarks=match["occurrenceRemarks"] if match else None))
    totals = Counter()
    for station, sample in samples.items():
        event_id = sample["provider_id"]
        linked = [row for row in sample["table"] + sample["notes"] if row["provider_id"]]
        assert len(linked) == len({r["provider_id"] for r in linked}) == len(by_event[event_id])
        sample["table_counts"] = dict(Counter(r["status"] for r in sample["table"]))
        sample["provider_counts"] = dict(occurrences=len(linked), event_only_measurements=sum(
            r["id"] == event_id for r in counts))
        totals.update(sample["table_counts"])
    focal = [{k: sample[k] for k in ("fathoms", "metres", "date_print", "date_provider")} | row
             for sample in samples.values() for row in sample["table"] if row["name"] == "Ligula profundissima"]
    assert [row["live"] for row in focal] == ["2", "0", "1", "0"]
    assert len(focal) == 4 and sum(totals.values()) == 151
    synonyms = json.loads((BASE / "../../pola-audit/followup/survey/sources/worms-synonyms-141434.json").read_text())
    name = next(r for r in synonyms if r["scientificname"] == "Ligula profundissima")
    pola = json.loads((BASE / "../../pola-audit/assemblage.json").read_text())["bivalve_1893"]
    comparison = next(r for r in pola if r[0] == 197)
    assert name["valid_name"] == "Abra longicallus" and comparison[-1] is True
    packet = dict(archive_sha256=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
                  archive_counts=dict(events=len(events), occurrences=len(occurrences),
                                      event_only_measurements=len(counts)),
                  table_totals=dict(totals), focal=focal, samples=samples,
                  name_check=dict(historical=name["scientificname"], accepted=name["valid_name"],
                                  id=name["AphiaID"], accepted_id=name["valid_AphiaID"]),
                  independent_pola_station=comparison)
    result = json.dumps(packet, indent=2, ensure_ascii=False) + "\n"
    path = BASE / "results.json"
    if check:
        if result != path.read_text():
            raise SystemExit("Forbes replay differs from saved results.")
    else:
        path.write_text(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare to the saved results")
    main(parser.parse_args().check)
