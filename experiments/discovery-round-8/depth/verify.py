"""Offline checks on the outlying basket-star stations. Python 3.10+ standard library."""
import argparse
from collections import Counter
from datetime import date
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'sources'


def load():
    d = {}
    for key, item in json.loads((SRC / 'manifest.json').read_text())['sources'].items():
        data = (SRC / item['file']).read_bytes()
        assert sha256(data).hexdigest() == item['sha256'], key
        if item['file'].endswith('.pdf'):
            continue
        if item['file'].endswith('.gz'):
            data = gzip.decompress(data)
            assert sha256(data).hexdigest() == item['download_sha256']
        d[key] = json.loads(data) if '.json' in item['file'] else data.decode()
    return d


DATA = load()
STA = DATA['stations']


def gb(name):
    obj = DATA[name]
    assert obj['endOfRecords'] and obj['offset'] == 0 and obj['count'] == len(obj['results'])
    assert len({r['key'] for r in obj['results']}) == obj['count']
    return obj['results']


def museum(*pages):
    rows = []
    for page in pages:
        obj = DATA[page]
        assert obj['recordStart'] == len(rows) and obj['recordCount'] == len(obj['records'])
        assert obj['totalRecords'] == DATA[pages[0]]['totalRecords']
        rows.extend(obj['records'])
    assert len(rows) == len({r['_id'] for r in rows}) == obj['totalRecords']
    return rows


def day(row):
    return row.get('coldv', {}).get('coled')


def point(s):
    return (s['north'][0] + s['north'][1]/60, -s['west'][0] - s['west'][1]/60)


def km(a, b):
    x, y, u, v = map(math.radians, [*a, *b])
    h = math.sin((x-u)/2)**2 + math.cos(x)*math.cos(u)*math.sin((y-v)/2)**2
    return 12742 * math.asin(math.sqrt(h))


def position(row):
    return row['decimalLatitude'], row['decimalLongitude']


def station(row):
    return re.sub('[^A-Z0-9]', '', str(row.get('fieldNumber') or row.get('locationID') or '').upper())


def grid(name, index, length, pos):
    cells = DATA[name]['results'][index*length:(index+1)*length]
    assert len(cells) == length and all(c['dataset'] == 'gebco2020' for c in cells)
    for i, c in enumerate(cells):
        d = km(pos, (c['location']['lat'], c['location']['lng']))
        target = 0 if not i else (1 if i <= length//2 else 5)
        assert abs(d-target) < 0.01
    depths = [-c['elevation'] for c in cells]
    out = {'center': depths[0]}
    if length > 1:
        for ring, group in [(1, depths[1:1+length//2]), (5, depths[1+length//2:])]:
            out[f'{ring}km_min_max'] = [min(group), max(group)]
    return out


def initial():
    result = {}
    for i, (key, cat, station_names) in enumerate([
            ('a', 'USNM 1233479', ['1671']), ('p', 'USNM 1226457', ['1249']),
            ('m', '41.803', ['P211', 'PILLSBURRY211', 'PILLSBURY211'])]):
        original = {k.split('/')[-1]: v for k,v in DATA[key+'v'].items()}
        assert original['catalogNumber'] == cat
        box = gb(key+'0')
        focal, = [r for r in box if r['key'] == original['key']]
        assert focal['species'] == original['scientificName']
        assert all(r['eventDate'] == focal['eventDate'] for r in box)
        linked = [r for r in box if station(r) in station_names]
        assert all(km(position(r), position(focal)) < 0.01 for r in linked)
        result[cat] = {'species': focal['species'], 'day': focal['eventDate'],
                       'original_metres': [float(original[k]) for k in ('minimumDepthInMeters','maximumDepthInMeters') if k in original],
                       'nearby': len(box), 'station_including_target': len(linked),
                       'GBIF_keys': sorted(r['key'] for r in linked),
                       'other_keys': sorted(r['key'] for r in box if r not in linked),
                       'bathymetry_m': grid('grid', i, 17, position(focal))}
    return result


def oregon():
    targets = {}
    for name, number, box in [('anmnh', '1671', 'a0'), ('pnmnh', '1249', 'p0')]:
        r, = museum(name)
        station_data = STA['Oregon' + number]
        assert r['biosn'] == number
        row, = [s for s in gb(box) if s['catalogNumber'] == r['darcx']]
        assert row['occurrenceID'].split('/')[-1][1:].replace('-', '') == r['admuu']
        assert row['eventDate'] == day(r)
        assert position(row) == (r['darlt'], r['darln'])
        logged = point(station_data)
        assert tuple(round(x,2) for x in logged) == position(row)
        metres = station_data['fathoms'][0] * 1.8288
        assert round(metres) == row['depth'] == r['dardp']['dard1']
        targets[number] = {'lot': r['darcx'], 'event': r['cevid'], 'vessel': r.get('biovn'),
                           'logged_day': station_data['day'], 'database_day': day(r),
                           'days_later_in_catalogue': (date.fromisoformat(day(r))-date.fromisoformat(station_data['day'])).days,
                           'converted_depth_m': round(metres, 4),
                           'grid_at_log_m': grid('gbgrid', 2 if number=='1671' else 3, 1, logged)['center']}
    a, = museum('anmnh')
    p, = museum('pnmnh')
    assert p['biovn'] == 'Oregon R/V' and p['biocn'] == '29' and p['biocm'] == 'Trawl - Shrimp, 100 ft'
    fish = museum('fish1249')
    assert all((r['biovn'],r['biocn'],r['biosn'],day(r),r['darlt'],r['darln'],r['dardp']['dard1']) ==
               ('Oregon','29','1249',day(p),29.18,-88.05,375) for r in fish)
    assert {r['darcx'] for r in fish} | {p['darcx']} == {r['catalogNumber'] for r in gb('p0') if station(r)=='1249'}
    targets['1249'].update(fish_lots=sorted(r['darcx'] for r in fish),
                           bottom_C=round((STA['Oregon1249']['bottom_F']-32)*5/9, 1),
                           station_number_all_IZ_vessels=Counter(r.get('biovn','missing') for r in museum('psc')))
    all_a = museum('snmnh')
    companions = [r for r in all_a if r.get('biovn') == 'Oregon R/V']
    assert {r['darcx'] for r in companions} | {a['darcx']} == {r['catalogNumber'] for r in gb('a0')}
    assert all(r['cevid'] != a['cevid'] and r['biocn']=='43' and day(r)==day(a) for r in companions)
    targets['1671'].update(other_IZ_events=Counter(r['cevid'] for r in companions),
                           all_IZ_hits=len(all_a), adjacent_controls={})
    for site, key in [('1670','gulf08'),('1672','agulf')]:
        ref = STA['Oregon'+site]
        at_station = [r for r in gb(key) if station(r)=='OREGON'+site]
        assert at_station and all(r['eventDate'] == ref['day'] for r in at_station)
        targets['1671']['adjacent_controls'][site] = [r['key'] for r in at_station]
    return targets


def pillsbury():
    rows = [r for r in museum('pills','pills1','pills2') if r.get('biovn') == 'Pillsbury R/V']
    assert all((r['cevid'],r['biocn'],r['biosn'],day(r),r['dardp']['dard1'],r['dardp']['dard2']) ==
               (502960,'6406','211','1964-08-12',384,403) for r in rows)
    assert {r['darcx'] for r in rows} == {r['catalogNumber'] for r in gb('m0') if station(r)=='P211'}
    miami = [r for r in gb('m0') if station(r) in ['PILLSBURRY211','PILLSBURY211']]
    assert '393-394 meters' in DATA['starfish'] and 'Astrophyton muricatum' in DATA['starfish']
    assert '18 m' in DATA['delta'] and 'Deltocyathus pourtalesi' in DATA['delta']
    return {'USNM_lots': len(rows), 'USNM_event': rows[0]['cevid'], 'USNM_range_m': [384,403],
            'Miami_original_depths': {r['catalogNumber']:r['verbatimDepth'] for r in miami},
            'Miami_box_dredge': [r['catalogNumber'] for r in miami if r.get('samplingProtocol')=='1.2 box dredge']}


def overlap():
    a = museum('as1') + museum('as2')
    p = museum('ps1','ps11','ps12')
    assert len({r['admuu'] for r in a+p}) == len(a+p)
    duplicates = sorted(cat for cat,n in Counter(r['darcx'] for r in a+p).items() if n>1)
    for cat in duplicates:
        assert len({(r['cevid'],r['darsn']) for r in a+p if r['darcx']==cat})==1
    assert DATA['synt'][0]['valid_name'] == 'Astracme mucronata'
    assert {r['darsn'] for r in a} == {'Astracme mucronata','Astrospartus mucronatus'}
    assert {r['darsn'] for r in p} == {'Astrophyton muricatum'}
    shared = {r['cevid'] for r in a} & {r['cevid'] for r in p}
    event, = shared
    both = [r for r in a+p if r['cevid']==event]
    assert {r['darcx'] for r in both} == {'USNM E35104','USNM E50108','USNM E50109'}
    hits = museum('east')
    exact = [r for r in hits if r['cevid']==event]
    assert all((r['biovn'],r['biocn'],r['biosn'],day(r),r['darlt'],r['darln'],r['dardp']['dard1']) ==
               ('Eastward R/V','1B-77','31281','1977-03',26.8983,-79.1217,320) for r in exact)
    assert {r['darcx'] for r in exact} <= {r.get('catalogNumber') for r in gb('eastday')}
    assert all(r['biopr']==['Lang, J.'] and r['acqln']=='324599' for r in both)
    split = {r['darcx']:r for r in exact}
    assert split['USNM E50109']['caton'][0]['catnv']=='1201884'
    assert split['USNM 1201884']['caton'][0]['catnv']=='E50109'
    assert 'Asteroschema oligactes' in split['USNM E50109']['darnt']
    assert split['USNM 1201884']['darsn']=='Asteroschema oligactes'
    rival = [r for r in a if r.get('biosn')=='1671']
    other = [r for r in rival if r.get('biovn')=='Silver Bay R/V']
    assert {r['darcx'] for r in other} == {'USNM 1234707','USNM 1234712'}
    assert all(day(r)==STA['SilverBay1671']['day'] and r['dardp']['dard1']==274 and r['cevid']==329979 for r in other)
    assert all(r['species']=='Astracme mucronata' for r in gb('silver') if r.get('catalogNumber') in {s['darcx'] for s in other})
    def summary(rows):
        return {'records':len(rows), 'catalogue_numbers':len({r['darcx'] for r in rows}), 'unique_event_ids':len({r['cevid'] for r in rows}),
                'with_depth':sum('dardp' in r for r in rows)}
    return {'Astracme_including_synonym':summary(a),'Astrophyton':summary(p),
            'duplicate_catalogue_numbers':duplicates,
            'Astracme_shallower_than_100m':[r['darcx'] for r in a if 'dardp' in r and max(r['dardp'].get(k,0) for k in ('dard1','dard2'))<100],
            'Astrophyton_at_least_300m':[r['darcx'] for r in p if r.get('dardp',{}).get('dard1',0)>=300],
            'same_number_different_vessel':{r['darcx']: [r.get('biovn'),r['cevid'],day(r),r['dardp']['dard1']] for r in rival},
            'other_1671_fathoms_to_m':round(STA['SilverBay1671']['fathoms'][0]*1.8288,2),
            'full_day_shared': [r['darcx'] for r in both if day(r) and len(day(r))==10],
            'only_shared_event':event,'lots':{r['darcx']:[r['darsn'],r['idefa']['idedi']] for r in both},
            'exact_event_lots':len(exact),'other_31281_lots':len(hits)-len(exact),
            'grid_at_event_m':grid('gbgrid',0,1,(26.8983,-79.1217))['center']}


def silver_bay():
    rows = gb('region')
    hits = [r for r in rows if station(r) in ('1670','SB1670','SILVERBAY1670')]
    assert all(r['eventDate']=='1960-02-27' for r in hits)
    fish = [r for r in museum('fish1670') if r.get('biovn')=='Silver Bay']
    assert all(r['dcvlt']=='3411 N' and r['dcvln']=='07718 W' and r['biocn']=='22' for r in fish)
    conus, = [r for r in museum('sb1670') if r.get('biovn')=='Silver Bay R/V']
    assert conus['darcx']=='USNM 765578' and "33 11' 79 18'" in conus['darnt']
    assert {r['darcx'] for r in fish+[conus]} == {r['catalogNumber'] for r in hits if r.get('institutionCode')=='USNM'}
    primary = [r for r in hits if r['decimalLatitude']>34]
    mcz = [r for r in hits if r.get('institutionCode')=='MCZ']
    assert all(r['coordinateUncertaintyInMeters']==115000 for r in mcz)
    assert len(hits)==len(primary)+len(mcz)+1
    one, two, three, four = [STA['SilverBay'+str(n)] for n in range(1669,1673)]
    a,b,c,d = map(point,[one,two,three,four])
    def minute(t):
        return int(t[:2])*60 + int(t[2:])
    controls = {}
    for j in range(1665,1673):
        if j in (1669,1670):
            continue
        first, second = [STA['SilverBay'+str(i)] for i in (j,j+1)]
        assert first['day']==second['day']==two['day']
        nm = km(point(first),point(second))/1.852
        times = [minute(second['time'][0])-minute(first['time'][i]) for i in (1,0)]
        controls[f'{j}-{j+1}']=[round(nm*60/t,2) for t in times]
    left = minute(two['time'][0])-minute(one['time'][1])
    right = minute(three['time'][0])-minute(two['time'][1])
    assert (left,right)==(120,63)
    def speed(pos, src, index, length):
        lengths = [km(a,pos),km(pos,c)]
        return {'position':[round(v,6) for v in pos],
                'km_from_previous_to_next':[round(v,2) for v in lengths],
                'knots_between_tows':[round(v*60/mins/1.852,2) for v,mins in zip(lengths,[left,right])],
                'knots_start_to_start':[round(v*60/mins/1.852,2) for v,mins in zip(lengths,[
                    minute(two['time'][0])-minute(one['time'][0]),minute(three['time'][0])-minute(two['time'][0])])],
                'bathymetry_m':grid(src,index,length,pos)}
    links = {}
    for k in range(1670,1673):
        links[k] = {'matched':len([r for r in rows if station(r) in [str(k),'SB'+str(k),'SILVERBAY'+str(k)]])}
    pred = (b[0]-1,b[1])
    assert all(km(position(r),pred)<1.5 for r in mcz)
    assert all(km(position(r),b)<0.5 for r in primary)
    return {'regional_day_hits':len(rows),'station_counts':links,'fields_with_printed_position': Counter(r['institutionCode'] for r in primary),
            'printed_GBIF_keys':sorted(r['key'] for r in primary),
            'MCZ_GBIF_keys':[r['key'] for r in mcz],
            'USNM_mollusk':conus['darcx'],
            'minutes_between_tows':[left,right],
            'other_legs_knots_between_and_start_to_start':controls,
            'other_leg_maxima':list(map(max,zip(*controls.values()))),
            'log_depth_m': sorted(round(f*1.8288,3) for f in two['fathoms']),
            'printed':speed(b,'latgrid',1,9),'change_34_to_33':speed(pred,'latgrid',2,9),
            'MCZ':speed(position(mcz[0]),'latgrid',3,9),
            'mollusk_label':speed((pred[0],b[1]-2),'conus',0,1),
            'controls':{k:grid('latgrid',i,9,pt) for k,i,pt in [('1669',0,a),('1671',4,c),('1672',5,d)]}}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    results = {'starting_cases':initial(), 'Oregon':oregon(), 'Pillsbury':pillsbury(),
               'taxon_search':overlap(), 'Silver_Bay_1670':silver_bay()}
    output = json.dumps(results,indent=2,ensure_ascii=False)+'\n'
    if args.check:
        if output != (ROOT/'results.json').read_text():
            raise SystemExit('Depth results differ from archive')
        print('Verified three basket-star depth exceptions, shared museum event and Silver Bay navigation comparison.')
    else:
        print(output,end='')


if __name__=='__main__':
    main()
