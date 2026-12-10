"""Recalculate the Gulf/Florida basket-star comparisons from frozen label data."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
from compare import compare

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'sources'
MANIFEST = json.loads((SRC / 'manifest.json').read_text())['sources']


def raw(name):
    data = gzip.decompress((SRC / MANIFEST[name]['file']).read_bytes())
    assert hashlib.sha256(data).hexdigest() == MANIFEST[name]['download_sha256']
    return data.decode()


def source(name):
    return json.loads(raw(name))


def museum(name):
    return {key.rsplit('/', 1)[-1]: value for key, value in source(name).items()}


def genbank():
    entries = {}
    for data in ('txtall', 'compareall', 'genrna', 'rna0', 'rna1', 'rna2', 'rna3'):
        for record in raw(data).split('LOCUS')[1:]:
            header, sequence = record.split('ORIGIN')
            accession, length = header.split()[:2]
            fields = dict(re.findall(r'/(\w+)="([^"]+)"', header))
            seq = re.sub('[^a-z]', '', sequence).upper()
            assert len(seq) == int(length)
            entries[accession] = dict(fields, seq=seq)
    for query in ('genfound', 'calds', 'strains', 'coi5131'):
        result = source(query)['esearchresult']
        assert int(result['count']) == len(result['idlist'])
        assert all(x.split('.')[0] in entries for x in result['idlist'])
    return entries


def accession_audit(entries):
    table = json.loads((SRC / '2011-accessions.json').read_text())
    numbers = [row[0] for row in table['rows']]
    assert len(numbers) == len(set(numbers)) == 52
    listed = [acc for row in table['rows'] for acc in row[1:] if acc]
    assert len(listed) == len(set(listed)) == 150
    for line in json.loads((SRC / '2011-table.json').read_text())['rows']:
        assert [line['voucher'].split(':')[-1], line['28S'], line['18S'], line['16S']] in table['rows']
    controls = {}
    changes = []
    for index, gene in enumerate(table['columns'][1:], start=1):
        direct = []
        unknown = []
        discrepancies = []
        for row in table['rows']:
            voucher, supplied = row[0], row[index]
            if not supplied:
                continue
            source_record = entries[supplied]
            assert source_record['product'] == gene + ' ribosomal RNA'
            identifier = source_record.get('specimen_voucher')
            if not identifier:
                unknown.append(supplied)
            # AB605168 omits the hyphen in the printed NSMT E-5640.
            elif identifier.split(':')[-1].replace('-', '') == voucher.replace('-', ''):
                direct.append(supplied)
            else:
                discrepancies.append(supplied)
                # Both other gene deposits must recover the printed voucher.
                assert gene == '28S'
                control, = {entries[acc]['specimen_voucher'] for acc in row[2:]}
                assert control.split(':')[-1] == voucher
                intended, = [acc for acc, entry in entries.items()
                             if entry.get('product') == source_record['product']
                             and entry.get('specimen_voucher') == control]
                changes.append({'voucher': control, 'reported': supplied,
                                'reported_voucher': identifier, 'voucher_matched': intended})
        controls[gene] = {'match': len(direct), 'conflict': len(discrepancies),
                          'unresolved': unknown, 'blank': 52 - len(direct) - len(unknown) - len(discrepancies)}
    reported = [row['reported'] for row in changes]
    matched = [row['voucher_matched'] for row in changes]
    assert reported == ['AB6050' + str(i) for i in range(50, 65)]
    assert matched == reported[1:] + reported[:1]
    return {'specimen_rows': len(numbers), 'by_marker': controls, 'crosswalk': changes}


def focal_sample():
    with zipfile.ZipFile(ROOT / 'hosts/sources/exportraw') as archive:
        samples = list(csv.DictReader(io.StringIO(archive.read('Samples_output.csv').decode())))
        focal, = [s for s in samples if s['materialSampleID'] == 'RHODO_SJP_135']
        assert focal['voucherCatalogNumber'] == 'USNM:IZ:1503130'
        assert focal['boldProcessID'] == 'ULLRO131-19' and focal['boldBIN'] == 'BOLD:AEA1878'
        assert focal['scientificName'] == 'Astrophyton muricatum'
        records = archive.read('CO1.fasta').decode().split('>')[1:]
        record, = [r for r in records if '[tissueID = RHODO_SJP_135.1]' in r.splitlines()[0]]
        sequence = ''.join(record.splitlines()[1:]).replace('-', '')
        assert len(sequence) == 658 and set(sequence) == set('ACGT')
    star = json.loads((ROOT / 'hosts/sources/gbstarverbatim').read_text())
    assert star['http://rs.tdwg.org/dwc/terms/catalogNumber'] == 'USNM 1503130'
    assert star['http://rs.tdwg.org/dwc/terms/scientificName'] == 'Astrocyclus caecilia'
    return sequence, {'samples': len(samples), 'CO1_entries': len(records)}


def distances(sequences):
    # Recount every full-overlap comparison directly after finding the offset.
    rows = []
    for name in ['AB758799', 'AB758774', 'SJP135']:
        for ref in ['FLBAR1667-20', 'FLBAR735-18', 'KU895096', 'KU895106', 'SJP135']:
            if name == ref:
                continue
            a, b = sequences[name], sequences[ref]
            match = compare(a, b)
            assert match['strand'] == '+'
            start = match['offset']
            a, b = a[max(start, 0):], b[max(-start, 0):]
            pairs = list(zip(a, b))
            assert len(pairs) == match['sites']
            assert sum(x != y for x, y in pairs) == match['differences']
            row = dict(query=name, reference=ref, **match)
            if name.startswith('AB') and ref.startswith('KU'):
                assert start == -39 and len(pairs) == 1392
                row['differences_in_BOLD_window'] = sum(x != y for x, y in pairs[8:666])
                row['differences_outside_BOLD_window'] = match['differences'] - row['differences_in_BOLD_window']
            rows.append(row)
    return rows


def family_screen(family, sequences):
    candidates = [r for r in family if r['marker_code'] in ('COI-5P', 'COI-3P')]
    output = {}
    assert len(family) == source('gorg')['recordsTotal']
    for subset in ('astracmedata', 'astrophytondata'):
        check = [json.loads(row) for row in raw(subset).splitlines()]
        assert all(c in family for c in check)
    for key in ('sjp', 'aea', 'astrocyclus'):
        assert source(key)['recordsTotal'] == 0
    for key in ('AB758799', 'AB758774', 'SJP135'):
        hits = []
        excluded = []
        for item in candidates:
            ids = [str(item.get(x) or '') for x in ('processid', 'sampleid', 'museumid', 'fieldid', 'insdc_acs')]
            candidate = re.sub('[^A-Z0-9]', '', ' '.join(ids).upper())
            if key in ids or any(x in candidate for x in ('ULLRO13119', 'SJP135', 'USNM1503130')):
                excluded.append(item['processid'])
                continue
            match = compare(sequences[key], item['nuc'])
            if match:
                hits.append(dict(process=item['processid'], name=item['identification'], **match))
        hits.sort(key=lambda row: (row['differences'] / row['sites'], -row['sites'], row['process']))
        output[key] = {'mirrors_removed': excluded, 'comparable_records': len(hits), 'nearest_three': hits[:3]}
    return {'records': len(family), 'processes': len({x['processid'] for x in family}),
            'COI_records': len(candidates), 'by_query': output}


def label_audit(records, bold):
    findings = []
    published = json.loads((SRC / '2011-table.json').read_text())['rows']
    for row in published:
        catalogue = museum('g' + row['voucher'][-4:])
        assert catalogue['catalogNumber'] == row['voucher'][-4:] + '-Echinodermata'
        assert all(records[row[locus]]['specimen_voucher'] == row['voucher'] for locus in ('16S', '18S'))
        actual, = [k for k, r in records.items() if r.get('specimen_voucher') == row['voucher']
                   and r.get('product') == '28S ribosomal RNA']
        assert actual != row['28S']
        lat, lon = float(catalogue['decimalLatitude']), -float(catalogue['decimalLongitude'])
        for axis, degrees, minutes in [(lat, row['latitude_deg'], row['latitude_min']),
                                       (lon, row['longitude_deg_w'], row['longitude_min'])]:
            assert abs((axis - degrees) * 100 - minutes) <= 0.00501
        findings.append({'lot': row['voucher'], 'catalogue': catalogue['scientificName'],
                         'paper': row['label'], '28S_table': row['28S'], '28S_by_voucher': actual,
                         '28S_table_points_to': records[row['28S']]['specimen_voucher']})
    assert records['AB758774']['specimen_voucher'] == 'FMNH:UF5053'
    assert records['AB758799']['isolate'] == 'Apmur-01' and 'specimen_voucher' not in records['AB758799']
    for accession in ['KU895096', 'KU895106']:
        entry = records[accession]
        lot = entry['specimen_voucher'][2:]
        current = museum('gb' + lot)
        assert current['catalogNumber'] == lot + '-Echinodermata'
        assert current['scientificName'] == entry['organism']
    for process, label in [('FLBAR1667-20', 'fsbc138'), ('FLBAR735-18', 'fs379')]:
        item = bold[process]
        matching = museum(label)
        assert matching['eventDate'] == item['collection_date_start']
        assert matching['scientificName'] == item['identification']
        if item['coord']:
            assert all(abs(float(matching[k]) - v) < 0.00005 for k, v in zip(
                ('decimalLatitude', 'decimalLongitude'), item['coord']))
        else:
            assert matching['catalogNumber'] == item['museumid']
    assert bold['FLBAR735-18']['museumid'] == 'FSBC I ' + museum('fs397v')['catalogNumber']
    assert museum('fs397v')['scientificName'] == 'Astropecten articulatus'
    return findings


def geography(records):
    lat, lon = [float(museum('g5131')[k]) for k in ('decimalLatitude', 'decimalLongitude')]
    stations = source('run13')
    assert stations['endOfRecords'] and len(stations['results']) == stations['count'] == 8
    for result in stations['results']:
        assert result['fieldNumber'] == 'GHB07-01' and result['eventDate'] == '2007-03-13'
        assert abs(result['decimalLatitude'] - lat) < 1e-6 and abs(result['decimalLongitude'] - lon) < 1e-6
        assert result['depth'] == 260 and result['depthAccuracy'] == 20
    points = [r['location'] for r in source('gbcoords')['results']]
    assert points[0] == {'lat': lat, 'lng': lon}
    for row in json.loads((SRC / '2011-table.json').read_text())['rows']:
        candidate = row['voucher'] == 'FMNH:UF5131'
        entry = records['AB758799' if candidate else 'AB758774']
        assert entry['geo_loc_name'] == f"USA: Florida Straits, {row['depth_m']} m depth"
        north, west = re.fullmatch(r'([0-9.]+) N ([0-9.]+) W', entry['lat_lon']).groups()
        if candidate:
            seq_lat, seq_lon = float(north), -float(west)
            assert points[1] == {'lat': seq_lat, 'lng': seq_lon}
            assert abs(seq_lat - (row['latitude_deg'] + row['latitude_min'] / 60)) < 0.00005
            assert abs(seq_lon + row['longitude_deg_w'] + row['longitude_min'] / 60) < 0.00005
        else:
            for field, key, number in [('decimalLatitude', 'lat', float(north)),
                                       ('decimalLongitude', 'lng', -float(west))]:
                assert points[2][key] == float(museum('g5053')[field])
                assert abs(points[2][key] - number) < 0.00005
    lat1, lat2 = math.radians(lat), math.radians(seq_lat)
    dlon = math.radians(lon - seq_lon)
    h = math.sin((lat1 - lat2) / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    return {'UF5131_vs_AB758799_km': round(12742 * math.asin(math.sqrt(h)), 2),
            'GHB07-01_fish_lots': stations['count'], 'GHB07-01_depth_m': [240, 280],
            'GEBCO2020_depth_m_UF5131_AB758799_UF5053': [-x['elevation'] for x in source('gbcoords')['results']]}


def eligible(kind):
    pages = [source('depth' + kind)]
    if kind == 'P':
        pages.append(source('depthP2'))
    rows = [x for page in pages for x in page['results']]
    assert pages[-1]['endOfRecords'] and len(rows) == pages[0]['count'] == len({x['key'] for x in rows})
    assert all(x['speciesKey'] == source('name' + kind)['usageKey'] for x in rows)
    excluded_dates = {'2007-03-13', '2007-03-16', '2011-05-05', '2012-05-14', '2017-08-31',
                      '2018-02-25', '2018-05-08'}
    depth = [r for r in rows if r.get('depth') is not None]
    dated = [r for r in depth if re.fullmatch(r'\d{4}-\d{2}-\d{2}', r.get('eventDate', ''))]
    held = [r for r in dated if r['eventDate'] not in excluded_dates]
    return held, {'downloaded': len(rows), 'with_depth': len(depth),
                  'with_depth_and_day': len(dated), 'after_discovery_date_exclusion': len(held)}


def institution(row):
    return row.get('institutionCode') or row.get('collectionCode') or row['datasetKey']


def grouped(rows, precision):
    groups = defaultdict(list)
    for r in rows:
        key = (r['eventDate'], round(r['decimalLatitude'], precision), round(r['decimalLongitude'], precision))
        groups[key].append(r)
    return groups


def events(rows, precision):
    output = []
    for group in grouped(rows, precision).values():
        low = min(r['depth'] - (r.get('depthAccuracy') or 0) for r in group)
        high = max(r['depth'] + (r.get('depthAccuracy') or 0) for r in group)
        output.append((low, median(r['depth'] for r in group), high))
    return output


def order(a, p, precision=3):
    a, p = events(a, precision), events(p, precision)
    pairs = len(a) * len(p)
    return {'events_A_P': [len(a), len(p)], 'median_m_A_P': [round(median(e[1] for e in side), 3)
                                                            for side in (a, p)],
            'pairs': pairs, 'A_deeper': sum(x[1] > y[1] for x in a for y in p),
            'A_entire_interval_deeper': sum(x[0] > y[2] for x in a for y in p)}


def separation_km(a, b):
    lat_a, lat_b = math.radians(a[1]), math.radians(b[1])
    delta = math.radians(a[2] - b[2])
    h = math.sin((lat_a - lat_b) / 2)**2 + math.cos(lat_a) * math.cos(lat_b) * math.sin(delta / 2)**2
    return 12742 * math.asin(math.sqrt(h))


def local_pairs(a, p, restrict):
    references = grouped(p, 3)
    pairs = []
    for key, group in grouped(a, 3).items():
        options = []
        for other, records in references.items():
            if restrict:
                if abs(int(key[0][:4]) - int(other[0][:4])) > 10:
                    continue
                if not set(map(institution, group)).intersection(map(institution, records)):
                    continue
            distance = separation_km(key, other)
            if distance <= 100:
                options.append((distance, other))
        if not options:
            continue
        distance, closest = min(options)
        other = references[closest]
        x, = events(group, 3)
        y, = events(other, 3)
        pairs.append({'A_keys': sorted(r['key'] for r in group), 'P_keys': sorted(r['key'] for r in other),
                      'km': round(distance, 2), 'median_depth_m': [round(x[1], 3), round(y[1], 3)],
                      'A_deeper': x[1] > y[1], 'separated': x[0] > y[2]})
    return {'matched': len(pairs), 'distinct_comparators': len({tuple(r['P_keys']) for r in pairs}),
            'deeper': sum(r['A_deeper'] for r in pairs), 'separated': sum(r['separated'] for r in pairs),
            'examples': pairs}


def held_out_depths():
    a, na = eligible('A')
    p, np = eligible('P')
    both = sorted(set(map(institution, a)) & set(map(institution, p)))
    within = {museum: order([x for x in a if institution(x) == museum],
                            [x for x in p if institution(x) == museum]) for museum in both}
    return {'A': na, 'P': np, 'three_decimals': order(a, p), 'one_decimal': order(a, p, 1),
            'explicit_intervals': order([r for r in a if r.get('depthAccuracy') is not None],
                                        [r for r in p if r.get('depthAccuracy') is not None]),
            'same_collection': within, 'nearest_100km': local_pairs(a, p, False),
            'same_museum_within_decade_100km': local_pairs(a, p, True),
            'shallowest_A': min(a, key=lambda r: r['depth'])['key'],
            'deepest_P': max(p, key=lambda r: r['depth'])['key']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for item in MANIFEST.values():
        assert hashlib.sha256((SRC / item['file']).read_bytes()).hexdigest() == item['sha256']
    family = [json.loads(row) for row in raw('gorgdata').splitlines()]
    bold = {item['processid']: item for item in family if item['marker_code'] == 'COI-5P'}
    records = genbank()
    sjp, coverage = focal_sample()
    sequences = {k: records[k]['seq'] for k in ('AB758774', 'AB758799', 'KU895096', 'KU895106')}
    sequences.update({k: bold[k]['nuc'] for k in ('FLBAR1667-20', 'FLBAR735-18')})
    sequences['SJP135'] = sjp
    result = {'accessions': accession_audit(records), 'archive': coverage, 'pairs': distances(sequences), 'labels': label_audit(records, bold),
              'family': family_screen(family, sequences), 'geography': geography(records),
              'depth': held_out_depths()}
    output = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.check:
        if output != (ROOT / 'results.json').read_text():
            raise SystemExit('Basket-star output differs from the archived results.')
        print('Verified basket-star accession cycle, family search, independent vouchers and western Atlantic depth comparisons.')
    else:
        print(output, end='')


if __name__ == '__main__':
    main()
