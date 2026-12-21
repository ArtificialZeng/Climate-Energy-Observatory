"""Historical fixed station daily sequence check from frozen GHCN-D files."""
from pathlib import Path
import csv,gzip,datetime,collections,hashlib,concurrent.futures,os,sys
base=Path(__file__).resolve().parent
os.chdir(base)
def load(f):
 with open(f,newline='')as fp:return list(csv.DictReader(fp))
calendar={int((datetime.date(2001,1,1)+datetime.timedelta(days=i)).strftime('%m%d')):i for i in range(365)}
def inspect_station(row):
 k=row['station'];b=gzip.decompress(Path('raw',k+'.csv.gz').read_bytes())
 assert hashlib.sha256(b).hexdigest()==row['sha256']
 years=collections.defaultdict(dict);seen=set()
 for l in b.splitlines()[1:]:
  if b',TMIN,'not in l:continue
  station,date,ele,val,m,q,s,clock=l.split(b',')
  yr=int(date[:4]);md=int(date[4:])
  if not(1981<=yr<=2000 or 2006<=yr<=2025)or q.strip()or int(val)==-9999 or md==229:continue
  if md in years[yr]and years[yr][md]!=(int(val),s,m):seen.add((yr,md))
  years[yr][md]=(int(val),s,m)
 for y,d in seen:del years[y][d]
 out=[]
 for yr in range(1981,2001):
  a,b=years[yr],years[yr+25];common=a.keys()&b.keys()
  for p,match in enumerate([None,common,{i for i in common if a[i][1] and a[i][1]==b[i][1]}]):
   for y in (yr,yr+25):
    vals=years[y];dates=sorted(vals if match is None else match)
    days=len(dates);c=collections.Counter(d//100 for d in dates)
    if days<350 or len(c)<12 or min(c.values())<27:continue
    record=[k,p,y,days]
    for limit in [250,280]:
     mask=bytearray(b'0'*365)
     for d in dates:
      if vals[d][0]>=limit:mask[calendar[d]]=49
     record.append(max(map(len,mask.split(b'0'))))
    out.append(record)
 return out
if __name__=='__main__':
 if '--scan'in sys.argv:
  rec=load('manifest.csv');assert len(rec)==705
  with concurrent.futures.ProcessPoolExecutor(4)as pool, open('streaks.csv','w',newline='')as f:
   w=csv.writer(f);w.writerow(['station','match','year','days','long25','long28'])
   for rows in pool.map(inspect_station,rec):w.writerows(rows)
 rec=load('streaks.csv')
 for flag in [0,1,2]:
  for temp in [25,28]:
   for threshold in [3,7,14]:
    group=collections.defaultdict(lambda:[[],[]])
    for row in rec:
     if int(row['match'])!=flag:continue
     group[row['station']][int(row['year'])>2000].append(int(row['long'+str(temp)])>=threshold)
    x={k:(sum(a),sum(b))for k,(a,b) in group.items()if min(len(a),len(b))>=18}
    if not flag:assert x.keys()=={r['station']for r in load('sites.csv')}
    print(flag,temp,threshold,len(x),sum(not a for a,b in x.values()),sum(not a and b>0 for a,b in x.values()),sum(not a and b>=5 for a,b in x.values()),sum(a>0 and not b for a,b in x.values()))
