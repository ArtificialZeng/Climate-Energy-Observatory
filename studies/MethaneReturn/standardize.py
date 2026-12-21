"""Reweight the one-day group to the mix of countries in the ten-day group."""
import csv, sys, zipfile, io, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
from recount import DIGEST
ROOT=Path(__file__).resolve().parent
def aggregate(file):
 raw=Path(file).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==DIGEST
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  def read(kind):
   return csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_'+kind+'.csv'),encoding='utf8'))
  country={s['source_id']:s['country'] for s in read('sources')}
  base=defaultdict(set)
  follow=set()
  for i in read('plumes'):
   if i['notified']!='True':continue
   k=i['source_id']
   day=i['plume_date_utc'][:10]
   if day.startswith('2025-'):base[k].add(day)
   if '2026-01-01'<=day<='2026-10-31':follow.add(k)
  table=defaultdict(lambda: Counter())
  for k,v in base.items():
   row=table[country[k]]
   group='high' if len(v)>=10 else 'low' if len(v)==1 else 'other'
   row[group]+=1
   if k in follow:row[group+'_recur']+=1
  return sorted([[r['high'],r['high_recur'],r['low'],r['low_recur']] for r in table.values() if r['high']])
if __name__=='__main__':
 if not __debug__:sys.exit('Enable assertions')
 with (ROOT/'standardization.csv').open() as f:
  rows=[list(map(int,r)) for r in list(csv.reader(f))[1:]]
 if len(sys.argv)>1:assert aggregate(sys.argv[1])==rows
 assert len(rows)==12 and all(a>0 and c>0 for a,b,c,d in rows)
 assert list(map(sum,zip(*rows)))[:3]==[50,40,411]
 avg=sum(a*Fraction(d,c) for a,b,c,d in rows)/50
 print('12 countries | 50 frequent sources | 411 one-day sources in common countries')
 print('Frequent group 80.00%%, standardized one-day group %.2f%%, gap %.2f percentage points'%(float(avg)*100,80-float(avg)*100))
 assert round(100*float(avg),2)==15.39
