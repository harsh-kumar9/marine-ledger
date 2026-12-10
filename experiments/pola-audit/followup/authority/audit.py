"""Replay the complete Adriatic name-author audit offline. Run from any directory."""
import csv
from collections import Counter
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent.parent
PAGES = {25: 32372946, 26: 32372945, 27: 32372912, 28: 32372913,
         29: 32372914, 30: 32372915, 31: 32372916, 32: 32372917}

# These decisions refer to the numbered headings, including notes carried onto the next page.
# The accepted IDs are name comparisons only. A zero means the historical usage is unresolved.
REVIEWS = {
    2: ("qualified usage unresolved", 0, "463957 is specifically sensu Monterosato. Jan's unqualified usage is printed. Two live-marked collections and shell description do not decide which modern taxon Sturany examined."),
    4: ("historical authority reconciled", 0, "Coan and Kabat p. 185 trace Philippi's authorship to a Jan and Cristofori manuscript name. Garrigues (2025) distinguishes authors' later uses from the original concept. The manuscript attribution is compatible. Application to these young shells remains unresolved."),
    10: ("historical authority reconciled", 139024, "Bayer p. 120 groups Chemnitz's usage with rugosa. The FAO Mediterranean account gives the same link. The provider's Gmelin usage 751166 also reaches Galeodea rugosa. The two specimens are explicitly dead."),
    13: ("confirmed seeded name collision", 1617535, "Sturany spells Montagu in full. Landau and Harzhauser p. 130 trace the historical combination to Murex gracilis Montagu (435844). Gabb's 1720193 leads to extinct Miraclathurella gracilis (1885841)."),
    16: ("confirmed fresh name collision", 139054, "Da Costa 473255 reaches Bittium reticulatum. Totten 473172 reaches Bittiolum alternatum (160172). Sturany calls the specimen a variety close to C. latreillii, now separately accepted (139052). GBIF agrees with the heading. OBIS follows Totten."),
    38: ("historical authority reconciled", 196378, "WoRMS describes Monterosato's 748399 as an unjustified emendation of Chenu's name. Both point to Antalis panorma (Chenu, 1843)."),
    40: ("historical authority reconciled", 141434, "WoRMS describes Philippi's 1718631 as an unjustified emendation. The accepted name is Abra longicallus (Scacchi, 1835)."),
    42: ("historical authority reconciled", 139442, "Hörnes p. 42 lists Hinds's 1843 Neaera usage and Olivi's earlier Tellina under the same species. Provider ID 751274 reaches Cuspidaria cuspidata (Olivi, 1792)."),
    44: ("qualified usage unresolved", 0, "WoRMS distinguishes Solen coarctatus Gmelin (715240) from that name sensu Brocchi (1634332). The provider chose a usage sensu Deshayes (1634406). The unqualified Gmelin attribution and account of one young animal do not decide Sturany's concept."),
    45: ("historical authority reconciled", 507830, "Source calls Tib. Tiberi in the prose. Both his unpublished Venus mediterranea (544582) and Aradas and Benoit's Cytherea mediterranea (748360) reach Pitar mediterraneus."),
    46: ("historical authority reconciled", 141909, "Turton's figured Venus fasciata entry includes Donovan's plate 170 and da Costa's Pectunculus fasciatus. WoRMS ID 151997 reaches Clausinella fasciata (da Costa, 1778)."),
    58: ("probable fresh name collision, verbatim conflicts", 140716, "Station table 271 puts Pecten inflexus Poli between Arca lactea and Pecten opercularis (p. 23), matching provider row order. Account 58 confirms one live-marked specimen at each of 243 and 271. The indexed 1640979 is a junior homonym of Poli's name and reaches extinct 1638676. Ostrea inflexa Poli (394334) reaches Pseudamussium clavatum. Verbatim field says Leda, precluding direct pairing by that field."),
}
SPELLING = {
    172: "Source hungaricus, selected ungaricus",
    173: "Verbatim croccus, source and selected croceus",
    175: "Verbatim muricalus, source and selected muricatus",
    181: "Source pes-pelecani, selected pespelecani",
    184: "Verbatim Pleurobrauehus, source Pleurobranchus",
    188: "Verbatim Naera, source Neaera",
    194: "Verbatim Cardila, source Cardita, selected Cardilia",
    216: "Verbatim Naera, source Neaera",
    224: "Verbatim Euplocammus, source and selected Euplocamus",
    240: "Verbatim millegrauus, source and selected millegranus",
    243: "Verbatim Billium, source Bittium",
    253: "Verbatim aculeat, with authority omitted. Account 50 supplies aculeata Poli.",
    265: "Verbatim Jun., source Jan.",
    266: "Verbatim rosrratus, source and selected rostratus",
    267: "Verbatim limala, source and selected limata",
    272: "Verbatim Apporhais, source Aporrhais. Source pes-pelecani, selected pespelecani",
    276: "Verbatim breui, source and selected bruei",
    288: "Verbatim Denlalium, source Dentalium",
}


def read_dwca(archive, filename):
    with archive.open(filename) as stream:
        return list(csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig"), delimiter="\t"))


def archive_rows():
    with ZipFile(BASE / "sources/pola-dwca.zip") as archive:
        events = {r["eventID"]: r for r in read_dwca(archive, "event.txt")}
        rows = read_dwca(archive, "occurrence.txt")
    assert len(rows) == 292 and len(events) == 54
    return [(r, events[r["eventID"]]) for r in rows]


def account_index(adriatic):
    by_suffix = {int(r["occurrenceID"].split("_")[-1]): r for r, _ in adriatic}
    result = {}
    for line in (HERE / "accounts.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        num, page, representatives, heading, stations = line.split("|")
        for suffix in representatives.split():
            key = by_suffix[int(suffix)]["scientificNameID"]
            assert key not in result
            result[key] = (int(num), int(page), heading, list(map(int, stations.split())))
    return result


def write_json(file, data):
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    for item in json.loads((HERE / "requests.json").read_text())["requests"]:
        assert sha256((HERE / item["file"]).read_bytes()).hexdigest() == item["sha256"], item["file"]
    all_rows = archive_rows()
    rows = [(r,e) for r,e in all_rows if e["waterBody"] == "Adriatic Sea"]
    index = account_index(rows)
    assert len(rows) == 128 and len({r["occurrenceID"] for r,_ in rows}) == 128
    assert set(index) == {r["scientificNameID"] for r,_ in rows}
    ledger = []
    for r, e in rows:
        suffix = int(r["occurrenceID"].split("_")[-1])
        aphia = int(r["scientificNameID"].split(":")[-1])
        station = int(e["locality"].removeprefix("station"))
        num, page, heading, stations = index[r["scientificNameID"]]
        state, other_id, evidence = REVIEWS.get(num, ("direct author agreement", 0, "Author or conventional abbreviation matches the species author in the archive."))
        if " " not in r["scientificName"]:
            state = "genus rank only"
            other_id = 0
            evidence = "The registry authority is for the genus. It cannot corroborate or contradict a species authority."
        if suffix == 194:
            state = "wrong genus and family"
            other_id = 582718
            evidence = "Station 251 on p. 22 and account 50 on p. 30 read Cardita aculeata Poli. Other Adriatic rows resolve that name as 245995, Carditidae. This row selects Cardilia (489096, Cardiliidae)."
        item = {
            "occurrenceID": r["occurrenceID"], "eventID": r["eventID"], "station": station,
            "date": e["eventDate"], "verbatimIdentification": r["verbatimIdentification"],
            "selectedName": r["scientificName"], "selectedAuthority": r["scientificNameAuthorship"],
            "selectedAphiaID": aphia, "selectedRank": "species" if " " in r["scientificName"] else "genus",
            "printedAccount": num, "printedPage": page, "bhlPageID": PAGES[page],
            "printedHeading": heading, "stationInAccount": station in stations,
            "disposition": state, "historicalNameAcceptedAphiaIDIfChecked": other_id or None,
            "spellingNote": SPELLING.get(suffix), "evidence": evidence,
        }
        if suffix == 236:
            item["stationNote"] = "Name agrees. Both the station table p. 23 and the account p. 27 give 279 (132 m). Archive field links 274 (191 m)."
        ledger.append(item)
    assert [r["occurrenceID"] for r in ledger if not r["stationInAccount"]] == ["Pola_Mollusca_236"]
    controls = []
    for r, event in all_rows:
        if r["occurrenceID"] in {"Pola_Mollusca_68", "Pola_Mollusca_102"}:
            assert r["scientificNameID"].endswith(":111043")
            controls.append({"occurrenceID": r["occurrenceID"], "eventID": r["eventID"], "verbatim": r["verbatimIdentification"],
                             "selected": "Defrancia Bronn, 1825 (Bryozoa), 111043",
                             "printed": "Defrancia clathrata M. de Serres, p. 10 (Gastropoda), BHL 32372961"})
    direct = next(r for r in ledger if r["occurrenceID"] == "Pola_Mollusca_175")
    assert direct["disposition"] == "direct author agreement" and len(controls) == 2
    checks = [(435844, 1617535), (1720193, 1885841), (473172, 160172), (473255, 139054)]
    for orig, valid in checks:
        record = json.loads((HERE / f"sources/id-{orig}.json").read_text())
        assert record["valid_AphiaID"] == valid and record["phylum"] == "Mollusca"
    assert all(json.loads((HERE / f"sources/id-{ident}.json").read_text())["isExtinct"] == 1 for ident in (1885841,1638676))
    assert json.loads((HERE / "sources/name-ostrea-inflexa.json").read_text())[0]["valid_AphiaID"] == 140716
    obis = json.loads((BASE.parents[1] / "data/source/obis-pola.json").read_text())["results"]
    obis_by_id = {r["occurrenceID"]: r for r in obis}
    portals = []
    for suffix in [194, 230, 236, 243, 250]:
        occ_id = f"Pola_Mollusca_{suffix}"
        search = json.loads((HERE / f"sources/gbif-provider-{suffix}.json").read_text())
        assert search["count"] == 1 and search["endOfRecords"]
        gbif = search["results"][0]
        assert gbif["occurrenceID"] == occ_id
        record = obis_by_id[occ_id]
        assert record["eventID"] == gbif["eventID"]
        portals.append({"occurrenceID": occ_id, "GBIF": gbif["scientificName"],
                        "GBIF_URL": f"https://www.gbif.org/occurrence/{gbif['key']}",
                        "OBIS": record["scientificName"], "OBIS_AphiaID": record["aphiaID"],
                        "OBIS_URL": f"https://obis.org/occurrence/{record['id']}"})
    result = {"population": "Provider archive occurrences joined to event.waterBody == Adriatic Sea",
              "denominator": len(ledger), "previously_seeded_rows": 1, "fresh_rows": len(ledger)-1,
              "represented_source_accounts": len({r["printedAccount"] for r in ledger}),
              "dispositions": dict(Counter(r["disposition"] for r in ledger)),
              "cross_phylum_controls_outside_denominator": controls,
              "abbreviation_control": direct["occurrenceID"], "voucher_accession_found": False,
              "portal_comparisons_same_provider_records": portals}
    write_json(HERE / "ledger.json", ledger)
    write_json(HERE / "results.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
