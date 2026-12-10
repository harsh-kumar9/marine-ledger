"""Reconcile all printed historical entries to the original publisher Darwin Core Archive."""
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
POLA = HERE.parent.parent
BIVALVES = set("""Anomia Arca Astarte Axinus Cardita Cardium Chama Circe Corbula Cytherea
Dacrydium Isocardia Isorropodon Kelliella Leda Lima Lucina Lyonsia Modiola Myrina Neaera
Nucula Pecchiolia Pecten Solecurtus Spondylus Syndosmya Venus Xylophaga""".split())
SCAPHOPODS = {"Cadulus", "Dentalium", "Siphonodentalium"}
# All discrepant verbatim historical binomials were compared to the source.
SPELLING = {
    "Siphonodentalium.quinquagulare":"Siphonodentalium.quinquangulare",
    "Marginella.oculta":"Marginella.occulta", "Defrancia.implicisulpta":"Defrancia.implicisculpta",
    "Leda.lennis":"Leda.tenuis", "Arca.pectunuculoides":"Arca.pectunculoides",
    "Scissurella.costala":"Scissurella.costata", "Detalium.agile":"Dentalium.agile",
    "Pecten.leslae":"Pecten.testae", "Euplocamus.croccus":"Euplocamus.croceus",
    "Trophon.muricalus":"Trophon.muricatus", "Pleurobrauehus.plumula":"Pleurobranchus.plumula",
    "Naera.cuspidata":"Neaera.cuspidata", "Cardila.aculeata":"Cardita.aculeata",
    "Euplocammus.croceus":"Euplocamus.croceus", "Trochus.millegrauus":"Trochus.millegranus",
    "Cardita.aculeat":"Cardita.aculeata", "Fusus.rosrratus":"Fusus.rostratus",
    "Nassa.limala":"Nassa.limata", "Apporhais.pes-pelecani":"Aporrhais.pes-pelecani",
    "Pecten.breui":"Pecten.bruei", "Denlalium.agile":"Dentalium.agile",
}


def source_ledger():
    source = HERE/"printed.txt"
    freeze = json.loads((HERE/"freeze.json").read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == freeze["sha256"]
    rows = {}
    positions = Counter()
    for line in source.read_text().splitlines():
        if line.startswith("#"):
            continue
        page, station, *names = line.split()
        station = int(station)
        for token in names:
            name = token.lstrip("*")
            genus = name.split(".")[0]
            group = "Bivalvia" if genus in BIVALVES else "Scaphopoda" if genus in SCAPHOPODS else "Gastropoda"
            positions[station] += 1
            assert (station,name) not in rows
            rows[station,name] = dict(station=station,page=int(page),position=positions[station],name=name,
                                      group=group,live_mark=token.startswith("*"),status="missing")
    return rows


def attach_archive(ledger):
    with ZipFile(POLA/"sources/pola-dwca.zip") as archive:
        occ = list(csv.DictReader(io.StringIO(archive.read("occurrence.txt").decode()),delimiter="\t"))
        events = list(csv.DictReader(io.StringIO(archive.read("event.txt").decode()),delimiter="\t"))
    assert (len(occ),len(events)) == (292,54)
    present = {int(e["locality"].removeprefix("station")) for e in events}
    for r in occ:
        archive_station = int(r["eventID"].rsplit("station",1)[1])
        joined_station = archive_station
        words = re.sub(r"\([^)]*\)", " ", r["verbatimIdentification"]).split()
        name = ".".join(w.rstrip(".") for w in words[:2]).lower().capitalize()
        name = SPELLING.get(name,name)
        if r["occurrenceID"] == "Pola_Mollusca_230":
            # Ambiguous verbatim 'Leda'. Normalized binomial and order both match the missing source position.
            assert (name,r["scientificName"]) == ("Leda","Pecten inflexus")
            name = "Pecten.inflexus"
        if r["occurrenceID"] == "Pola_Mollusca_236":
            assert archive_station == 274 and name == "Pleurotoma.emendatum"
            joined_station = 279
        src = ledger[joined_station,name]
        assert src["status"] == "missing"
        src.update(status="retained" if archive_station == joined_station else "misplaced",
                   provider_id=r["occurrenceID"],provider_station=archive_station,
                   provider_verbatim=r["verbatimIdentification"],provider_name=r["scientificName"])
    return present


def by_category(rows, key):
    groups = defaultdict(Counter)
    for r in rows:
        groups[str(r[key])][r["status"]] += 1
    return {str(k):dict(v) for k,v in groups.items()}


def conditional(rows, target):
    """Distribution if each haul independently lost uniformly chosen entries at its observed loss count.

    Call with bivalve/gastropod rows only for the class contrast, or with all rows for the mark contrast.
    Equal-weighted haul sign comparison and Mantel–Haenszel risk ratio accompany the exact distribution.
    """
    hauls = defaultdict(list)
    for r in rows:
        hauls[r["station"]].append(r)
    distribution = {0:Fraction(1)}
    observed = 0
    numerator = denominator = Fraction()
    sign = Counter()
    for group in hauls.values():
        n = len(group)
        a = sum(target(r) for r in group)
        b = n-a
        lost = sum(r["status"] != "retained" for r in group)
        lost_a = sum(target(r) and r["status"] != "retained" for r in group)
        observed += lost_a
        if a and b:
            delta = lost_a*b - (lost-lost_a)*a
            sign["more" if delta>0 else "less" if delta<0 else "equal"] += 1
            numerator += Fraction(lost_a*b,n)
            denominator += Fraction((lost-lost_a)*a,n)
        probabilities = {k:Fraction(comb(a,k)*comb(b,lost-k),comb(n,lost))
                         for k in range(max(0,lost-b),min(a,lost)+1)}
        next_distribution = defaultdict(Fraction)
        for x,p in distribution.items():
            for k,q in probabilities.items():
                next_distribution[x+k] += p*q
        distribution = next_distribution
    assert sum(distribution.values()) == 1
    return dict(observed=observed,expectation=float(sum(x*p for x,p in distribution.items())),
                right_tail=float(sum(p for x,p in distribution.items() if x>=observed)),
                haul_adjusted_risk_ratio=float(numerator/denominator) if denominator else None,
                sign=dict(sign))


def replay():
    for source in json.loads((HERE/"sources.json").read_bytes())["inputs"]:
        assert hashlib.sha256((HERE/source["file"]).read_bytes()).hexdigest() == source["sha256"], source["file"]
    by_pair = source_ledger()
    present = attach_archive(by_pair)
    rows = list(by_pair.values())
    stations = sorted({r["station"] for r in rows})
    assert set(stations)-present == {214}
    stations_both = {s for s in stations if {"Bivalvia","Gastropoda"} <= {r["group"] for r in rows if r["station"]==s}}
    cuts = {36,194,213,243,260}
    checked = lambda selected: [r for r in selected if r["group"] in ("Bivalvia","Gastropoda")]
    views = {}
    for label, subset in [("all",rows),("source_has_both_groups",[r for r in rows if r["station"] in stations_both]),
                          ("publisher_stations_only",[r for r in rows if r["station"] in present]),
                          ("eastern",[r for r in rows if r["station"]<238]),("adriatic",[r for r in rows if r["station"]>=238]),
                          ("without_five_long_lists",[r for r in rows if r["station"] not in cuts])]:
        views[label] = dict(stations=len({r["station"] for r in subset}),entries=len(subset),
                            by_class=by_category(subset,"group"),by_mark=by_category(subset,"live_mark"),
                            conditional_class=conditional(checked(subset),lambda r:r["group"]=="Bivalvia"),
                            conditional_mark=conditional(subset,lambda r:r["live_mark"]))
    all_g_before_b = [s for s in stations_both if max(r["position"] for r in rows if r["station"]==s and r["group"]=="Gastropoda") < min(r["position"] for r in rows if r["station"]==s and r["group"]=="Bivalvia")]
    deficits = {}
    for station in stations:
        part = [r for r in rows if r["station"]==station]
        omitted = [r["position"] for r in part if r["status"]!="retained"]
        if omitted:
            deficits[station] = dict(printed=len(part),unrepresented_positions=omitted,
                                     unrepresented=[r["name"] for r in part if r["status"]!="retained"],
                                     marked_unrepresented=[r["name"] for r in part if r["status"]!="retained" and r["live_mark"]])
    all_names = {r["name"] for r in rows}
    indexed_anywhere = {r["name"] for r in rows if r["status"]!="missing"}
    marked_sub = [r for r in rows if r["live_mark"]]
    live_names = {r["name"] for r in marked_sub}
    live_represented = {r["name"] for r in marked_sub if r["status"]=="retained"}
    day_counts = {}
    for key,path in [("GBIF",HERE/"sources/gbif-1894-06-10.json"),("OBIS",HERE/"obis-1894-06-10.json")]:
        d=json.loads(path.read_bytes())
        assert d.get("count",d.get("total"))==len(d["results"])==13
        day_counts[key]=dict(Counter(r["locality"] for r in d["results"]))
    return dict(day_area_stations=day_counts,mixed_hauls_with_all_gastropods_first=sorted(all_g_before_b),station_classes={g:{"source_positive":len({r["station"] for r in rows if r["group"]==g}),
                    "source_positive_without_correct_row":sorted({r["station"] for r in rows if r["group"]==g}-
                    {r["station"] for r in rows if r["group"]==g and r["status"]=="retained"})}
                    for g in ["Gastropoda","Bivalvia","Scaphopoda"]},
                unique_historical_names=len(all_names), names_entirely_lost=sorted(all_names-indexed_anywhere),
                marked_names=len(live_names),names_losing_all_marked_events=sorted(live_names-live_represented),
                views=views,stations_with_loss=deficits,ledger=rows)


if __name__=="__main__":
    print(json.dumps(replay(),indent=2,ensure_ascii=False))
