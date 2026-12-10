"""Replay the frozen novelty analyses and check the matched hake tables."""
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def verify_hake():
    data=HERE/'hake'
    manifest=json.loads((data/'sources.json').read_bytes())
    for group,key in [('jrc','extract'),('icatmar','release')]:
        m=manifest[group]
        assert hashlib.sha256((data/m[key+'_file']).read_bytes()).hexdigest()==m[key+'_sha256']
    for file,digest in manifest['plans'].items():
        assert hashlib.sha256((data/file).read_bytes()).hexdigest()==digest
    all_pairs=json.loads((data/'pairs.json').read_bytes())
    results=json.loads((data/'results.json').read_bytes())
    for name in ('ICATMAR','MEDITS'):
        subset=[(r['star'],r['comparison']) for r in all_pairs if r['survey']==name]
        ids={r['key'] for pair in subset for r in pair}
        assert len(ids)==2*len(subset)
        contrast=results[name.lower()]['primary']
        if name=='MEDITS':
            contrast=contrast['under_15cm']
        differences=[]
        for yes,no in subset:
            assert yes['star'] and not no['star']
            if name=='ICATMAR':
                assert all(yes[k]==no[k] for k in ('port','stratum','season'))
                assert abs(yes['depth_m']-no['depth_m'])<=50
                differences.append(yes['all_hake']-no['all_hake'])
            else:
                assert yes['year']==no['year'] and abs(yes['depth_m']-no['depth_m'])<=25
                differences.append(yes['raised'][1]/yes['area_km2']-no['raised'][1]/no['area_km2'])
        assert contrast['pairs']==len(subset)
        assert contrast['median_paired_difference']==statistics.median(differences)
        assert contrast['higher']==sum(v>0 for v in differences)


def main():
    for folder,script,result in (
            ('census','replay.py','results.json'),('locality','check.py','results.json'),
            ('occurrence','replay.py','results.json'),('living-depth','analyze.py','results.json'),
            ('medits','analyze.py','depth.json'),('medits','persistence.py','revisits.json'),
            ('medits','intermediate.py','intermediate.json'),('literature','analyze.py','results.json')):
        computed=subprocess.check_output([sys.executable,str(HERE/folder/script)])
        assert json.loads(computed)==json.loads((HERE/folder/result).read_bytes()),(folder,script)
    verify_hake()
    print('Verified the historical census, geographical correction, ecological comparisons, and matched-pair summaries.')


if __name__=='__main__':
    main()
