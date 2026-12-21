"""Verify the primary, alternative and source-metadata comparisons locally."""
import csv,sys,hashlib,subprocess
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
def read(k):
 with (root/k).open(newline='',encoding='utf8')as f:return list(csv.DictReader(f))
manifest=read('manifest.csv')
assert len({r['station']for r in manifest})==len(manifest)==705
assert all(len(r['sha256'])==64 for r in manifest)
sites=read('sites.csv')
assert len(sites)==121 and sum(r['station'].startswith('US') for r in sites)==61
assert sum(int(r['peak_count'])>=20 and int(r['peak_count'])>int(r['old_valid_count']) for r in sites)==0
m=[r for r in read('annual.csv')if r['station']=='RMW00040710' and r['pair']=='0']
assert len(m)==40 and all(int(r['days'])==365 for r in m)
assert sum(int(r['hot28'])for r in m if int(r['year'])<=2000)==0
assert max((int(r['hot28']),r['year'])for r in m)==(58,'2024')
hour=read('hourly_metadata.csv')
assert len(hour)==11 and len({(r['longitude'],r['latitude'])for r in hour})==2
def run(*args):subprocess.run([sys.executable,*args],cwd=root,check=True)
run('study.py')
if '--fetch' in sys.argv:
 from concurrent.futures import ThreadPoolExecutor
 from download import gather
 with ThreadPoolExecutor(5)as pool:
  for row,(k,n,h)in zip(manifest,pool.map(gather,[r['station']for r in manifest])):
   assert (k,n,h)==(row['station'],int(row['raw_bytes']),row['sha256']),('Source changed or unavailable',k)
 old=(root/'annual.csv').read_bytes()
 run('aggregate.py')
 assert old==(root/'annual.csv').read_bytes()
 run('parallel_check.py')
 run('hours.py','--fetch')
print('Coverage, rates, peak and metadata checks passed.')
