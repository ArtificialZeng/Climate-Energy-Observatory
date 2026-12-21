"""Ember 2025 electricity growth comparison across 2026 releases. Python 3.10+, no packages."""
import csv, hashlib, io, json, sqlite3, sys, urllib.request
from decimal import Decimal
from pathlib import Path
base=Path(__file__).resolve().parent
specs=[
 ('April','archive/report.csv','https://ember-energy.org/app/uploads/2026/04/Global-Electricity-Review-2026-%E2%80%93-Report-dataset.csv','3e6f5793d8fd7aca3b1f444c1cc1e86d6fa125f47af281dace001e3ce6e0b84f'),
 ('December','release.csv','https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv','130295933e12e7918c64a998b71aef07e7c139d470b1c0f520a937a1767b3f81')]
fields=['Wind and solar','Demand','Total generation']
def output_csv(data):
 f=io.StringIO(newline='')
 csv.writer(f,lineterminator='\n').writerows(data)
 return f.getvalue().encode()
def verify(name,b):
 dest=base/name
 if '--build' in sys.argv:dest.write_bytes(b)
 assert b==dest.read_bytes(),name
def fetch(url):
 import shutil,subprocess
 if shutil.which('curl'):
  return subprocess.check_output(['curl','--fail','--location','--silent','--show-error','--retry','2','--max-time','120',url])
 return urllib.request.urlopen(url,timeout=120).read()
def extract():
 rows=[['release','source_row','ISO','name','year','series','TWh']]
 for ver,local,url,h in specs:
  raw=fetch(url) if '--fetch' in sys.argv else (base/local).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==h,'The download changed. Review as a separate release.'
  for i,r in enumerate(csv.DictReader(io.TextIOWrapper(io.BytesIO(raw),encoding='cp1252' if ver=='April' else 'utf-8-sig',newline='')),2):
   if r['Year'] not in ('2024','2025'):continue
   if r['Area']!='World' and r['Area type']!=('Country' if ver=='April' else 'Country or economy'):continue
   if ver=='April':
    if r['Unit']!='TWh':continue
    iso,k,v=r['Country code'],r['Variable'],r['Value']
   else:iso,k,v=r['ISO 3 code'],r['Electricity source'],r['Generation (TWh)']
   if k not in fields or not v:continue
   if r['Area']=='World':iso='WORLD'
   assert iso,r
   rows.append([ver,i,iso,r['Area'],r['Year'],k,v])
 verify('vintages.csv',output_csv(rows))
if '--build' in sys.argv or '--fetch' in sys.argv:extract()
with (base/'vintages.csv').open(encoding='utf8',newline='') as f:rows=list(csv.reader(f))[1:]
codes,names,d={}, {}, {}
for ver,i,iso,name,y,k,val in rows:
 codes.setdefault(ver,set()).add(iso)
 names[ver,iso]=name
 z=Decimal(val)*1000
 assert z==int(z) and (ver,iso,y,k) not in d
 d[ver,iso,y,k]=int(z)
def changes(ver):
 out={}
 for iso in codes[ver]:
  if all((ver,iso,y,k) in d for y in ('2024','2025') for k in fields):
   a,b,c=[d[ver,iso,'2025',k]-d[ver,iso,'2024',k] for k in fields]
   out[iso]=(a,b,c,a-b,a-c)
 return out
a,b=map(changes,['April','December'])
common=(a.keys() & b.keys())-{'WORLD'}
old=a.keys()-b.keys()
new=b.keys()-a.keys()
def total(data,ids):return tuple(sum(data[k][i]for k in ids) for i in range(5))
def minus(x,y):return tuple(u-v for u,v in zip(x,y))
def panel(data):return total(data,data.keys()-{'WORLD'})
def residual(data):return minus(data['WORLD'],panel(data))
g=minus(b['WORLD'],a['WORLD'])
change={k:minus(b[k],a[k])for k in common}
terms={'common':total(change,common),'enter':total(b,new),'leave':minus([0]*5,total(a,old)),'residual':minus(residual(b),residual(a))}
assert g==total(terms,terms)
print(len(a)-1,len(b)-1,len(common),len(new),len(old),sorted(new),sorted(old))
print('world',a['WORLD'],b['WORLD'],g,'terms',terms)
print('residual',residual(a),residual(b))
pos={k for k in b if k!='WORLD' and b[k][1]>0}
print('demand growth',len(pos),total(b,pos))
for idx in (3,4):
 ranks=sorted(common,key=lambda k:change[k][idx])
 print('extremes',idx,[(k,change[k]) for k in ranks[:4]+ranks[-4:]])
print('countries without a balanced pair', {ver:len(codes[ver]-data.keys())for ver,data in [('April',a),('December',b)]})
# Independent release-by-release comparison with SQL aggregation over long records.
db=sqlite3.connect(':memory:')
db.execute('create table raw(v text,i text,iso text,n text,y int,k text,z real,primary key(v,iso,y,k))')
db.executemany('insert into raw values(?,?,?,?,?,?,?)',rows)
sql="""with paired as (
select v,iso,k,round((max(case when y=2025 then z end)-max(case when y=2024 then z end))*1000) as diff
from raw group by v,iso,k having count(*)=2)
select v,iso,max(case when k='Wind and solar' then diff end) as j,
max(case when k='Demand' then diff end) as demand,
max(case when k='Total generation' then diff end) as gen
from paired group by v,iso having count(*)=3"""
ind={(v,k):(j,x,y,j-x,j-y) for v,k,j,x,y in db.execute(sql)}
assert ind=={(v,k):vals for v,t in [('April',a),('December',b)] for k,vals in t.items()}
assert (len(common),len(old),len(new))==(90,1,5)
assert a['WORLD']==(840530,849140,849140,-8610,-8610)
assert b['WORLD']==(866222,863758,863758,2464,2464)
assert [i[3] for i in terms.values()]==[23235,-26419,-500,14758]
assert len(pos)==67 and total(b,pos)[3]==-83629
assert change['CHN'][3]==15186 and change['JPN'][3]==11125
assert change['VNM'][3]==-12470 and change['BRA'][3]==-8403
dims=['wind_solar','demand','generation','gap_demand','gap_generation']
matrix=[['ISO','economy','sample']+[f'{v}_{k}_GWh' for v in ['April','December','signed_term'] for k in dims]]
for iso in sorted(common|old|new):
 name=names.get(('December',iso),names.get(('April',iso)))
 if iso in common:kind,term='common',change[iso]
 elif iso in new:kind,term='enter',b[iso]
 else:kind,term='leave',minus([0]*5,a[iso])
 matrix.append([iso,name,kind,*a.get(iso,['']*5),*b.get(iso,['']*5),*term])
verify('bridge.csv',output_csv(matrix))
out={'order_GWh':dims,'April':a['WORLD'],'December':b['WORLD'],'April_residual':residual(a),'December_residual':residual(b),'shift':g,'terms':terms,'common_n':len(common),'entrants':sorted(new),'leavers':sorted(old),'December_demand_growth_only':total(b,pos),'reversal_if_term_held_back':{dims[ix]:sorted(k for k in common if change[k][ix]>b['WORLD'][ix])for ix in [3,4]}}
verify('revisions.json',(json.dumps(out,indent=2)+'\n').encode())
print(out['reversal_if_term_held_back'])

# External benchmark, kept separate from Ember demand.
iea_url='https://www.iea.org/data-and-statistics/charts/annual-change-in-global-electricity-generation-by-source-2024-2025'
if '--build' in sys.argv or '--fetch' in sys.argv:
 import re,html
 page=fetch(iea_url) if '--fetch' in sys.argv else (base/'archive/chart.html').read_bytes()
 payload=html.unescape(re.search(r'data-chart-csv="(;2024;2025[^"]*)"',page.decode()).group(1))
 verify('iea.csv',output_csv(list(csv.reader(io.StringIO(payload),delimiter=';'))))
with (base/'iea.csv').open(newline='',encoding='utf8')as f:
 reader=csv.reader(f)
 assert next(reader)==['','2024','2025']
 energy={k:Decimal(new) for k,prior,new in reader}
assert len(energy)==8
pv_wind=energy['Solar PV']+energy['Wind']
overall=sum(energy.values())
assert (pv_wind,overall,pv_wind-overall)==tuple(map(Decimal,('799.1','872.1','-73.0')))
print('IEA 2025 wind + solar PV vs eight categories (TWh):',pv_wind,overall,pv_wind-overall)
