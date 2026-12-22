"""Test the intersection directly with two monthly streams and a calendar index."""
import csv,gzip
from collections import defaultdict,Counter
from itertools import groupby
from ingest import out
def read(f):return list(csv.DictReader(f))
with gzip.open('history.csv.gz','rt')as f:rows=read(f)
rows.extend(r for r in read(open('bulletins.csv')) if r['year']=='2026')
v=defaultdict(dict);flags=defaultdict(set)
for r in rows:
 k=r['code']
 if k not in ['HN','KR']:continue
 t=int(r['year'])*12+int(r['month'])-1
 assert t not in v[k]
 v[k][t]=int(r['mm'])
 if int(r.get('starred',r.get('missingHours'))):flags[k].add(t)
label=lambda t:f'{t//12}-{1+t%12:02d}'
tests=[]
for start,end in [(1961*12,1991*12),(1964*12,1994*12),(1977*12+6,1991*12)]:
 for method,inc in [('calendar',0),('calendar',20),('absolute',0),('exclude_flagged',0)]:
  high={(k,m):max(h for t,h in d.items()if start<=t<end and (method=='absolute' or m==t%12)) for m in range(12)for k,d in v.items()}
  common=[t for t in range(end,2026*12+11) if all(t in v[k] and v[k][t]>high[k,t%12]+inc and (method!='exclude_flagged' or t not in flags[k])for k in ['KR','HN'])]
  spans=[list(x for _,x in g) for _,g in groupby(enumerate(common),lambda p:p[1]-p[0])]
  best=max(spans,key=len,default=[])
  tail=len(spans[-1])if spans and spans[-1][-1]==2026*12+10 else 0
  tests.append([label(start),label(end-1),method,inc,sum(t>=1994*12+11 for t in common),len(best),label(best[0])if best else '',label(best[-1])if best else '',tail])
assert tests[0][4:]==[384,384,'1994-12','2026-11',384]
out('paired','from to rule extra_mm hits_since_1994_12 longest_after_baseline start end through_2026_11',tests)
