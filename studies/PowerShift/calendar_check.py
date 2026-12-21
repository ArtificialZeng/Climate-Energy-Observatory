"""Compare calendar totals and time-normalized rates. GWh or ktCO2e inputs."""
from pathlib import Path
import csv,json,hashlib,io,sys,subprocess,calendar
from decimal import Decimal
import itertools
from revisions import specs,fetch
base=Path(__file__).resolve().parent
def pack(k,b):
 p=base/k
 if '--build' in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b
if '--build' in sys.argv or '--fetch' in sys.argv:
 out=io.StringIO(newline='');w=csv.writer(out,lineterminator='\n');w.writerow(['release','row','period','series','unit','value'])
 for rel,f,url,h in specs+[('Monthly','monthly.csv','https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv','bd3648ef53097f5eb0c0a1e69856826de994c9717ae35d233e24b37ab3115685')]:
  raw=fetch(url)if '--fetch'in sys.argv else (base/f).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==h
  for i,r in enumerate(csv.DictReader(io.TextIOWrapper(io.BytesIO(raw),encoding='cp1252'if rel=='April'else'utf-8-sig',newline='')),2):
   if r['Area']!='World':continue
   date=r.get('Year',r.get('Date'))[:7]
   k=r.get('Variable',r.get('Electricity source'))
   if rel!='December' and date[:4] not in ('2024','2025'):continue
   if k in ('Demand','Fossil','Wind and solar')and r.get('Unit','TWh')=='TWh':
    w.writerow([rel,i,date,k,'TWh',r.get('Value',r.get('Generation (TWh)'))])
   if rel=='April' and k in ('Clean','Fossil') and r['Unit']=='MtCO2e':w.writerow([rel,i,date,k+' emissions','MtCO2e',r['Value']])
   if rel!='April' and k=='Total generation':w.writerow([rel,i,date,'Power emissions','MtCO2e',r['Emissions (MtCO2e)']])
 pack('calendar_levels.csv',out.getvalue().encode())
d={}
with (base/'calendar_levels.csv').open()as f:
 for r in csv.DictReader(f):
  k=r['release'],r['period'],r['series']
  assert k not in d
  d[k]=Decimal(r['value'])
def levels(ver,date):
 def get(k):return d[ver,date,k]
 return (get('Wind and solar'),get('Demand'),get('Fossil'),get('Clean emissions')+get('Fossil emissions') if ver=='April'else get('Power emissions'))
def month(y):return tuple(sum(x) for x in zip(*(levels('Monthly',f'{y}-{m:02d}')for m in range(1,13))))
def summary(a,b,factor=1,sub=None):
 if sub is None:sub=[0]*4
 w,q,f,e=[y-x*factor+s for x,y,s in zip(a,b,sub)]
 return [float(round(i,6))for i in (w,q,w-q,f,e)]
res={}
for release in ['April','December','Monthly']:
 a,b=[month(y) if release=='Monthly' else levels(release,str(y))for y in [2024,2025]]
 res[release]={'totals':summary(a,b),'equal_365':summary(a,b,Decimal(365)/366)}
 if release=='Monthly':
  res[release]['february']=summary(a,b,sub=[v/29 for v in levels('Monthly','2024-02')])
 print(release,res[release])
yearly={}
for y in range(2001,2026):
 a,b=levels('December',str(y-1)),levels('December',str(y))
 raw=summary(a,b)
 norm=summary(a,b,Decimal(365+calendar.isleap(y))/(365+calendar.isleap(y-1)))
 yearly[y]=[raw,norm]
res['years']=yearly
res['positive_demand_with_nonnegative_gap']=[y for y,(raw,norm) in yearly.items()if norm[1]>0 and norm[2]>=0]
print('years',res['positive_demand_with_nonnegative_gap'])
pack('calendar_results.json',(json.dumps(res,indent=2)+'\n').encode())
