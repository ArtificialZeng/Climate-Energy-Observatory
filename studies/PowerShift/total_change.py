"""Compare generation, implied intensity and total electricity emissions across 40 months. Run from this folder with Python 3.10+."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict,Counter
import csv,statistics as st,calendar,bisect
if not __debug__:raise SystemExit("Run with assertions enabled.")
def rows(f):
 with open(f,newline='',encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
path=''
x={r['Date']:(float(r['Generation (TWh)']),float(r['Emissions (MtCO2e)']))for r in rows(path+'monthly_scope.csv')if r['Area']=='World' and r['Electricity source']=='Total generation'}
z=defaultdict(list)
for r in rows(path+'panel.csv'):z[r['month']].append((float(r['TWh']),float(r['MtCO2e'])))
y={k:tuple(sum(a)for a in zip(*v))for k,v in z.items()}
for data,count in [(x,27),(y,22)]:
 a=sorted(data)[-52:]
 def changes(t,u,adjust=False):
  g0,e0=data[t];g1,e1=data[u]
  intensity=e1/g1<e0/g0
  days=lambda k:calendar.monthrange(int(k[:4]),int(k[5:7]))[1]if adjust else 1
  return (intensity,e1/days(u)>e0/days(t),g1/days(u)>g0/days(t))
 for adj in (False,True):
  assert len(a)==52 and a[12][:7]=='2023-07' and a[-1][:7]=='2026-10'
  c=Counter(changes(t,u,adj)for t,u in zip(a,a[12:]))
  print('World' if data is x else 'Panel of 51', 'per day' if adj else 'raw totals', c)
  n=count+int(adj and data is x)
  assert c==Counter({(True,True,True):n,(True,False,True):40-n})
