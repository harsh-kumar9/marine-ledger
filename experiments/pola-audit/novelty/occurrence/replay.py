"""Screen joint coverage for the two accepted species without conflating published data compilations."""
from collections import defaultdict
import gzip
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent


def screen():
    per_taxon={}
    for aphia in (124226,141434):
        meta=json.loads((HERE/'sources.json').read_bytes())[str(aphia)]
        raw=gzip.decompress((HERE/'sources'/f'{aphia}.json.gz').read_bytes())
        assert hashlib.sha256(raw).hexdigest()==meta['sha256']
        d=json.loads(raw)
        assert len(d['results'])==d['total'] and len({r['id'] for r in d['results']})==d['total']
        rows=defaultdict(list)
        for r in d['results']:
            if r.get('absence') or r.get('dropped'):continue
            rows[r['dataset_id']].append(r)
        per_taxon[aphia]=rows
    star,clam=per_taxon.values()
    common=sorted(star.keys() & clam.keys())
    shared=[]
    for dataset in common:
        for a in star[dataset]:
            for b in clam[dataset]:
                if (a.get('eventID') and a['eventID']==b.get('eventID')) or (a.get('decimalLatitude'),a.get('decimalLongitude'))==(b.get('decimalLatitude'),b.get('decimalLongitude')):
                    shared.append([a['id'],b['id'],dataset])
    return dict(counts={t:{uid:len(rr) for uid,rr in ds.items()} for t,ds in per_taxon.items()},
                common_dataset_ids=common,same_source_event_or_exact_position_candidates=shared)


if __name__=='__main__':
    print(json.dumps(screen(),indent=2))
