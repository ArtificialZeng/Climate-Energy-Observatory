"""Lossless GWh extracts with CSV record indices. Rebuild from named frozen downloads."""
import gzip,hashlib,io,csv,sys
from decimal import Decimal
from pathlib import Path
from datetime import date
datasets=[
 ('old','bd3648ef53097f5eb0c0a1e69856826de994c9717ae35d233e24b37ab3115685','../power/monthly.csv'),
 ('new','42ebd48b60ad065f13707123d93d55dfe2435c1dc9b0347a2d75aa49e52311ed','recheck.csv'),
 ('annual','130295933e12e7918c64a998b71aef07e7c139d470b1c0f520a937a1767b3f81','yearly.csv')]
def extract(tag,sha,src):
 assert hashlib.sha256(src.read_bytes()).hexdigest()==sha,('Different source release',src)
 annual=tag=='annual'
 out=io.StringIO(newline='');w=csv.writer(out,lineterminator='\n')
 w.writerow('line market period series GWh'.split())
 keys=set();n=0
 with src.open(encoding='utf-8-sig',newline='')as f:
  for i,r in enumerate(csv.DictReader(f),2):
   area=r['Area'];name=r['Electricity source'];t=r['Year']if annual else r['Date'][:7]
   if area!='World' and (annual or r['Area type']!='Country or economy'):continue
   if not '2019'<=t<='2026-10' or not r['Generation (TWh)']:continue
   if name not in ['Wind and solar','Wind','Solar','Hydro','Total generation','Fossil','Coal','Demand']:continue
   if area!='World' and name in ['Demand']:continue
   key=(area,t,name);assert key not in keys;keys.add(key)
   g=Decimal(r['Generation (TWh)'])*1000;assert int(g)==g
   w.writerow([i,area,t,name,int(g)]);n+=1
 dest=Path(tag+'.csv.gz')
 b=out.getvalue().encode()
 if '--build' in sys.argv:dest.write_bytes(gzip.compress(b,mtime=0))
 assert gzip.decompress(dest.read_bytes())==b
 print(tag,i-1,n)
if __name__=='__main__':
 for ix,(tag,sha,src) in enumerate(datasets):
  extract(tag,sha,Path(src)if '--build'in sys.argv else Path(sys.argv[ix+1]))
