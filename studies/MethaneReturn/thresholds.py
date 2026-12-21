"""Independent checks against committed public releases, separate from the assistant summaries."""
import csv,collections,calendar,re
from datetime import date,timedelta
from pathlib import Path
def read(name):
 with open(name,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))

rows=read('groups.csv')
for k in (1,2,3,5,10):
 for u,v in [('pre24','post25'),('pre25','post26')]:
  g=[r for r in rows if int(r[u])>=k]
  n=sum(int(r['sources'])for r in g)
  y=sum(int(r['sources'])for r in g if int(r[v]))
  print(k,u,v,n,y,round(100*y/n,2))
  if k==1:assert round(100*y/n,2)==(35.18 if u=='pre24'else 28.72)
