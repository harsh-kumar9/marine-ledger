"""Join the masked transcription to the original 1893 station lists."""
import hashlib
import json
import statistics
from pathlib import Path
from packet import key

HERE = Path(__file__).resolve().parent
FROZEN = '46de5526232c880523386c5aef00a4a2bd45c2d0ba8df1443b75f4cb354782b8'
BOTTOM = {197:"yellow mud, some coarse sand",199:"mud and shell fragments, many pteropods",
          204:"yellow mud and clay, crust stones",208:"yellow mud with fine sand",
          209:"yellow mud with fine sand (ditto)",210:"light yellow mud with fine sand and some clay",
          213:"fine sand and mud",214:"yellow-grey mud",229:"yellow-grey mud, grey clay",
          237:"yellow-grey mud, grey clay and some sand"}


def replay():
    frozen = (HERE/'frozen.json').read_bytes()
    assert hashlib.sha256(frozen).hexdigest() == FROZEN
    cards = {c['card']:c for c in json.loads(frozen)['cards']}
    src = json.loads((HERE/'../../assemblage.json').read_bytes())
    bivalve = {r[0]:r for r in src['bivalve_1893']}
    feather = {int(s):present for table in src['numbered_echinoderm_inventory'].values() for s,present in table.items()}
    rows = []
    for code,station,*_ in key:
        card = cards[code]
        total = len(card['entries'])
        marked = sum(e.startswith('*') for e in card['entries'])
        assert (marked,total) == (card['marked'],card['total'])
        rows.append(dict(card=code,station=station,depth_m=bivalve[station][4],bottom=BOTTOM[station],
                         focal_bivalve_live=bivalve[station][5],feather_star_listed=feather[station],
                         other_species=total,other_marked=marked))
    groups = {}
    for label,val in [('listed',True),('unlisted',False)]:
        group = [r for r in rows if r['feather_star_listed']==val]
        defined = [r for r in group if r['other_species']]
        groups[label] = dict(hauls=len(group),defined_fractions=len(defined),
            other_taxa_total=sum(r['other_species'] for r in group),marked=sum(r['other_marked'] for r in group),
            mean_haul_fraction=statistics.mean(r['other_marked']/r['other_species'] for r in defined),
            median_other_species=statistics.median(r['other_species'] for r in group),
            any_other_marks=sum(bool(r['other_marked']) for r in group),depth_range_m=[min(r['depth_m'] for r in group),max(r['depth_m'] for r in group)])
    return dict(frozen_sha256=FROZEN,stations=rows,by_feather_star_report=groups)


if __name__ == "__main__":
    print(json.dumps(replay(),indent=2,ensure_ascii=False))
