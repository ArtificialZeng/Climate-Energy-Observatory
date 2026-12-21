"""Independent checks of Ember annual and monthly data, plus fixed-window sensitivities."""
import csv,hashlib,json,sys,collections,urllib.request,io,sqlite3
from pathlib import Path
from decimal import Decimal
root=Path(__file__).resolve().parent
src='https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_'
digests={'yearly':'130295933e12e7918c64a998b71aef07e7c139d470b1c0f520a937a1767b3f81',
'monthly':'bd3648ef53097f5eb0c0a1e69856826de994c9717ae35d233e24b37ab3115685'}
fields=['Wind','Solar','Wind and solar','Demand','Total generation','Clean','Fossil']
def scaled(v):
 u=Decimal(v)*1000
 assert u==int(u)
 return int(u)
def reduce_source(raw,period):
 if hashlib.sha256(raw).hexdigest()!=digests[period]:
  sys.exit('Release changed. Do not mix releases. Use the archived extracts for the frozen calculation.')
 out=[]
 for i,r in enumerate(csv.DictReader(io.TextIOWrapper(io.BytesIO(raw),encoding='utf-8-sig',newline='')),2):
  date=r.get('Year',r.get('Date'))[:7]
  if r['Area']!='World' and not (period=='yearly' and r['Area type']=='Country or economy' and date in ('2024','2025')):continue
  if r['Electricity source'] not in fields or not r['Generation (TWh)']:continue
  out.append([str(i),r['Area'],date,r['Electricity source'],r['Generation (TWh)'],r['Generation YoY change (TWh)']])
 return out
def source(period):
 dest=root/(period+'_extract.csv')
 if '--build' in sys.argv:
  raw=(root/('release.csv' if period=='yearly' else 'monthly.csv')).read_bytes()
  with dest.open('w',encoding='utf8',newline='')as f:
   w=csv.writer(f);w.writerow(['row_in_source','area','period','series','TWh','published_YoY_TWh']);w.writerows(reduce_source(raw,period))
 with dest.open(encoding='utf8',newline='')as f:rows=list(csv.reader(f))[1:]
 if '--fetch' in sys.argv:
  raw=urllib.request.urlopen(src+period+'_global.csv',timeout=120).read()
  assert rows==reduce_source(raw,period)
 lookup={(k,d,s):scaled(v) for _,k,d,s,v,dy in rows}
 assert len(lookup)==len(rows)
 return lookup,rows
def analyze():
 a,annual=source('yearly')
 m,monthly=source('monthly')
 def year(y,k,area='World'):return a[area,str(y),k]
 assert all(year(y,'Total generation')==year(y,'Demand') for y in range(2000,2026))
 ys=[]
 for y in range(2001,2026):
  wind,solar,joint,demand,total,clean,fossil=[year(y,k)-year(y-1,k)for k in fields]
  assert abs(wind+solar-joint)<=3 and total==demand and abs(clean+fossil-total)<=3
  ys.append([y,wind,solar,joint,demand,joint-demand,clean,fossil])
 assert [y for y,_,_,_,d,g,*rest in ys if d>0 and g>=0]==[2025]
 assert [y for y,_,_,_,d,g,*rest in ys if d<=0]==[2009,2020]
 assert ys[-1][1:6]==[196555,669667,866222,863758,2464]
 for _,r,y,k,v,dy in annual:
  if r=='World' and y=='2025' and k in fields:
   assert abs(scaled(dy)-(year(2025,k)-year(2024,k)))<=1
 def covers(y,k):return {a1 for a1,z,j in a if z==str(y) and k==j and a1!='World'}
 fixed=set.intersection(*(covers(y,k) for y in [2024,2025] for k in fields[2:5]))
 assert len(fixed)==95
 delta=lambda place,k:year(2025,k,place)-year(2024,k,place)
 p=[[name,delta(name,'Wind and solar'),delta(name,'Demand'),delta(name,'Total generation')] for name in sorted(fixed)]
 num=sum(i[2]>0 for i in p)
 hit=sum(i[2]>0 and i[1]>i[2] for i in p)
 eq=sum(i[2]>0 and i[1]==i[2] for i in p)
 assert (hit,num)==(24,67)
 totals=[sum(r[i]for r in p) for i in (1,2,3)]
 assert totals==[854397,844681,829357]
 dates=sorted({z for k,z,s in m if k=='World'})
 assert dates[-1]=='2026-10'
 def block(y,months):
  return [sum(m['World',f'{y}-{i:02}',k]-m['World',f'{y-1}-{i:02}',k]for i in months)for k in fields]
 def packed(v):
  assert abs(v[0]+v[1]-v[2])<=15 and v[3]==v[4]
  return [v[2],v[3],v[2]-v[3],v[5],v[6]]
 rolling=[]
 for i in range(11):
  now=block(2026,range(1,i+1));before=block(2025,range(i+1,13))
  rolling.append([('2026-%02d'%i) if i else '2025-12',*packed([x+y for x,y in zip(now,before)])])
 ytd=packed(block(2026,range(1,11)))
 assert rolling[0][1:4]==[867724,864907,2817] and ytd[:3]==[638679,799076,-160397]
 assert all(r[3]<0 for r in rolling[2:]) and rolling[1][3]>0
 db=sqlite3.connect(':memory:')
 db.execute('create table raw(period, series, amount real)')
 for rows in [annual,monthly]:
  db.execute('delete from raw')
  db.executemany('insert into raw values(?,?,?)',[(d[:4],k,v) for _,r,d,k,v,_ in rows if r=='World'])
  res=db.execute("""select round(sum((case when period='2025' then 1 else -1 end)*(case when series='Demand' then -amount else amount end))*1000) from raw where period in ('2024','2025') and series in ('Solar','Wind','Demand')""").fetchone()[0]
  assert abs(res-(2464 if rows is annual else 2817))<=10
 return dict(years=ys,rolling=rolling,jan_oct_2026=ytd,sample_totals=totals,places=len(p),growing=num,ahead=hit,equal=eq,geo_shift=sum(u-v>2464 for _,u,v,_ in p))
if __name__=='__main__':
 if not __debug__:sys.exit('Use Python without -O')
 if '--build' not in sys.argv:
  for line in (root/'SHA256SUMS').read_text().splitlines():
   h,k=line.split('  ',1);assert hashlib.sha256((root/k).read_bytes()).hexdigest()==h,k
 result=analyze()
 path=root/'results.json'
 if '--build' in sys.argv:path.write_text(json.dumps(result,indent=2))
 else:assert json.loads(path.read_text())==result
 print('GWh. 2025 year, wind, solar, wind + solar, demand, balance, clean, fossil:',result['years'][-1])
 print('Monthly sums for 2025 and 2026 YTD:',result['rolling'][0],result['jan_oct_2026'])
 print('Fixed panel totals (wind + solar, demand, generation):',result['sample_totals'],result['equal'])
