"""Daily sensitivity checks for the historical record and missing maps. NumPy."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict
import numpy as np
import csv,gzip,sys,io
if not __debug__:raise SystemExit('Enable assertions')
def read(f):
    with open(f+'.csv',newline='')as fp:return list(csv.DictReader(fp))
def output(f,rows):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    if '--write'in sys.argv:Path(f+'.csv').write_text(text.getvalue())
    assert Path(f+'.csv').read_text()==text.getvalue()
frame=read('frame')
dates=Path('day_dates.txt').read_text().splitlines()
raw=np.frombuffer(gzip.decompress(Path('day_centi.bin.gz').read_bytes()),dtype='<i2').reshape(len(dates),len(frame))
assert len(dates)==8395
ref=np.array([int(r['refs'])>0 for r in frame])&(raw.min(0)>=0)
D=raw[:,ref]
lat=np.array([float(r['lat'])for r in frame])[ref]
years=np.array([int(d[:4])+(d[5:7]>='07') for d in dates])
counts=np.stack([(D[years==y]>=800).sum(0)for y in range(2004,2027)])
peak=np.stack([D[years==y].max(0)for y in range(2004,2027)])
assert np.array_equal(peak.T,np.array([[int(r[str(y)])for y in range(2004,2027)]for r in read('peak_centi')if int(r['refs'])]))
prev=counts[:20].sum(0)
now=counts[20:].sum(0)
print('Recent more, prior nonzero, zero',np.sum(now>prev),np.sum((now>prev)&(prev>0)),np.sum((now>prev)&(prev==0)))
# All six absent dates belong to the recent period. Impose the rolling-sum
# assumption on each missing day, brute force all pairs of observed days.
daily={date.fromisoformat(d):D[i].astype(int)for i,d in enumerate(dates)}
extras=now.copy();holes=[]
for n in range(8401):
    t=date(2003,7,1)+timedelta(days=n)
    if t in daily:continue
    assert t>=date(2023,7,1)
    upper=np.full(len(prev),50000)
    for left in range(1,84):
        before=daily.get(t-timedelta(days=left))
        if before is None:continue
        for right in range(1,85-left):
            after=daily.get(t+timedelta(days=right))
            if after is not None:upper=np.minimum(upper,before+after+4)
    extras+=(upper>=800)
    holes.append(dict(date=t.isoformat(),upper_centi=int(upper.max()),can_hit=int((upper>=800).sum()),possible_first_in_three=int(((upper>=800)&(now==0)).sum())))
assert len(holes)==6
output('gap_checks',holes)
print('Including every possible additional day under rolling-sum assumptions',int((extras>prev).sum()),holes)
groups=[]
for lim in (400,600,800):
    for label,mask in [('below',peak[:20].max(0)<lim),('reached',peak[:20].max(0)>=lim)]:
        for hit in (800,1200):
            present=(peak[20:]>=hit)&mask
            groups.append(dict(earlier_rule=label,earlier_threshold=lim//100,later_threshold=hit//100,eligible=int(mask.sum()),crossed=int(present.any(0).sum()),first_2024=int(present[0].sum()),first_2025=int((present[1]&~present[0]).sum()),first_2026=int((present[2]&~present[0]&~present[1]).sum())))
output('history_groups',groups)
def N(x):return int(np.sum(x))
history=[];rank=[]
band=np.floor(lat)
for i in range(10,23):
    hit=peak[i]>=800
    old=[N(hit&(peak[i-w:i].max(0)>=800)) for w in [1,2,3,5,10]]
    history.append(dict(through=i+2004,reached=N(hit),**dict(zip(['last1','last2','last3','last5','last10'],old)),three_straight=N(hit&(peak[i-1]>=800)&(peak[i-2]>=800))))
    for w in (1,3,5,i):
        for measure,x in [('peak',peak[i-w:i].max(0)),('days',counts[i-w:i].sum(0))]:
            cut=np.sort(x)[-((len(x)+4)//5)]
            keep=x>=cut
            expected=sum(N(hit&(band==b))*N(keep&(band==b))/N(band==b) for b in set(band))
            rank.append(dict(through=i+2004,back=w,metric=measure,cut=int(cut),n=N(keep),hits=N(hit),captured=N(keep&hit),expected_band_matched=round(expected,3),expected_uniform=round(N(hit)*N(keep)/len(x),3)))
output('repeat_history',history)
output('lookback',rank)
print('last three years',history[-3:])
