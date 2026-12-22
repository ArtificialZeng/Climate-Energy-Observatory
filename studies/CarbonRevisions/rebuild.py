"""Optional. Download the four frozen datasets and their codebooks, validating all eight content digests."""
import csv,hashlib,urllib.request,sys
from pathlib import Path
def load(t):
 p=Path(t['file'])
 if not p.exists()and '--download'in sys.argv:
  assert t['url'].startswith('https://raw.githubusercontent.com/owid/co2-data/')
  data=urllib.request.urlopen(t['url'],timeout=90).read()
  assert hashlib.sha256(data).hexdigest()==t['sha256']
  p.write_bytes(data)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==t['sha256']
 return p
keys='country iso_code year population co2 consumption_co2 trade_co2 land_use_change_co2 co2_including_luc'.split()
import io
q=io.StringIO();w=csv.writer(q,lineterminator='\n');w.writerow(['release',*keys])
for src in csv.DictReader(open('sources.csv')):
 p=load(src)
 if src['kind']=='codebook':continue
 for r in csv.DictReader(p.open()):
  if len(r['iso_code'])==3 and int(r['year'])>=1990:w.writerow([src['release'],*[r[k]for k in keys]])
assert q.getvalue().encode()==Path('annual4.csv').read_bytes()
print('Four release extracts agree with the archived file, byte for byte.')
