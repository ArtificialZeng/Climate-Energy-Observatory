"""Build a self-contained bilingual account comparison."""
from scoring import *
from pathlib import Path
import json
def build():
 tags=labels()[2025,2022]
 names={t['iso']:t['source']for t in read('names.csv')}
 fuels_by={(r['iso'],r['fuel']):r for r in read('source_terms.csv')}
 p={(int(t['edition']),int(t['year']),t['iso'],f):D(t[f])for t in read('zenodo.csv')for f in fuels if t[f]}
 w={(t['iso'],t['fuel']):t for t in read('energy_ratios.csv')}
 cells={(t['iso'],t['year']):t for t in read('cells.csv')if t['edition']=='2026'}
 data=[]
 for r in read('direction.csv'):
  i=r['iso'];y=int(r['year']);pieces=[]
  for f in tags[i]:
   rr=fuels_by[i,f];z=w[i,f];x,h=D(z['g23']),D(z['g24'])
   a,b,c,d=p[2026,2022,i,f],p[2026,2023,i,f],p[2026,2024,i,f],p[2025,2022,i,f]
   v=a*x-b
   terms=[v,v,d*x-b,d*x-b,v]if y==2023 else [v*h,a*x*h-c,d*x*h-c,(d*x-b)*h,v]
   pieces.append([f,rr['area'],rr['label'],rr['address'],*[float(q)for q in (*terms,terms[0]if rr['area']==i else 0)]])
  t=cells[i,str(y)]
  data.append([i,names[i],y,float(r['transfer_net']),float(r['subtraction']),pieces,t['transfers_at'],t['consumption_at'],t['territory_at'],int(r['actual_switch'])])
 f=Path('origin.html').read_text()
 Path('OriginTest.html').write_text(f.replace('@@data@@',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')))
if __name__=='__main__':build()
