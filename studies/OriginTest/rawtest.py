"""For a source-level replay, place raw files from origin_sources.csv here and run python3 rawtest.py --raw."""
from freeze import read,emit,sha
from decimal import Decimal as D
from pathlib import Path
import sys
def extract():
 import openpyxl
 from openpyxl.utils import get_column_letter
 for t in read('origin_sources.csv'):assert sha(t['file'])==t['sha256'],t['file']
 roster={r['iso']for r in read('energy_ratios.csv')}
 rows=[]
 for e,path in [(2024,'fuel2024.csv'),(2025,'fuel2025.csv'),(2026,'fuels.csv')]:
  for r in read(path):
   i,y=r['ISO 3166-1 alpha-3'],int(r['Year'])
   if i in roster and 2021<=y<=2024:rows.append((e,i,y,r['Coal'],r['Oil'],r['Gas']))
 tags=list(read('vintage_sources.csv'));assert sorted(tuple(map(str,t))for t in rows)==sorted(tuple(t.values())for t in tags)
 n={t['source']:t['iso']for t in read('names.csv')}
 book=openpyxl.load_workbook('2026.xlsx',data_only=True,read_only=True)
 z={}
 for sh,h in [('Territorial Emissions',12),('Consumption Emissions',9),('Emissions Transfers',9)]:
  header=None
  for line in book[sh].iter_rows(min_row=h,values_only=True):
   if header is None:header={j:n[str(k).strip()]for j,k in enumerate(line)if str(k).strip()in n};continue
   if line[0] not in [2022,2023,2024]:continue
   for j,i in header.items():
    if isinstance(line[j],(float,int)):z[i,int(line[0]),sh]=line[j]
 codes={t['ISO3166_alpha3']:t['Country'] for t in read('dataei.csv')if t['Year']=='2023' and t['Var'].endswith('_tes_ej')}
 w=openpyxl.load_workbook('dataei.xlsx',data_only=True,read_only=True)
 idx={}
 for fuel in ['Coal','Oil','Gas']:
  sheet=w[fuel+' Consumption - EJ']
  it=sheet.iter_rows(min_row=3,values_only=True);head=next(it)
  a,b,c=[head.index(k)for k in [2022,2023,2024]]
  for num,t in enumerate(it,4):
   if t[0] and all(isinstance(t[j],(float,int))and t[j]>0 for j in [a,b,c]):
    idx[str(t[0]).strip(),fuel]=(t[b]/t[a],t[c]/t[b],get_column_letter(a+1)+str(num)+'-'+get_column_letter(c+1)+str(num))
 fuels={(t['ISO 3166-1 alpha-3'],int(t['Year'])):t for t in read('zen2026v11.csv')if t['Year']in ['2022','2023']}
 rows0=rows;rows=[];values=[];areas={(t['iso'],t['fuel']):t['area']for t in read('energy_ratios.csv')}
 for e,i,y,*fields in sorted(rows0):
  if (e,y)!=(2025,2022):continue
  outputs=[0.,0.]
  for f,tag in zip(['Coal','Oil','Gas'],fields):
   if tag!='UN energy':continue
   k=areas[i,f];country=codes[k].removeprefix('Total ')
   g,h,addr=idx[country,f]
   start,end=[float(fuels[i,j][f])for j in (2022,2023)]
   v=start*g-end;outputs[0]+=v;outputs[1]+=v*h
   values.append([i,f,k,country,addr,start,end,g,h,v,v*h])
  for j,val in enumerate(outputs,2023):
   b=-z[i,j,'Emissions Transfers']*3.664
   a=(z[i,j,'Consumption Emissions']-z[i,j,'Territorial Emissions'])*3.664
   rows.append([j,i,b,a,val,b+val,int(b*a<0),int(b*(b+val)<0)])
 emit('spreadsheet.csv','year iso transfer_net subtraction adjustment reconstructed_subtraction observed estimated',sorted(rows))
 emit('source_terms.csv','iso fuel area label address f22 f23 g23 g24 adj23 adj24',values)
def check():
 rows=list(read('spreadsheet.csv'))
 terms=list(read('source_terms.csv'))
 assert len(terms)==110 and len({t['iso']for t in terms})==69
 main={(t['year'],t['iso']):t for t in read('direction.csv')}
 assert len(rows)==len(main)==240 and len({(r['year'],r['iso'])for r in rows})==240
 for t in rows:
  r=main[t['year'],t['iso']]
  for q in ('transfer_net','subtraction','reconstructed_subtraction'):assert abs(D(t[q])-D(r[q]))<D('.00002'),(t,q)
  assert r['actual_switch']==t['observed']==r['estimated_switch']==t['estimated']
 assert sum(int(t['observed'])for t in rows)==7
 print('Validated',len(rows),'rows and 7 sign disagreements',len(terms),'components')
if __name__=='__main__':
 if '--raw'in sys.argv:extract()
 check()
