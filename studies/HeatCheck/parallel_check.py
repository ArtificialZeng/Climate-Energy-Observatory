import csv,sys,os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import independent
base=Path(__file__).resolve().parent
def work(meta):
 k=meta['station']
 row,_=independent.audit_single_station(k,meta,base/'raw'/(k+'.csv.gz'))
 return row
if __name__=='__main__':
 with open(base/'frame.csv')as f:frame=list(csv.DictReader(f))
 with ProcessPoolExecutor(max_workers=4)as pool:allrows=list(pool.map(work,frame))
 out=[r for r in allrows if r['qual_primary_25c']]
 print(len(allrows),len(out),out[0])
 with open(base/'sites.csv')as f:sites={r['station']:r for r in csv.DictReader(f)}
 assert {r['station']for r in out}==sites.keys()
 for r in out:
  k=r['station'];s=sites[k]
  for a,b in [('old_years','valid_years_base'),('new_years','valid_years_rec'),('old_valid_count','hot25_days_base'),('new_valid_count','hot25_days_rec'),('change','change25'),('peak_count','max_single_rec_yr_hot25')]:
   assert abs(float(s[a])-float(r[b]))<=0.000051,(k,a,s[a],r[b])
 print('All primary memberships, sample lengths, hot-day totals, peak counts and changes agree.')
