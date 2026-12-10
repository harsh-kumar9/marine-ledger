"""Rank persistence in resampled Levantine bivalves. Requires only Python's standard library."""
from collections import Counter, defaultdict
from itertools import pairwise, permutations, product
import json
import sys
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parent
TABLES=json.loads((ROOT/'tables.json').read_text())
FOCAL=('kelliella','cardiomya')


def position(row):
    lat,mm,lon,ss=map(int,row['dms'])
    if mm>=60 or ss>=60:
        return None
    return radians(lat+mm/60),radians(lon+ss/60)


def separation(a,b):
    left,right=position(a),position(b)
    if left is None or right is None:
        return None
    lat1,lon1=left
    lat2,lon2=right
    h=sin((lat2-lat1)/2)**2+cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2
    return 2*6371.0088*asin(sqrt(h))


def midranks(values):
    return [sum(v<a for v in values)+(sum(v==a for v in values)+1)/2 for a in values]


def score(blocks):
    n=xx=yy=cross=0
    for x,y in blocks:
        n+=len(x)
        xx+=sum(v*v for v in x)
        yy+=sum(v*v for v in y)
        cross+=sum(a*b for a,b in zip(x,y))
    return (cross/sqrt(xx*yy)) if xx and yy else None


def centered_blocks(pairs,taxon,min_n):
    blocks=defaultdict(list)
    for p in pairs:
        blocks[(p['area'],p['from'][0:2],p['to'][0:2])].append(p[taxon])
    out={}
    for k,ls in blocks.items():
        if len(ls)<min_n:continue
        x,y=map(midranks,zip(*ls))
        out[k]=([a-mean(x) for a in x],[a-mean(y) for a in y])
    return out


def estimates(pairs,taxon,permutation=False):
    blocks=centered_blocks(pairs,taxon,3 if permutation else 2)
    out=dict(retained_pairs=sum(len(x) for x,y in blocks.values()),blocks={'/'.join(k):len(x) for k,(x,y) in blocks.items()},r=score(blocks.values()))
    if permutation and out['r'] is not None:
        xs=[x for x,y in blocks.values()]
        arrangements=[list(permutations(y)) for x,y in blocks.values()]
        ge=total=0
        for new in product(*arrangements):
            total+=1
            ge+=abs(score(list(zip(xs,new))))>=abs(out['r'])-1e-12
        out['exact_arrangements']=total
        out['two_sided_p']=ge/total
    return out


def main():
    rows=TABLES['events']
    unique={r['code'] for r in rows}
    by_site=defaultdict(list)
    for e in rows:by_site[e['nominal']].append(e)
    pairs=[]
    dropped=[]
    for nominal,lst in sorted(by_site.items()):
        for a,b in pairwise(sorted(lst,key=lambda e:e['year'])):
            km=separation(a,b)
            ddepth=abs(a['depth']-b['depth'])
            if b['year']-a['year']!=1 or km is None or km>5 or ddepth>100 or '97H1' in (a['code'],b['code']):
                dropped.append(dict(a=a['code'],b=b['code'],km=km,depth_difference=ddepth))
                continue
            area='HF' if nominal.startswith('HF') else nominal[0]
            p=dict(area=area,site=nominal,km=km,depth_difference=ddepth,
                   **{'from':a['code'],'to':b['code']})
            for t in FOCAL:p[t]=[TABLES[t].get(a['code'],0),TABLES[t].get(b['code'],0)]
            pairs.append(p)
    first={}
    for p in pairs:first.setdefault(p['site'],p)
    results={}
    for taxon in FOCAL:
        vals=TABLES[taxon]
        paired=estimates(pairs,taxon)
        independent=estimates(list(first.values()),taxon,True)
        sens_areas={s:estimates([p for p in pairs if p['area']!=s],taxon)['r'] for s in {p['area'] for p in pairs}}
        years={p['from'][:2] for p in pairs}
        sens_year={s:estimates([p for p in pairs if p['from'][:2]!=s],taxon)['r'] for s in sorted(years)}
        sens_coding=estimates([p for p in pairs if not(p['area']=='A' and p['from'].startswith('95'))],taxon)['r']
        results[taxon]=dict(printed_occurrences=len(vals),line_sum=sum(vals.values()),matched_events=len(unique&set(vals)),
                            unmapped={k:vals[k] for k in sorted(set(vals)-unique)},all_pairs=paired,first_pair=independent,
                            omit_area=sens_areas,omit_year_pair_start=sens_year,omit_95_Atlit=sens_coding)
    out=dict(listed_events=len(rows),pair_count=len(pairs),total_sites_with_matched_pair=len(first),
             results=results,events=rows,pairs=pairs,dropped=dropped)
    if '--check' in sys.argv:
        if out != json.loads((ROOT / 'results.json').read_text()):
            raise SystemExit('Aegean repeat-station analysis differs from results.json')
        print('Aegean repeat-station analysis reproduced.')
        return
    (ROOT/'results.json').write_text(json.dumps(out,indent=2)+'\n')
    for k,v in results.items():print(k,json.dumps({a:v[a] for a in ('all_pairs','first_pair','omit_area','omit_year_pair_start','omit_95_Atlit')},indent=2))


if __name__=='__main__':main()
