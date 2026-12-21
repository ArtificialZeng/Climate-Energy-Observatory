"""Remove one calendar month at a time from December to November windows. Run from this folder with Python 3.10+."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict,Counter
import csv,statistics as st,calendar,bisect
if not __debug__:raise SystemExit("Run with assertions enabled.")
def rows(f):
 with open(f,newline='',encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
ice={}
for file in Path('monthly').glob('*.csv'):
 for y,m,s,h,e,a in list(csv.reader(open(file)))[1:]:
  ice[int(y),int(m),h.strip()]=float(e),float(a)
checks=[]
for shape in ['GLOBAL','N','S']:
 for j,field in enumerate(['extent','area']):
  ok=[]
  for drop in range(13):
   values={}
   for y in range(1979,2027):
    k=[(y-(m==12),m)for m in range(1,13)if m!=drop]
    half='NS'if shape=='GLOBAL'else shape
    if any(ice[q+(h,)][j]<0 for q in k for h in half):continue
    values[y]=sum(calendar.monthrange(*q)[1]*ice[q+(h,)][j]for q in k for h in half)/sum(calendar.monthrange(*q)[1]for q in k)
   ranks=sorted(values,key=values.get)
   flag=set(ranks[:4])=={2023,2024,2025,2026}
   if flag:ok.append(drop)
  print(shape,field,'passing omissions (0 for full window)',ok)
  checks.append(ok)
assert checks==[list(range(13)),list(range(13)),[],[],[1,3,4,12],[0,1,2,3,4,5,6,7,9,11,12]]
