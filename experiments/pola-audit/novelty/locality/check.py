"""Locate the original east endpoints and the independently reported west endpoints."""
import gzip
import hashlib
from html import unescape
import re
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def inside(x,y,ring):
    hit=False
    for (x1,y1),(x2,y2) in zip(ring,ring[1:]):
        if (y1>y)!=(y2>y) and x < x1+(x2-x1)*(y-y1)/(y2-y1):
            hit=not hit
    return hit


def document_text(filename):
    source=HERE.parent/'literature'/'sources'/filename
    markup=gzip.decompress(source.read_bytes()).decode('utf-8')
    return ' '.join(unescape(re.sub('<[^>]+>',' ',markup)).split())


def replay():
    manifest=json.loads((HERE/'sources.json').read_bytes())
    path=HERE/'sources/region.json.gz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest['map']['local_sha256']
    lands=json.loads(gzip.decompress(path.read_bytes()))
    # Match the displayed notes rather than coordinates inferred from a regional polygon.
    note='Type locality Algarrobo Bank, Alboran Sea (36°21.08’N, 03°58.58’E, 349 m to 36°21.06’N, 03°58.07’E, 365 m)'
    for identifier in (827459,827460):
        assert note in document_text(f'worms-detail-{identifier}.html.gz')
    assert '03°58.6′ W, 349 m / 36°21.1′ N, 03°58.1′ W, 365 m' in document_text('pedrouzo-2014.html.gz')
    endpoints={}
    for point,lat,lon in [('start',36+21.08/60,3+58.58/60),('end',36+21.06/60,3+58.07/60)]:
        for direction,x in [('east',lon),('west',-lon)]:
            name=direction+'-'+point
            raw=(HERE/f'sources/etopo1-{name}.json').read_bytes()
            assert hashlib.sha256(raw).hexdigest()==manifest['relief'][name]['sha256']
            d=json.loads(raw)
            assert math.isclose(x,d['location']['x']) and math.isclose(lat,d['location']['y'])
            country=[p['name'] for p in lands if inside(x,lat,p['rings'][0]) and not any(inside(x,lat,r) for r in p['rings'][1:])]
            endpoints[name]=dict(longitude=x,latitude=lat,land=country,grid_elevation_m=int(d['value']))
    displacements={}
    for point in ('start','end'):
        r=endpoints['east-'+point]
        term=math.cos(math.radians(r['latitude']))*math.sin(math.radians(r['longitude']))
        displacements[point]=round(2*6371.0088*math.asin(abs(term)),2)
    return dict(endpoints=endpoints,east_to_west_km=displacements)


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
