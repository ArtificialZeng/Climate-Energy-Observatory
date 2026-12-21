"""Bound changes in 20-year hot-day counts using all 7,300 calendar days per period.
Every unobserved day may or may not meet the threshold. Discarded observations
also count as unknown under stricter pairing rules. Keep the original panel fixed.
"""
from collections import defaultdict,Counter
from decimal import Decimal
import csv
def read(f):
 with open(f)as fp:yield from csv.DictReader(fp)
if not __debug__:raise SystemExit("Run without -O")
sites=set(r['station']for r in read('sites.csv'))
assert len(sites)==121
agg=defaultdict(Counter)
for r in read('annual.csv'):
 j=r['station'];y=int(r['year'])
 if j not in sites or 2000<y<2006:continue
 assert 1981<=y<=2025
 agg[j,int(r['pair']),y>=2006].update({k:int(r[k])for k in ('days','hot25','hot28','hot30')})
results=[]
for pair in (0,1,2):
    for var in ('hot25','hot28','hot30'):
        c=Counter()
        for j in sites:
            a,b=[agg[j,pair,k]for k in (False,True)]
            assert max(a['days'],b['days'])<=7300
            lo=b[var]-a[var]-(7300-a['days'])
            hi=b[var]-a[var]+(7300-b['days'])
            c['higher' if lo>0 else 'lower' if hi<0 else 'equal' if lo==hi==0 else 'unresolved']+=1
        assert sum(c.values())==121
        results.append([pair,var,c['higher'],c['lower'],c['equal'],c['unresolved']])
assert [r[2:4]for r in results]==[[63,2],[28,2],[7,0],[59,2],[21,1],[5,0],[15,2],[3,1],[1,0]]
print('All station contrasts verified',results)

with open('missing_days.csv',newline='')as fp:
    assert list(csv.reader(fp))==[['pair', 'threshold', 'higher', 'lower', 'equal', 'unresolved']]+[list(map(str,r)) for r in results]
