"""Independent checks against committed public releases, separate from the assistant summaries."""
import csv,collections,calendar,re
from datetime import date,timedelta
from pathlib import Path
def read(name):
 with open(name,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def energy():
 monthly={}
 for t in read('monthly_scope.csv'):
  if t['Area']not in ('World','China'):continue
  k=t['Date'][:7]
  monthly[k,t['Area'],t['Electricity source']]=float(t['Generation (TWh)'] or 'nan'),float(t['Emissions (MtCO2e)'] or 'nan')
 times=sorted({k[0] for k in monthly if k[1]=='World'});assert len(times)==94
 for s,i in [('Fossil',0),('Total generation',0),('Total generation',1)]:
  print(s,i,max((monthly[m,'World',s][i],m)for m in times))
 assert max((monthly[m,'World','Fossil'][0],m)for m in times)==(1702.212,'2026-08')
 assert max((monthly[m,'World','Total generation'][1],m)for m in times)==(1401.808,'2026-08')
 z=[]
 for end in range(24,len(times)+1):
  for energy in ['Wind and solar','Coal']:
   dd=[]
   for dates in [times[end-24:end-12],times[end-12:end]]:
    n=sum(calendar.monthrange(*map(int,m.split('-')))[1] for m in dates)
    w,c=[sum(monthly[m,r,energy][0]for m in dates)for r in ('World','China')]
    dd.append((c,w-c,c/n,(w-c)/n))
   vals=[round(y-x,6) for x,y in zip(*dd)]
   z.append((times[end-1],energy,*vals))
 v=[e for e in z if e[1]=='Wind and solar']
 print('rolling same direction',len(v),sum(min(e[2:])>0 for e in v),min(e[2] for e in v),min(e[3]for e in v))
 print([r[:4]for r in z if r[1]=='Coal' and r[0]in ('2023-12','2025-12','2026-10')])
 with open('rolling_check.csv','w')as f:
  w=csv.writer(f);w.writerow(['end','series','china','rest','china_daily','rest_daily']);w.writerows(z)

energy()
a={r['Date'][:7]:r for r in read('monthly_scope.csv')if r['Area']=='World' and r['Electricity source']=='Total generation'}
def v(k,n):return float(a[k][n])
m=sorted(a)
for k,j in zip(m[-40:],m[-52:-12]):
 assert v(k,'Emissions intensity (gCO2e/kWh)')<v(j,'Emissions intensity (gCO2e/kWh)')
assert v(m[-41],'Emissions intensity (gCO2e/kWh)')>=v(m[-53],'Emissions intensity (gCO2e/kWh)')
assert sum(v(k,'Emissions (MtCO2e)')>v(j,'Emissions (MtCO2e)') for k,j in zip(m[-10:],m[-22:-12]))==7
print('40 year-on-year intensity declines through October 2026. Total emissions rose in 7 of the last 10 months.')
