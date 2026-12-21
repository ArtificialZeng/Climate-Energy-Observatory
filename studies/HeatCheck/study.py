"""Recount temperatures from the frozen annual aggregates (standard library)."""
import csv,json,sys
from pathlib import Path
from collections import defaultdict
from statistics import mean,median
base=Path(__file__).resolve().parent
def records(name):
 with (base/name).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
frame={r['station']:r for r in records('frame.csv')}
partial='--partial' in sys.argv
rows=records('counts.csv' if partial else 'annual.csv')
obs=defaultdict(lambda:defaultdict(dict))
for r in rows:
 k=r['station'];y=int(r['year']);p=int(r['pair'])
 assert k in frame and y not in obs[p][k]
 u=tuple(int(r[key])for key in ('days','month_min','hot25','hot28','hot30'))
 assert 365>=u[0]>=u[2]>=u[3]>=u[4]>=0
 obs[p][k][y]=u
if not partial:assert set(obs)=={0,1,2} and all(t.keys()==frame.keys() for t in obs.values())
for k,r in obs[0].items():
 assert len(r)==40 and r.keys()==obs[1][k].keys()==obs[2][k].keys()
 for y in r:
  assert all(a>=b>=c for a,b,c in zip(r[y],obs[1][k][y],obs[2][k][y]))
  if y<2001:
   for p in (1,2):assert obs[p][k][y][:2]==obs[p][k][y+25][:2]
def panel(th=25,pair=0,days=350,years=18):
 idx={25:2,28:3,30:4}[th]
 out=[]
 for k,t in obs[pair].items():
  ok={y:d for y,d in t.items()if d[0]>=days and d[1]>=27}
  old=sorted(y for y in ok if y<=2000);new=sorted(y for y in ok if y>=2006)
  if min(len(old),len(new))<years:continue
  def rate(ys):return mean(365*ok[y][idx]/ok[y][0] for y in ys)
  n=sum(ok[y][idx] for y in old)
  recent=sum(ok[y][idx] for y in new)
  a,b=rate(old),rate(new)
  winner=max(new,key=lambda y:ok[y][idx]);value=ok[winner][idx]
  missing=sum(365-t[y][0]for y in t if y<=2000)
  n_all=sum(t[y][idx]for y in t if y<=2000)
  out.append(dict(station=k,name=frame[k]['name'],old_years=len(old),new_years=len(new),old_valid_count=n,new_valid_count=recent,
     old_rate=round(a,6),new_rate=round(b,6),change=round(b-a,6),peak_year=winner,peak_count=value,old_all_observed=n_all,old_missing=missing,
     emerged=n==0 and b>=5,exceeds=value>=20 and value>n,exceeds_even_if_missing=value>=20 and value>n_all+missing,
     opposite=max(ok[y][idx]for y in old)>=20 and max(ok[y][idx]for y in old)>recent))
 return sorted(out,key=lambda r:(not r['exceeds_even_if_missing'],not r['exceeds'],-r['change'],r['station']))
def summary(probe):
 change=[r['change'] for r in probe]
 codes=defaultdict(list)
 for r in probe:codes[r['station'][:2]].append(r['change'])
 return dict(n=len(probe),codes=len(codes),increase=sum(c>0 for c in change),decrease=sum(c<0 for c in change),same=change.count(0),
  median=median(change) if change else None,mean=round(mean(change),4)if change else None,code_weighted=round(mean([mean(c) for c in codes.values()]),4)if codes else None,
  **{field:[r['station']for r in probe if r[field]]for field in ['emerged','exceeds','exceeds_even_if_missing','opposite']})
specs={'primary':{},'full_years':{'years':20},'strict':{'days':360,'years':20},'complete':{'days':365,'years':20},'paired':{'pair':1},'paired_source':{'pair':2},'28C':{'th':28},'30C':{'th':30}}
results={k:summary(panel(**spec))for k,spec in specs.items()}
for k,v in results.items():
 print(k,*[len(t) if isinstance(t,list) else t for t in v.values()])
print('primary exceeds',results['primary']['exceeds'])
def save(name,b):
 dest=base/name
 if '--build' in sys.argv:dest.write_bytes(b)
 assert dest.read_bytes()==b,name
if not partial:
 import io
 buf=io.StringIO(newline='')
 data=panel()
 w=csv.DictWriter(buf,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
 save('sites.csv',buf.getvalue().encode())
 save('results.json',(json.dumps(results,indent=2)+'\n').encode())
