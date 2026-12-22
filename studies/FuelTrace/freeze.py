"""Extract only the columns needed from downloaded, authenticated files."""
import csv,hashlib
from pathlib import Path
def read(f):
 with open(f,encoding='utf-8-sig')as s:yield from csv.DictReader(s)
def emit(f,h,r):
 with open(f,'w')as s:
  w=csv.writer(s,lineterminator='\n');w.writerow(h.split());w.writerows(r)
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def extract():
 refs=list(read('refs.csv'));snap=[];zen=[]
 for a in refs:
  f=a['file'];assert sha(f)==a['sha256'],f
  e=a['edition']
  for t in read(f):
   if a['source']=='zenodo':
    if 2022<=int(t['Year'])<=2024 and t['Total']:zen.append([e,t['ISO 3166-1 alpha-3'],t['Country'],t['Year'],t['Total'],*[t[x]for x in 'Coal Oil Gas Cement Flaring Other'.split()]])
   elif len(t['iso_code'])==3 and 1990<=int(t['year'])<=2024 and (e!='catalog' or int(t['year'])>=2022):
    snap.append([e]+[t[k]for k in 'iso_code country year co2 consumption_co2 trade_co2 land_use_change_co2'.split()])
 emit('snapshots.csv','edition iso name year territorial consumption trade land',snap)
 emit('zenodo.csv','edition iso name year total Coal Oil Gas Cement Flaring Other',zen)
if __name__=='__main__':extract()
