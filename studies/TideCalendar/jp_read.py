import csv,hashlib
from pathlib import Path
from ingest import out
def load():
 rows=[]
 for r in csv.DictReader(open('japan.csv')):
  code=r['code'];p=Path('jma',code+'.txt');assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  for line in p.read_text().splitlines():
   assert line[122:].strip()==code,(code,line)
   y=int(line[117:121])
   for m in range(12):
    z=line[9*m:9*m+9];v=int(z[:5]);h=int(z[5:])
    rows.append((code,y,m+1,v,h))
 return rows
if __name__=='__main__':out('jpseries','code year month mm missingHours',load())
