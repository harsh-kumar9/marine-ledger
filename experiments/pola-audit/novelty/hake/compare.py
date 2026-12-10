"""Match trawl catches without opening their hake outcomes in the matching function."""
import csv
from collections import defaultdict
from datetime import date
from io import TextIOWrapper
import json
import math
from pathlib import Path
import statistics
from zipfile import ZipFile
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent


def icatmar():
    with ZipFile(HERE/'sources/icatmar-2.1.zip') as z:
        def table(name):
            return list(csv.DictReader(TextIOWrapper(z.open(name+'.txt'),encoding='utf-8-sig'),delimiter='\t'))
        events,occ,measures=table('event'),table('occurrence'),table('extendedmeasurementorfact')
    abundance={r['occurrenceID']:float(r['measurementValue']) for r in measures
               if r['measurementType']=='Abundance (individuals per km2)'}
    hits=defaultdict(list)
    for r in occ:
        if r['occurrenceStatus']=='present':
            hits[r['eventID']].append(r)
    rows=[]
    for r in events:
        group=hits[r['eventID']]
        hake=[a for a in group if a['scientificName']=='Merluccius merluccius']
        seen=any(a['scientificName']=='Leptometra phalangium' for a in group)
        abund=[abundance.get(a['occurrenceID']) for a in hake]
        dt=date.fromisoformat(r['eventDate'])
        rows.append(dict(key=r['eventID'],port=r['locality'],stratum=r['eventRemarks'],season=(dt.month-1)//3,
            year=dt.year,date=dt.toordinal(),depth_m=float(r['minimumDepthInMeters']),star=seen,
            all_hake=sum(abund) if group and None not in abund else None, hake_covered=bool(hake),
            frac=[a['occurrenceRemarks'] for a in hake]))
    return rows


def km(a,b):
    lat1,lat2=map(math.radians,(a['lat'],b['lat']))
    dx=math.radians(b['lon']-a['lon'])
    h=math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dx/2)**2
    return 12742*math.asin(math.sqrt(h))


def pairs(rows,group_by,cost):
    groups=defaultdict(list)
    for r in rows:
        groups[group_by(r)].append(r)
    ans=[]
    for group in groups.values():
        yes=sorted((r for r in group if r['star']),key=lambda r:r['key'])
        no=sorted((r for r in group if not r['star']),key=lambda r:r['key'])
        if not yes or not no:continue
        # Every positive can be left unmatched. One fewer match costs more than any
        # possible improvement in the sum of all real distances in the stratum.
        grid=np.full((len(yes),len(no)+len(yes)),1e13)
        grid[:,len(no):]=1e10
        for i,a in enumerate(yes):
            for j,b in enumerate(no):
                v=cost(a,b)
                if v is not None:grid[i,j]=v
        left,right=linear_sum_assignment(grid)
        ans.extend((yes[i],no[j]) for i,j in zip(left,right) if j<len(no))
    return ans


def summarize(matched,val):
    data=[(a,b,val(a),val(b)) for a,b in matched]
    if not data:return dict(pairs=0)
    dif=[x-y for a,b,x,y in data]
    by_year=defaultdict(list)
    for (a,b,_,_),effect in zip(data,dif):
        by_year[a['year']].append(effect)
    block_medians=[statistics.median(v) for v in by_year.values()]
    return dict(pairs=len(data),higher=sum(d>0 for d in dif),lower=sum(d<0 for d in dif),
        ties=sum(d==0 for d in dif),median_paired_difference=statistics.median(dif),
        median_star_present=statistics.median(x for a,b,x,y in data),median_star_unlisted=statistics.median(y for a,b,x,y in data),
        years=len(by_year),positive_year_medians=sum(x>0 for x in block_medians),
        median_year_median=statistics.median(block_medians),
        year_pairs={str(y):[len(v),statistics.median(v)] for y,v in sorted(by_year.items())})


def clustered_interval(matched, val, cluster):
    groups=defaultdict(list)
    for a,b in matched:
        groups[cluster(a)].append(val(a)-val(b))
    groups=list(groups.values())
    rng=np.random.default_rng(31072)
    medians=[np.median([difference for i in sampled for difference in groups[i]])
             for sampled in rng.integers(len(groups),size=(5000,len(groups)))]
    return dict(blocks=len(groups),percentile_95_interval=np.quantile(medians,[0.025,0.975]).tolist())


def run():
    cat=icatmar()
    # Complete observed abundance of both fractions whenever hake is caught.
    valid=[r for r in cat if r['all_hake'] is not None]
    result={'icatmar':{'published_hauls':len(cat),'star_hauls':sum(r['star'] for r in cat),
                        'complete_hauls':len(valid),'hake_hauls':sum(r['hake_covered'] for r in cat)}}
    pair_records=[]
    for label,tol,years in [('primary',50,None),('25m',25,None),('within_one_year',50,1),('same_year',50,0)]:
        def cost(a,b):
            depth=abs(a['depth_m']-b['depth_m'])
            if depth>tol or (years is not None and abs(a['year']-b['year'])>years):return None
            return depth*10000+abs(a['date']-b['date'])
        ps=pairs(valid,lambda r:(r['port'],r['stratum'],r['season']),cost)
        result['icatmar'][label]=summarize(ps,lambda r:r['all_hake'])
        if label=='primary':
            result['icatmar'][label]['by_port_interval']=clustered_interval(ps,lambda r:r['all_hake'],lambda r:r['port'])
            for a,b in ps: pair_records.append(dict(survey='ICATMAR',star=a,comparison=b))
    med=json.loads((HERE/'sources/gsa6-hauls.json').read_bytes())
    valid=[r for r in med['events'] if r['tb'] and r['area_km2'] and not r.get('bad_length')
           and (not r['hake_record'] or r['length_rows'])]
    result['medits']={'coverage':med['coverage'],'eligible':len(valid),'star_hauls':sum(r['star'] for r in valid)}
    for lab,dist,vessel in [('primary',50,False),('within_25km',25,False),('same_vessel',50,True)]:
        def cost(a,b):
            dd=abs(a['depth_m']-b['depth_m'])
            if dd>25 or (vessel and a['vessel']!=b['vessel']):return None
            d=km(a,b)
            if d>dist:return None
            return round(d,5)*1000+dd*.000001
        ps=pairs(valid,lambda r:r['year'],cost)
        summ={}
        for k,i in [('under_10cm',0),('under_15cm',1),('all_lengths',2)]:
            summ[k]=summarize(ps,lambda r:r['raised'][i]/r['area_km2'])
        summ['unraised_under_15cm']=summarize(ps,lambda r:r['measured'][1]/r['area_km2'])
        if ps:
            summ['median_pair_distance_km']=statistics.median(km(a,b) for a,b in ps)
            summ['median_pair_depth_difference_m']=statistics.median(abs(a['depth_m']-b['depth_m']) for a,b in ps)
        result['medits'][lab]=summ
        if lab=='primary':
            rate=lambda r:r['raised'][1]/r['area_km2']
            summ['under_15cm']['by_year_interval']=clustered_interval(ps,rate,lambda r:r['year'])
            summ['under_15cm']['by_spatial_interval']=clustered_interval(ps,rate,lambda r:(int(math.floor(r['lon']*4)),int(math.floor(r['lat']*4))))
            for a,b in ps:pair_records.append(dict(survey='MEDITS',star=a,comparison=b))
    return result,pair_records


if __name__=='__main__':
    summary,matched=run()
    for name,data in [('results',summary),('pairs',matched)]:
        (HERE/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
