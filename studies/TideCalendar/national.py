"""Recreate both Japanese rankings from the archived valid monthly observations."""
from scan import rows,runs,header,out
import collections,gzip,csv
def rank():
 names={r['code']:r['name']for r in rows('japan')}
 with gzip.open('history.csv.gz','rt') as f:
  values=collections.defaultdict(dict)
  for r in csv.DictReader(f):
   key=int(r['year'])*12+int(r['month'])-1
   assert key not in values[r['code']] and key<2026*12
   values[r['code']][key]=int(r['mm'])
 for sign,fn in [(1,'jmahigh'),(-1,'jmalow')]:
  result=[]
  for i,v in values.items():
   s=runs(v,sign=sign)
   if s and s[0]>=27:result.append([i,names[i],*s])
  result.sort(key=lambda r:(-r[6],r[0]))
  out(fn,header,result)
if __name__=='__main__':rank()
