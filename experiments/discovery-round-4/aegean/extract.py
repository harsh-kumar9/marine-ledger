"""Transcribe text-layer data from the authors' station and specimen tables."""
import json
import re
from pathlib import Path
from pypdf import PdfReader

base = Path(__file__).resolve().parent
pdf = PdfReader(base / 'sources/bogi-galil-extract.pdf')
p = [page.extract_text(extraction_mode='layout') for page in pdf.pages]
# Extracted PDF pages correspond to journal pp. 79, 80, 84, 85, 86, 87.
events = []
pat = re.compile(r"(9[4-9](?:HF|H|A)?(?:A|\d+))\s+(\d+)[º.](\d+)’N\s+(\d+)[º.](\d+)’E\s+(\d+)\s+(\w+) (19\d\d)")
for m in pat.finditer(p[5]):
    code, lat, latmin, lon, lonmin, depth, month, year = m.groups()
    events.append(dict(code=code, year=int(year), month=month, depth=int(depth),
                       dms=[lat,latmin,lon,lonmin], nominal=code[2:]))
assert len(events) == len(set(e['code'] for e in events)) == 91
def counts(text):
    return {code:int(count) for code,count in re.findall(r"(9[4-9](?:HF|H|A)?(?:A|\d+))\s*\((\d+)\)",text)}

k_start = p[3].index('Material examined.-')
k_counts = counts(p[3][k_start:p[3].index('A total of 561',k_start)])
c_start = p[3].rindex('Material examined.-')
c_text = p[3][c_start:] + ' ' + '\n'.join(l[:82] for l in p[4].splitlines()[:20])
c_counts = counts(c_text)
print('extract:',len(k_counts),sum(k_counts.values()),len(c_counts),sum(c_counts.values()))
print('declared:', next(l.strip()[:79] for l in p[4].splitlines() if 'living' in l))
(base/'tables.json').write_text(json.dumps(dict(events=events,kelliella=k_counts,cardiomya=c_counts),indent=2)+'\n')
