"""Compare an equal monitoring budget using observed, inserted event dates only. No location data output."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
from fractions import Fraction
import io,csv,zipfile,hashlib
raw=(Path(__file__).resolve().parent/'data.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a'
z=zipfile.ZipFile(io.BytesIO(raw))
p=list(csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_plumes.csv'),encoding='utf-8-sig')))
for y in (2024,2025):
 a,b=defaultdict(set),defaultdict(set)
 for r in p:
  k=r['source_id']
  if not k or r['notified']!='True':continue
  d=r['plume_date_utc'][:10]
  if max(d,r['insert_date'][:10])<=str(y)+'-12-31':a[k].add(d)
  if str(y+1)+'-01-01'<=d<str(y+1)+'-11-01':b[k].add(d)
 print(y,len(a),len(b),sum(map(len,b.values())))
 for fn in (len,max,lambda x:1):
  scores={k:fn(v) for k,v in a.items()}
  cut=sorted(scores.values(),reverse=True)[49]
  top=[len(b.get(k,())) for k,v in scores.items() if v>cut]
  ties=sorted(len(b.get(k,())) for k,v in scores.items() if v==cut)
  n=50-len(top)
  print(fn.__name__,float(sum(top)+Fraction(n*sum(ties),len(ties))),sum(top+ties[:n]),sum(top+ties[-n:]))
