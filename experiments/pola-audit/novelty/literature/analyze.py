"""Compare the ten Pola mollusc lists with Gofas et al.'s published independent haul."""
import csv
import gzip
import hashlib
import json
import statistics
import zipfile
from collections import Counter
from html.parser import HTMLParser
from io import TextIOWrapper
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
POLA = HERE.parents[1]
WEST_AUTHOR_MATCH = {"Eulima bilineata":139800,"Chrysallida fenestrata":140911,
                     "Nucula tumidula":140593,"Poromya granulata":140843,"Cuspidaria rostrata":139453}


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
            self.tables.append(self.table)
        if tag == "tr":
            self.row = []
        if tag in ("td", "th"):
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td","th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row is not None and self.table is not None:
            self.table.append(self.row)
            self.row = None


def read_json(path):
    return json.loads(path.read_bytes())


def western():
    parser = Tables()
    parser.feed(gzip.decompress((SOURCES / "gofas.html.gz").read_bytes()).decode())
    t1, = [t for t in parser.tables if t and t[0] == ["","Weight","N"]]
    t2, = [t for t in parser.tables if t and t[0][:4] == ["Species","Authority","live","sh."]]
    coarse = {row[0].split(" (")[0]:row[1:] for row in t1[1:]}
    assert coarse["Leptometra phalangium"] == ["815","815"] and coarse["Abra longicallus"] == ["2","3"]
    queries = read_json(HERE / "registry-queries.json")
    registry = {}
    for item in queries:
        if item["file"].startswith("western"):
            registry.update(zip(item["names"],read_json(SOURCES/item["file"]),strict=True))
    table = []
    for name,author,live,shell,*_ in t2[1:]:
        if name.isupper():
            continue
        name = name.replace("†","")
        records = registry[name]
        if name in WEST_AUTHOR_MATCH:
            records = [r for r in records if r["AphiaID"] == WEST_AUTHOR_MATCH[name]]
        ids = {r["valid_AphiaID"] for r in records if r["rank"] == "Species"}
        matched = ids.pop() if len(ids)==1 else None
        table.append(dict(name=name,authority=author,live=int(live or 0),shell=shell,aphia=matched))
    assert sum(r["live"] for r in table) == 1772 and sum(r["live"]>0 for r in table) == 83
    assert next((r["live"],r["shell"]) for r in table if r["name"]=="Abra longicallus") == (9,"17")
    return table


def compare(rows, western_by_id, group, *, omit213=False, unique=False, subset=None, unknown=None):
    sets = []
    for r in rows:
        if r["listed_star"] != group or (omit213 and r["station"] == 213):
            continue
        eligible = [m for m in r["matches"] if subset is None or m["east_mark"] == subset]
        if unique:
            eligible = list({m["aphia"] or m["label"]:m for m in eligible}.values())
        if unknown is None:
            eligible = [m for m in eligible if m["aphia"]]
        if not eligible:
            continue
        totals = Counter()
        for m in eligible:
            ref = western_by_id.get(m["aphia"])
            if ref is not None:
                totals["any"] += 1
                totals["live" if ref["live"] else "shell_only"] += 1
            elif unknown is True and m["aphia"] is None:
                totals["live"] += 1
                totals["any"] += 1
        sets.append((len(eligible),totals))
    return {k:statistics.mean(c[k]/n for n,c in sets) if sets else None for k in ("live","shell_only","any")} | {
        "stations":len(sets), "positions":sum(n for n,_ in sets),
        "live_positions":sum(c["live"] for _,c in sets),"shell_only_positions":sum(c["shell_only"] for _,c in sets)}


def go():
    for item in read_json(HERE / "source-manifest.json") + read_json(HERE / "registry-queries.json"):
        assert hashlib.sha256((SOURCES/item["file"]).read_bytes()).hexdigest() == item["sha256"], item["file"]
    west = western()
    wm = {r["aphia"]:r for r in west if r["aphia"]}
    assert len(wm) == sum(bool(r["aphia"]) for r in west)
    frozen = {r["card"]:r for r in read_json(POLA/"followup/marking/frozen.json")["cards"]}
    labels = read_json(HERE/"cards.json")
    names = {r["normalized_printed_name"]:r for r in csv.DictReader((HERE/"pola-names.tsv").open(),delimiter="\t")}
    rows = []
    for r in read_json(POLA/"followup/marking/results.json")["stations"]:
        code = r["card"]; entries = []
        for label, printed in zip(labels[code],frozen[code]["entries"],strict=True):
            aphia = int(names[label]["accepted_aphia"]) if names[label]["accepted_aphia"] else None
            entries.append(dict(label=label,printed=printed,east_mark=printed.startswith("*"),
                                aphia=aphia,west=wm.get(aphia)))
        rows.append(dict(station=r["station"],depth=r["depth_m"],listed_star=r["feather_star_listed"],matches=entries))
    summaries = {}
    for variant,opts in (("primary",{}),("without_213",dict(omit213=True)),("deduplicate",dict(unique=True)),
                         ("only_marked_east",dict(subset=True)),("only_unmarked_east",dict(subset=False)),
                         ("unresolved_all_absent",dict(unknown=False)),("unresolved_all_live",dict(unknown=True))):
        a,b = (compare(rows,wm,g,**opts) for g in (True,False))
        summaries[variant] = dict(listed=a,unlisted=b,mean_live_difference=a["live"]-b["live"])
    with zipfile.ZipFile(SOURCES/"macrosoft.zip") as archive:
        events = {r["eventID"]:r for r in csv.DictReader(TextIOWrapper(archive.open("event.txt"),"utf-8"),delimiter="\t")}
        observations = list(csv.DictReader(TextIOWrapper(archive.open("occurrence.txt"),"utf-8"),delimiter="\t"))
    focal = [r for r in observations if r["scientificNameID"].endswith(":141434")]
    assert len(focal) == 1
    row = focal[0]
    parent = events[events[row["eventID"]]["parentEventID"]]
    macrosoft = dict(replicates=len({r["eventID"] for r in observations}),occurrences=len(observations),
                     crinoid_occurrences=sum(r["class"]=="Crinoidea" for r in observations),
                     bivalve_replicates=len({r["eventID"] for r in observations if r["class"]=="Bivalvia"}),
                     echinoderm_replicates=len({r["eventID"] for r in observations if r["phylum"]=="Echinodermata"}),
                     focal_occurrence=row["occurrenceID"],focal_replicate=row["eventID"],
                     focal_individuals=int(row["individualCount"]),depth=int(parent["minimumDepthInMeters"]),
                     date=parent["eventDate"],habitat=parent["habitat"])
    portals = [json.loads(gzip.decompress((SOURCES/(n+".json.gz")).read_bytes())) for n in ("gbif-ab-all","gbif-star-all")]
    assert all(r["count"]==len(r["results"]) and r["endOfRecords"] for r in portals)
    shared = set.intersection(*({r["datasetKey"] for r in j["results"]} for j in portals))
    return {"heraklion":macrosoft,"gbif_bounding_box":{"counts":[j["count"] for j in portals],
            "common_datasets":sorted(shared)}, "western_table_rows":len(west),"western_unresolved":[r for r in west if not r["aphia"]],
            "western_live_names":sum(r["live"]>0 for r in west),"eastern_rows":rows,"contrasts":summaries}


if __name__ == "__main__":
    print(json.dumps(go(),indent=2,ensure_ascii=False))
