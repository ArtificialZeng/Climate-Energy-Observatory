"""Extract station-year counts directly from the frozen GHCN-D by-station downloads."""
import csv, gzip, json, sys, hashlib, calendar
from collections import defaultdict,Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
base=Path(__file__).resolve().parent
thresholds=[250,280,300]
def extract(k):
 raw=gzip.decompress((base/'raw'/(k+'.csv.gz')).read_bytes())
 h=hashlib.sha256(raw).hexdigest()
 data=defaultdict(dict)
 conflicts=set()
 for row in raw.splitlines()[1:]:
  if b',TMIN,' not in row:continue
  station,day,variable,value,mflag,qflag,sflag,time=row.split(b',')
  assert station.decode()==k and variable==b'TMIN'
  y=int(day[:4]);d=int(day[4:])
  if y<1981 or y>2025 or 2001<=y<=2005 or d==229:continue
  if qflag.strip() or int(value)==-9999:continue
  t=(int(value),sflag.decode(),mflag.decode())
  if d in data[y] and data[y][d]!=t:
   conflicts.add((y,d))
  else:data[y][d]=t
 for y,d in conflicts:data[y].pop(d,None)
 def stats(y,dates,pair):
  vals=[data[y][d] for d in dates]
  months=Counter(d//100 for d in dates)
  for mm,count in months.items():assert count<=calendar.monthrange(2001,mm)[1]
  src=Counter(v[1] for v in vals)
  return [k,y,pair,len(dates),min(months[m] for m in range(1,13)),*[sum(v[0]>=th for v in vals) for th in thresholds],max([v[0] for v in vals],default=''),max(src,key=lambda k:(src[k],k)) if src else '',max(src.values(),default=0),len(src),sum(bool(v[2].strip()) for v in vals)]
 rows=[]
 for y in range(1981,2001):
  common=data[y].keys()&data[y+25].keys()
  stable={d for d in common if data[y][d][1] and data[y][d][1]==data[y+25][d][1]}
  for z in (y,y+25):
   for dates,pair in [(data[z],0),(common,1),(stable,2)]:rows.append(stats(z,dates,pair))
 return (k,h,len(conflicts),rows)
def main():
 with (base/'manifest.csv').open()as f:manifest={r['station']:r['sha256'] for r in csv.DictReader(f)if r['sha256']}
 with (base/'frame.csv').open()as f:keys=[r['station'] for r in csv.DictReader(f)]
 if '--partial' not in sys.argv:assert set(keys)==manifest.keys()
 cache=base/'cache';cache.mkdir(exist_ok=True)
 missing=[k for k in keys if k in manifest and not (cache/(k+'.json')).exists()]
 with ProcessPoolExecutor(max_workers=3)as pool:
  for k,h,n,rows in pool.map(extract,missing):
   assert h==manifest[k]
   (cache/(k+'.json')).write_text(json.dumps([h,n,rows]))
 count=0
 with (base/('counts.csv' if '--partial' in sys.argv else 'annual.csv')).open('w',newline='')as f:
  w=csv.writer(f);w.writerow(['station','year','pair','days','month_min','hot25','hot28','hot30','max_tenths_C','main_source','main_days','n_sources','flagged_measurements'])
  for k in keys:
   if k not in manifest:continue
   h,n,rows=json.loads((cache/(k+'.json')).read_text())
   assert h==manifest[k] and len(rows)==120
   w.writerows(rows)
   count+=n
 print(len(manifest),'station files validated.',count,'conflicting dates.')
if __name__=='__main__':main()
