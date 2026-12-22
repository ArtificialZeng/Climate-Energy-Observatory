"""Independent workbook replay. Requires openpyxl for --raw and files specified in docs."""
from freeze import read,emit,sha
from pathlib import Path
import sys,itertools
def extract():
 import openpyxl
 from openpyxl.utils import get_column_letter
 for f in ('trace_sources.csv','originals.csv','refs.csv'):
  for t in read(f):
   if t['file']in ['dataei.xlsx','dataei.csv','zen2026v11.csv','2026.xlsx']:assert sha(t['file'])==t['sha256']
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
 raw=[];roster={t['iso']for t in read('selection.csv')}
 for r in read('energy_ratios.csv'):
  i,f,k=r['iso'],r['fuel'],r['area']
  if not r['g23'] or i not in roster:continue
  country=codes[k].removeprefix('Total ')
  if any(not fuels[i,u][f] or float(fuels[i,u][f])<=0 for u in (2022,2023)):continue
  assert (country,f)in idx,(i,country,f)
  g,h,addr=idx[country,f]
  def val(t):return (z[i,t,'Consumption Emissions']-z[i,t,'Territorial Emissions']+z[i,t,'Emissions Transfers'])*3.664
  raw.append([i,f,k,country,addr,g,h,fuels[i,2022][f],fuels[i,2023][f],val(2022),val(2023),val(2024)])
 emit('excel_inputs.csv','iso fuel area name address g23 g24 base22 base23 d22 d23 d24',raw)
def solve():
 records=list(read('excel_inputs.csv'));out=[]
 for i in sorted(set(t['iso'] for t in records)):
  v=[t for t in records if t['iso']==i];d,e,u=[float(v[0][k]) for k in ['d22','d23','d24']]
  def estimate1(t,x):return (float(t['base22'])+x)*float(t['g23'])-float(t['base23'])
  candidates=[]
  for a in v:
   if float(a['base22'])+d<=0:continue
   y=estimate1(a,d)
   candidates.append((0 if abs(y-e)<=1e-5 else 2,abs(y-e),a['fuel'],y*float(a['g24'])))
  for a,b in itertools.combinations(v,2):
   A=float(a['g23']);B=float(b['g23'])
   if A==B:continue
   # Solve directly for the implied fuel amounts.
   s=float(a['base22'])+float(b['base22'])+d
   target=float(a['base23'])+float(b['base23'])+e
   q=(target-s*B)/(A-B);r=s-q
   if min(q,r)<=0:continue
   score=abs(q-float(a['base22']))+abs(r-float(b['base22']))
   y=(q*A-float(a['base23']))*float(a['g24'])+(r*B-float(b['base23']))*float(b['g24'])
   candidates.append((1,score,a['fuel']+'+'+b['fuel'],y))
  _,_,which,value=min(candidates)
  out.append([i,which,f'{value:.10f}',f'{u:.10f}',f'{abs(value-u):.10f}',int(abs(value-u)<=1e-5)])
 emit('excel_results.csv','iso fuels replay actual error hit_10t',out)
 baseline={r['iso']:r for r in read('replay.csv')}
 print('Workbook matches',sum(t[-1]for t in out),'of',len(out))
 print('Selection differences',[t[0]for t in out if t[1]!=baseline[t[0]]['fuels']])
 print('Class differences',[t[0]for t in out if t[-1]!=int(baseline[t[0]]['hit_10t'])])
 assert len(out)==67
if __name__=='__main__':
 if '--raw'in sys.argv:extract()
 solve()
