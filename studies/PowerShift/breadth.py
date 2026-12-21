"""Compare a fixed panel with the official world series. Pass the original Ember monthly release to rebuild the panel."""
import csv,sys,hashlib,statistics
from pathlib import Path
from collections import defaultdict
periods=sorted({r['Date']for r in csv.DictReader(open('monthly_scope.csv'))if r['Area']=='World'})[-52:]
def select(path):
 rows=defaultdict(dict)
 for r in csv.DictReader(open(path)):
  if r['Date']not in periods or r['Electricity source']!='Total generation':continue
  c=r['ISO 3 code']
  if not c or r['Area type']!='Country or economy':continue
  v=[r[k]for k in ('Generation (TWh)','Emissions (MtCO2e)','Emissions intensity (gCO2e/kWh)')]
  if all(v)and float(v[0])>0:rows[c][r['Date']]=v
 return [[c,k,*rows[c][k]]for c in sorted(rows)if len(rows[c])==52 for k in periods]
if '--extract' in sys.argv:
 with open('panel.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['iso','month','TWh','MtCO2e','gCO2e_per_kWh']);w.writerows(select(sys.argv[1]))
rows=list(csv.reader(open('panel.csv')))[1:]
if len(sys.argv)>1:assert rows==select(sys.argv[1])
a={(r[0],r[1]):list(map(float,r[2:]))for r in rows}
C=sorted({k for k,m in a})
assert len(C)==51 and len(a)==51*52
for skip in ([],['CHN'],['USA'],['CHN','USA']):
 def measures(m):
  x=[a[c,m]for c in C if c not in skip]
  return (1000*sum(t[1]for t in x)/sum(t[0]for t in x),statistics.mean(t[2]for t in x))
 result=[sum(measures(m)[j]<measures(b)[j]for m,b in zip(periods[12:],periods))for j in (0,1)]
 print('Exclusions',skip,'months lower by generation weight and equal weight',result)
 if not skip:assert result==[40,30]
