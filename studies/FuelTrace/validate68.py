"""Integrity, falsification and precision checks for the retrospective reconstruction."""
from test68 import *
import csv,tempfile,subprocess,sys,shutil
from decimal import Decimal as D
# Remove all 2024 accounting and growth data before rerunning the selection stage.
with tempfile.TemporaryDirectory()as folder:
 tmp=Path(folder)
 for f in ['freeze.py','fit68.py']:shutil.copy(f,tmp/f)
 for s in ['cells.csv','zenodo.csv','energy_ratios.csv']:
  with (tmp/s).open('w')as f:
   w=csv.writer(f,lineterminator='\n')
   for j,t in enumerate(read(s)):
    if not j:w.writerow(t.keys())
    if t.get('year','0')>='2024':continue
    if 'g24'in t:t['g24']=''
    w.writerow(t.values())
 subprocess.run([sys.executable,'fit68.py'],cwd=tmp,check=True)
 assert (tmp/'selection.csv').read_bytes()==Path('selection.csv').read_bytes()
print('Byte-identical selection with 2024+ rows and multiplier values removed')
direct={r['iso']:r for r in read('excel_results.csv')}
pr={t['iso']:t for t in read('replay.csv')};ctrl=list(read('controls.csv'))
assert len(pr)==len(direct)==67
assert all((r['fuels'],r['hit_10t'])==(direct[i]['fuels'],direct[i]['hit_10t'])for i,r in pr.items())
assert [int(ctrl[0][k])for k in ('t1','t10','t100','t2000')]==[52,58,59,59]
assert all(t['t10']=='0'for t in ctrl if t['group']=='all'and t['rule']!='primary')
assert all(pr[i]['hit_10t']=='1'for i in ('MYS','ARG','JAM','OMN'))
assert {k for k,r in pr.items()if r['hit_10t']=='0'}==set('ARE BHR CHL GEO HKG KGZ MAR PER PHL'.split())
def err(i,donor):
 t=next(r for r in data if r['iso']==i);x=estimate(t,'g24',donor)
 return None if x is None else abs(x-d24[i])
summary=[]
for t in data:
 i=t['iso'];fs=[t['fuel'+str(j+1)]for j in range(int(t['terms']))]
 series=[];same=[]
 for donor in sorted(d24):
  if donor==i:continue
  gs=tuple(ei[donor,f]['g24']for f in fs)
  if not all(gs):continue
  z=(gs,int(err(i,donor)<=eps))
  series.append(z)
  if all(ei[i,f]['area']!=ei[donor,f]['area']for f in fs):same.append(z)
 summary.append([i,abs(D(t['gap23']))>D('.1'),int(pr[i]['hit_10t']),*[u for a in [series,same,list(set(series)),list(set(same))]for u in (len(a),sum(x[1]for x in a))]])
emit('substitutions.csv','iso gap23_over_01 primary all_n all_hits separate_n separate_hits unique_n unique_hits separate_unique_n separate_unique_hits',summary)
for v in (summary,[t for t in summary if t[1]]):
 print('donors',len(v),*[sum(r[k]for r in v)for k in range(2,len(v[0]))])
annual=[t for t in read('balance.csv')if t['year']=='2024'and t['edition']=='2026']
for f in ('replay24','gap23'):
 flags={r['iso']for r in annual if D(r['subtraction'])*(D(r['subtraction'])-D(pr.get(r['iso'],{}).get(f,'0')))<0}
 assert flags==set('MYS ARG JAM OMN'.split())
print('Sign conflicts also recovered by persistence. No incremental sign advantage.')
