"""Rebuild anonymized rank groups from Zenodo 19473497. Save the original supplemental CSV as trials.csv in an empty directory."""
from pathlib import Path
import hashlib,csv
from fractions import Fraction as Q
from decimal import Decimal as D,getcontext
from collections import defaultdict
getcontext().prec=60
src=Path('trials.csv')
assert hashlib.md5(src.read_bytes()).hexdigest()=='76cdb788ce7321283a7c076c739c01e8'
with src.open(encoding='utf-8-sig',newline='')as f:
    control=[r for r in csv.DictReader(f) if r['treatment']=='False']
assert len(control)==1148
scores={k:[] for k in 'WFBD'}
y=[]
for r in control:
    w,f,d=[Q(r[x]) for x in ('forecast_warming_flown_plan','forecast_contrail_distance_flown_plan','distance_in_observation_region')]
    assert min(w,f,d)>0
    for key,v in zip('WFBD',(w,f,w*d/f,d)):
        scores[key].append(v)
    y.append(D(r['observed_warming']))
assert min(y)>=0
assert all(len(set(s))==len(control) for s in scores.values())
scores['Y']=y
rank={k: sorted(range(len(v)),key=lambda i:-v[i]) for k,v in scores.items()}
groups=defaultdict(list)
marks=[''.join('1' if i in rank[k][:115] else '0' for k in 'WFBD') for i in range(len(y))]
for i,m in enumerate(marks):
    groups[m].append(y[i])
out=['WFBD n sumY minY maxY']
for m in sorted(groups):
    v=groups[m]
    out.append(f'{m} {len(v)} {sum(v):f} {min(v):f} {max(v):f}')
out.append('score Y116')
for k in 'WFBD':
    out.append(f'{k} {y[rank[k][115]]:f}')
out.append('score Y1to23 Y24to57 Y58to115 Y116to230 Y231to1148')
for k,idx in rank.items():
    cuts=[0,23,57,115,230,len(y)]
    out.append(k+' '+' '.join(format(sum(y[i] for i in idx[a:b]),'f') for a,b in zip(cuts,cuts[1:])))
payload=('\n'.join(out)+'\n').encode('ascii')
Path('CT02.txt').write_bytes(payload)
print('Rows',len(control),'primary cells',len(groups),'bytes',len(payload),'sha256',hashlib.sha256(payload).hexdigest())
