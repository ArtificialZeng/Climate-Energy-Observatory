"""Extract counts and additive distances from the official CSV without rounding or row deletion.

Download the supplemental CSV from https://zenodo.org/records/19473497
as trials.csv in an empty directory. The derived file excludes flight identifiers.
"""
from pathlib import Path
import csv,hashlib
from decimal import Decimal as D, getcontext
from collections import defaultdict, Counter
getcontext().prec=60
src=Path('trials.csv')
assert hashlib.md5(src.read_bytes()).hexdigest()=='76cdb788ce7321283a7c076c739c01e8'
with src.open(encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f))
assert len(rows)==2363
cells=defaultdict(list)
ids=Counter(row['flight_id'] for row in rows)
for r in rows:
    flags=[r[k]for k in ('treatment','passes_level1','passes_level2','passes_level3')]
    assert all(f in ('True','False') for f in flags)
    t,l1,l2,l3=[f=='True' for f in flags]
    assert l1 and (t or not l2) and (l2 or not l3)
    v=D(r['distance_in_observation_region'])
    c=D(r['observed_contrail_km'])
    assert v.is_finite() and c.is_finite() and v>=0 and c>=0
    cells[('C' if not t else 'T3' if l3 else 'T2only' if l2 else 'T1only',r['aircraft_type'])].append((v,c))
out=['subset type n region_km contrail_km']
for (group,typ),a in sorted(cells.items()):
    x,y=zip(*a)
    out.append(f'{group} {typ} {len(a)} {sum(x):f} {sum(y):f}')
Path('CT01.txt').write_bytes(('\n'.join(out)+'\n').encode('ascii'))
print('rows',len(rows),'distinct ID strings',len(ids),'cells',len(cells))
