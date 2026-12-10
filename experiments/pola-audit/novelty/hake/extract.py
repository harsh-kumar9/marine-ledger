"""Build a haul-level hake length-frequency extract from the JRC MEDITS release."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DIGEST = '8321af36e0c06a7bd9cea86e17609e0cb8b61091def74434089925423fda2a3f'


def key(r):
    return '|'.join(r[k] for k in ('year','month','day','vessel','haul_number'))


def position(value):
    d,m=divmod(float(value),100)
    assert 0 <= m < 60
    return d+m/60


def selected(z, table):
    with z.open('Demersal/'+table+'.csv') as stream:
        for r in csv.DictReader(io.TextIOWrapper(stream,encoding='utf-8-sig')):
            if r['country']=='ESP' and r['area']=='6' and r['name_of_survey']=='MEDITS' and int(r['year'])>=2008:
                yield r


def extract(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==DIGEST
    events={}
    quality=Counter()
    with ZipFile(path) as z:
        for r in selected(z,'TA'):
            depth=(float(r['shooting_depth'])+float(r['hauling_depth']))/2
            if r['validity']!='V' or not 80<=depth<=250 or float(r['hauling_duration'])<=0:
                continue
            quad=r['shooting_quadrant']
            assert quad in ('1','7'),quad
            area=float(r['distance'])*float(r['wing_opening'])/10/1e6
            ident=key(r)
            assert ident not in events
            events[ident]=dict(key=ident, year=int(r['year']),vessel=r['vessel'],depth_m=depth,
                lat=position(r['shooting_latitude']),lon=position(r['shooting_longitude'])*(1 if quad=='1' else -1),
                area_km2=area if float(r['distance'])>0 and float(r['wing_opening'])>0 else None,
                duration_min=float(r['hauling_duration']),tb=0,hake_n=0,hake_record=False,star=False,
                length_rows=0,measured=[0,0,0],raised=[0,0,0])
        for r in selected(z,'TB'):
            event=events.get(key(r))
            if event is None:continue
            event['tb']+=1
            code=r['genus']+r['species']
            if code not in ('LEPRPHA','MERLMER'):continue
            assert r['partit'].strip()=='S'
            if code=='LEPRPHA':
                event['star'] |= max(float(r['nbtot']),float(r['ptot']))>0
            else:
                assert not event['hake_record']
                event['hake_record']=True
                event['hake_n']=float(r['nbtot'])
        for r in selected(z,'TC'):
            event=events.get(key(r))
            if event is None or (r['genus']+r['species'])!='MERLMER':continue
            assert r['partit'].strip()=='S'
            event['length_rows']+=1
            mm=float(r['length_class'])
            n=float(r['nblon'])
            wt,sample=float(r['pfrac']),float(r['pechan'])
            if min(mm,n,wt,sample)<=0:
                event['bad_length']=True
                continue
            for i,keep in enumerate((mm<100,mm<150,True)):
                if keep:
                    event['measured'][i]+=n
                    event['raised'][i]+=n*wt/sample
    for event in events.values():
        quality['events']+=1
        if not event['tb']:quality['no_catch_rows']+=1
        if event['area_km2'] is None:quality['missing_area']+=1
        if event['hake_record'] and not event['length_rows']:quality['hake_without_lengths']+=1
        if event.get('bad_length'):quality['bad_length_fields']+=1
        if event['length_rows'] and not event['hake_record']:quality['lengths_without_hake_tb']+=1
    return dict(source='JRC 2025 MEDBSsurvey, Spain GSA 6, MEDITS',sha256=DIGEST,
                columns_by_length=['below_100mm','below_150mm','all_measured_sizes'],coverage=quality,events=list(events.values()))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    args=p.parse_args()
    print(json.dumps(extract(args.archive),indent=2))
