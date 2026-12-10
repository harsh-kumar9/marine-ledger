"""Offline replay of GEOME and museum crosswalks, conditioned host comparison and controls."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'sources'
FOCAL = 'Astrocyclus caecilia'
TARGET = {'Thesea', 'Scleracis'}
SI = '821cc27a-e3bb-4bc5-ac34-89ada245069d'


def load(name):
    return json.loads((SRC / name).read_text())


def table(name='pc22full', part='Samples'):
    with zipfile.ZipFile(SRC / name) as z:
        return list(csv.DictReader(io.StringIO(z.read(part + '_output.csv').decode('utf-8-sig'))))


def occurrences(name):
    j = load(name)
    assert j['endOfRecords'] and j['count'] == len(j['results'])
    return j['results']


def date(r):
    return '-'.join(r[k + 'Collected'].zfill(2) for k in ['year', 'month', 'day'])


def dive(r):
    return r['eventID'].split('_')[1]


def close(a, b):
    return all(abs(float(a[k]) - float(b[k])) <= .0001 for k in ['decimalLatitude', 'decimalLongitude'])


def linked(row, by_id):
    host = by_id[row['associatedTaxa'].split('host: ')[1]]
    assert host['eventID'] == row['eventID']
    assert row['materialSampleID'] in host['associatedTaxa'].split('assoc: ')[1].split('|')
    return host


def compare(corals, hosts, genera=TARGET):
    """Condition on positives and category totals per dive, then convolve hypergeometrics."""
    ids = {r['materialSampleID'] for r in hosts}
    assert len(ids) == len(hosts) and ids <= {r['materialSampleID'] for r in corals}
    groups = defaultdict(Counter)
    for r in corals:
        a = int(r['genus'] in genera)
        b = int(r['materialSampleID'] in ids)
        groups[dive(r)].update(dict(n=1, target=a, linked=b, target_linked=a*b))
    mass = {0: Fraction(1)}
    contributing = {}
    for d, row in sorted(groups.items()):
        n, a, k = row['n'], row['target'], row['linked']
        if not k:
            continue
        contributing[d] = dict(row)
        new = defaultdict(Fraction)
        for previous, p in mass.items():
            for j in range(k + 1):
                new[previous + j] += p * Fraction(math.comb(a, j)*math.comb(n-a, k-j), math.comb(n, k))
        mass = new
    assert sum(mass.values()) == 1
    totals = {k:sum(r[k] for r in groups.values()) for k in ('n','target','linked','target_linked')}
    tail = sum(p for j,p in mass.items() if j >= totals['target_linked'])
    return dict(totals, expected=round(float(sum(j*p for j,p in mass.items())), 6),
                p_ge=round(float(tail), 8), exact=str(tail), dives=contributing)


def match(row, event, records):
    usnm = row['voucherCatalogNumber'].replace('USNM_IZ_', 'USNM ')
    twins = [r for r in records if r.get('catalogNumber') == usnm and r.get('recordNumber') == row['materialSampleID']]
    expected = {'PRESERVED_SPECIMEN'} if row['materialSampleID']=='PC22_0305' else {'PRESERVED_SPECIMEN','MATERIAL_SAMPLE'}
    assert len(twins) == len(expected) and {r['basisOfRecord'] for r in twins} == expected, (row['materialSampleID'], len(twins))
    for r in twins:
        assert r['locationID'] == row['eventID'] and r['eventDate'] == date(event) and close(event, r)
        assert r['depth'] == float(event['minimumDepthInMeters']) and r['scientificName'].startswith(row['scientificName'])
    specimen, = [r for r in twins if r['datasetKey'] == SI]
    return dict(sample=row['materialSampleID'], museum=usnm, record=specimen['key'],
                mirror=next((r['key'] for r in twins if r['key'] != specimen['key']), None),
                name=row['scientificName'], id_basis=row['identificationRemarks'],
                ark=row['bcid'], no_voucher='no voucher' in specimen['occurrenceRemarks'].lower())


def collection(manifest):
    samples, events = table(), {i['eventID']:i for i in table(part='Events')}
    by_id = {i['materialSampleID']:i for i in samples}
    assert len(samples) == len(by_id) == 629 and len(events) == 474
    stars = occurrences('starsgenus')
    museum = [r for file in 'abcexy' for r in occurrences('pc22'+file)]
    photos = {r[k]:r for part in ('sample_photos', 'event_photos') for r in table(part=part)
              for k in ('img512', 'img1024') if r[k]}
    media = {m['identifier']:m for r in museum for m in r.get('media', [])}
    images = defaultdict(list)
    for file, meta in manifest.items():
        if not file.endswith('.jpg'):
            continue
        url = meta['url']
        if url in media:
            assert media[url]['creator'] == 'Nina Ramos' and 'zero/1.0' in media[url]['license']
            images[{'img130.jpg':'PC22_0130','img353.jpg':'PC22_0353'}[file]].append(file)
        else:
            r = photos[url]
            images[r.get('materialSampleID', r.get('eventID'))].append(file)
    oph = [i for i in samples if i['class']=='Ophiuroidea']
    hosts = {r['materialSampleID']:linked(r, by_id) for r in oph if r['associatedTaxa'].startswith('host: ')}
    focal = sorted([r for r in samples if r['scientificName']==FOCAL], key=lambda r:r['materialSampleID'])
    assert len(focal) == 6 and len({r['eventID'] for r in focal}) == 6
    pairs = []
    for r in focal:
        sid = r['materialSampleID']
        h = hosts[sid]
        e = events[r['eventID']]
        assert h['catalogNumber'] == r['catalogNumber'].split('_A')[0]
        assert h['class']=='Octocorallia' and h['individualCount']=='1'
        assert e['minimumDepthInMeters'] == e['maximumDepthInMeters']
        a, b = match(r,e,stars), match(h,e,museum)
        a['alternative'] = 'compare to' in r['identificationRemarks'].lower()
        others = {s:by_id[s]['scientificName'] for s in h['associatedTaxa'].split('assoc: ')[1].split('|') if s != sid}
        assert images[sid] and images[e['eventID']]
        pairs.append(dict(star=a, host=b, event=e['eventID'], date=date(e), time=e['timeOfDay'],
                          depth_m=float(e['minimumDepthInMeters']), field_size_note=h['organismRemarks'],
                          other_associates=others, specimen_images=images[sid], event_images=images[e['eventID']]))
    assert 'could not be separated without damage' in next(r for r in museum if r['key']==4870426112)['occurrenceRemarks']
    assert 'with basket star' in by_id['PC22_0352']['organismRemarks']
    assert by_id['PC22_0354']['eventID']==by_id['PC22_0352']['eventID'] and not by_id['PC22_0354']['associatedTaxa']
    raw = [r for r in samples if r['class']=='Octocorallia']
    units = {}
    for r in raw:
        code = r['catalogNumber']
        assert code
        if code in units:
            old = units[code]
            assert all(old[k] == r[k] for k in ('scientificName','eventID','individualCount','associatedTaxa'))
        units[code] = r
    octos = list(units.values())
    all_hosts = [hosts[p['star']['sample']] for p in pairs]
    def keep(*flags):
        return [h for p,h in zip(pairs, all_hosts) if not any(p['star'][k] for k in flags)]
    tests = {'all':compare(octos,all_hosts),
             'direct_associate_recorded':compare([i for i in octos if i['associatedTaxa'].startswith('assoc:')],all_hosts),
             'positive_count':compare([i for i in octos if int(i['individualCount'])>0], all_hosts),
             'primary_B_codes':compare([i for i in octos if i['catalogNumber'].endswith('B') and not i['associatedTaxa'].startswith('host:')],all_hosts),
             'exclude_both':compare(octos,keep('no_voucher','alternative')),
             'exclude_no_voucher':compare(octos,keep('no_voucher')),
             'exclude_alternative':compare(octos,keep('alternative'))}
    exploratory = {g:compare(octos, all_hosts, {g}) for g in sorted({i['genus'] for i in all_hosts})}
    control = [hosts[r['materialSampleID']] for r in oph if r['scientificName'].split()[0]=='Asteroporpa']
    exploratory['Asteroporpa_on_Muricea'] = compare(octos,control,{'Muricea'})
    return dict(pairs=pairs, tests=tests, exploratory=exploratory,
                raw_coral_rows=len(raw), counts=Counter(i['individualCount'] for i in raw),
                duplicate_codes={k:v for k,v in Counter(i['catalogNumber'] for i in raw).items() if v>1},
                ophiuroids=len(oph), ophiuroid_host_classes=Counter(i['class'] for i in hosts.values()),
                survey_context=survey(octos, all_hosts))


def survey(octos, hosts):
    with gzip.open(SRC / 'noaa.csv.gz','rt') as f:
        rows = list(csv.DictReader(f))[1:]  # first line after header holds units
    assert len({r['SampleID'] for r in rows}) == len(rows) and not any(r['AssociatedTaxa'] for r in rows)
    obs = [i for i in rows if i['Class']=='Octocorallia']
    out = {}
    for d in sorted({dive(h) for h in hosts}):
        selected = [i for i in octos if dive(i)==d]
        available = [i for i in obs if i['EventID'].startswith('ROV-'+d[3:]+'-')]
        out[d] = dict(collected=Counter(i['genus'] for i in selected), survey=Counter(i['Genus'] for i in available),
                      survey_rows=len(available), collected_lots=len(selected))
    return dict(rows=len(rows), octocorals=len(obs), genus_missing=sum(not i['Genus'] for i in obs), by_dive=out)


def rhodolith():
    rows = table('exportraw')
    events = {r['eventID']:r for r in table('exportraw','Events')}
    assert len(rows)==505 and len(events)==48
    records = {}
    for key in ['gbstar','gbcoral','gbalt','gbthird','controlstar','controlhost']:
        r = {k.split('/')[-1]:v for k,v in load(key+'verbatim').items()}
        assert r['datasetKey']==SI
        entry = {k:r.get(k) for k in ('key','recordNumber','catalogNumber','eventDate','locationID','individualCount','minimumDepthInMeters','scientificName','order','occurrenceRemarks')}
        if key!='gbthird':
            sample, = [s for s in rows if s['materialSampleID']=='RHODO_'+r['recordNumber']]
            e = events[sample['eventID']]
            assert e['eventID']==r['locationID'].replace('-','_') and date(e)==r['eventDate'] and close(e,r)
            assert float(r['minimumDepthInMeters'])==float(e['minimumDepthInMeters'])
            assert r['catalogNumber'].split()[-1]==sample['voucherCatalogNumber'].split(':')[-1]
            entry.update(geome_label=sample['scientificName'], geome_note=sample['occurrenceRemarks'])
        records[key] = entry
    star, coral, alt = (records[k] for k in ('gbstar','gbcoral','gbalt'))
    assert '1503009' in star['occurrenceRemarks'] and '1503030' in coral['geome_note'] and 'SJP 135' in coral['geome_note']
    assert records['gbthird']['order']=='Amphipoda' and star['locationID']!=coral['locationID']
    assert star['locationID']==alt['locationID'] and 'Two commensal basket stars' in alt['occurrenceRemarks']
    assert records['controlstar']['locationID']==records['controlhost']['locationID']
    assert '1484616' in records['controlstar']['occurrenceRemarks'] and '1552770' in records['controlhost']['occurrenceRemarks']
    stations = {}
    pts = []
    for n in ['24','38']:
        eid = 'NSF_RHODOLITH_'+n
        e = events[eid]
        pts.append([math.radians(float(e[k])) for k in ('decimalLatitude','decimalLongitude')])
        here = [i for i in occurrences('gb'+n) if i.get('locationID')==eid.replace('_','-')]
        stations[n] = dict(geome_ophiuroids=[i['materialSampleID'] for i in rows if i['eventID']==eid and i['class']=='Ophiuroidea'],
                           museum_ophiuroids=[i['catalogNumber'] for i in here if i.get('class')=='Ophiuroidea'])
    (x,y),(a,b) = pts
    distance = 12742 * math.asin(math.sqrt(math.sin((x-a)/2)**2+math.cos(x)*math.cos(a)*math.sin((y-b)/2)**2))
    return dict(records=records, stars_at_stations=stations, station_separation_km=round(distance,2))


def scope():
    accepted = {r['scientificname']:r['AphiaID'] for i in ['tax1','tax2'] for r in load(i) if r['status']=='accepted'}
    assert accepted == {FOCAL:243182, 'Ophiocreas lumbricus':243599}
    out = {}
    for f in ('starsgenus','lumbricus'):
        rows = occurrences(f)
        out[f] = dict(names=Counter(i['scientificName'] for i in rows),
                      types={r['catalogNumber']:r['typeStatus'] for r in rows if r.get('typeStatus')},
                      associated_taxa=[r['key'] for r in rows if r.get('associatedTaxa')])
    sizes, other = {}, []
    for exp in load('mdbcprojects'):
        code = exp['expeditionCode']
        if code=='PC2202L1':
            continue
        rows = table(code)
        sizes[code]=len(rows)
        for r in rows:
            if r['scientificName'] in accepted:
                other.append({k:r[k] for k in ('eventID','materialSampleID','identificationRemarks','scientificName','associatedTaxa')})
    assert [r['materialSampleID'] for r in other]==['SH11764']
    assert not any(r['materialSampleID']=='SH11746' for r in table('PE1925')) and not occurrences('sh11746')
    assert any('SH11746' in r.get('occurrenceRemarks','') for r in occurrences('diaphus') if r['key']==5936492003)
    return dict(accepted=accepted, gbif=out, other_expedition_sizes=sizes, other_focal_records=other)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'sources.json').read_text())
    for f,meta in manifest.items():
        data = (SRC/f).read_bytes()
        assert len(data)==meta['bytes'] and hashlib.sha256(data).hexdigest()==meta['sha256'],f
    results = dict(scope=scope(), gulf2018=rhodolith(), gulf2022=collection(manifest))
    path = ROOT/'results.json'
    rendered = json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True)+'\n'
    if args.check:
        assert rendered == path.read_text(), 'Results differ from offline replay'
    else:
        path.write_text(rendered)
    print(len(manifest),'sources verified,',len(results['gulf2022']['pairs']),'paired lots')


if __name__ == '__main__':
    main()
