"""Derive annual ratios from EI 2026 exajoule series. Store only the ratios used here."""
from freeze import read,emit,sha
from decimal import Decimal as D
from collections import defaultdict
from pathlib import Path
fuels=['Coal','Oil','Gas']
areas={'O-EUR':'ALB MLT CYP','O-CIS':'ARM GEO KGZ TJK','T-WAFR':'BEN BFA CIV GHA GIN NGA SEN TGO','O-ME':'BHR JOR','O-SAM':'BOL PRY URY','O-AP':'BRN KHM LAO MNG NPL LKA','O-SAFR':'BWA NAM','T-MAFR':'CMR','T-CAM':'CRI GTM HND NIC PAN SLV','O-CAR':'DOM JAM','T-EAFR':'ETH KEN MDG MOZ MUS MWI RWA TZA UGA ZMB ZWE','O-NAFR':'TUN'}
assigned={i:k for k,v in areas.items()for i in v.split()}
def source():
 for t in read('trace_sources.csv'):
  assert sha(t['file'])==t['sha256']
 w={(t['ISO3166_alpha3'],t['Var'].split('_')[0].title(),int(t['Year'])):D(t['Value'])for t in read('dataei.csv')if t['Var'] in ('coal_tes_ej','oil_tes_ej','gas_tes_ej') and t['Year']in ('2021','2022','2023','2024')and t['Value']}
 raw={(t['iso'],t['year']) for t in read('cells.csv')if t['edition']=='2026' and t['year']in ('2021','2022','2023','2024')and all(t[q]for q in ('territory','consumption','transfers'))}
 ies=sorted(set(i for i,y in raw));assert len(ies)==120
 rows=[]
 for i in ies:
  for f in fuels:
   k=i if (i,f,2023)in w else assigned.get(i,'')
   def ratio(y):
    x=w.get((k,f,y-1));z=w.get((k,f,y))
    return z/x if x and z and min(x,z)>0 else ''
   rows.append([i,f,k,*[ratio(y)for y in (2022,2023,2024)]])
 emit('energy_ratios.csv','iso fuel area g22 g23 g24',rows)
 tags=[]
 for r in read('fuels.csv'):
  i,y=r['ISO 3166-1 alpha-3'],r['Year']
  if (i,y)in raw:tags.append([i,y,*[r[k]for k in ('Total',*fuels)]])
 assert len(tags)==480
 emit('labels.csv','iso year Total Coal Oil Gas',sorted(tags))
if __name__=='__main__':source()
