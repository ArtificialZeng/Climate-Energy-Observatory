"""Separate time-based diagnostic. Exact observed plume dates only, with no imputation of feedback dates."""
import csv,io,hashlib,zipfile,sys
from collections import Counter,defaultdict
from datetime import date
from pathlib import Path
def generate(p):
    b=Path(p).read_bytes()
    assert hashlib.sha256(b).hexdigest()=='79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a'
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        def read(f):
            return csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_'+f+'.csv'),encoding='utf-8-sig'))
        info={a['source_id']:a for a in read('sources')if a['feedback']!='Not Applicable'}
        flag,events=defaultdict(set),defaultdict(set)
        for row in read('plumes'):
            k=row['source_id']
            if k not in info:continue
            d=date.fromisoformat(row['plume_date_utc'][:10])
            events[k].add(d)
            if row['notified']=='True':flag[k].add(d)
    assert set(flag)==set(events)==set(info)
    c=Counter()
    for k,r in info.items():
        ref=min(flag[k])
        if (date(2026,10,31)-ref).days<365:continue
        offsets={(d-ref).days for d in events[k]}
        bits=tuple(int(any(lo<=d<=hi for d in offsets)) for lo,hi in [(-180,-1),(1,30),(31,90),(91,180),(181,365)])
        c[(r['feedback'],int(r['emission_status']=='Potentially ceased'),int(r['persistency_category']=='absent'),*bits)]+=1
    f=io.StringIO();w=csv.writer(f,lineterminator='\n')
    w.writerow('feedback potential zero prior180 days1_30 days31_90 days91_180 days181_365 n'.split())
    for k,v in sorted(c.items()):w.writerow([*k,v])
    return f.getvalue()
if not __debug__:raise SystemExit('Enable assertions')
dest=Path('window_groups.csv')
if len(sys.argv)>1:
    text=generate(sys.argv[1])
    if '--write'in sys.argv:dest.write_text(text)
    assert text==dest.read_text()
with dest.open()as fp:c=list(csv.DictReader(fp))
for fb,expected in [('Yes',[207,130,135,68,83,72,56,69]),('No',[815,232,582,181,181,140,145,220])]:
    a=[r for r in c if r['feedback']==fb]
    n=sum(int(r['n'])for r in a)
    v=[sum(int(r['n'])*int(r[k])for r in a)for k in list(c[0])[1:-1]]
    print(fb,n,v,[round(t*100/n,2)for t in v])
    assert [n,*v]==expected
