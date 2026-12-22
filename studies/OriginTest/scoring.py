"""No parameter estimation. Generate estimates first, then join observed outcomes."""
from freeze import read,emit
from decimal import Decimal as D,getcontext
getcontext().prec=38
from collections import Counter
fuels=('Coal','Oil','Gas')
valkeys=('zero','A','B','C','D')
def labels():
 rows={(int(r['edition']),int(r['year']),r['iso']):tuple(f for f in fuels if r[f]=='UN energy') for r in read('vintage_sources.csv')}
 return {(e,y):{i:rows[e,y,i]for u,v,i in rows if (u,v)==(e,y)} for e,y in sorted(set((e,y)for e,y,i in rows))}
def estimate():
 flags=labels()[2025,2022]
 energy={(r['iso'],r['fuel']):r for r in read('energy_ratios.csv')}
 p={(int(r['edition']),int(r['year']),r['iso'],f):D(r[f])for r in read('zenodo.csv')for f in fuels if r[f]}
 rows=[]
 for i,fs in sorted(flags.items()):
  vals=[D(0)for k in valkeys];missing=[];geo=[]
  for f in fs:
   g=energy[i,f]
   keys=((2026,2022),(2026,2023),(2026,2024),(2025,2022))
   a,b,c,d=[p.get((*k,i,f))for k in keys]
   if None in (a,b,c,d) or not all(g[z]for z in ('g23','g24')):
    missing.append(f);continue
   x,y=D(g['g23']),D(g['g24']);geo.append(g['area'])
   for j,v in enumerate([(a*x-b)*y,a*x*y-c,d*x*y-c,(d*x-b)*y],1):vals[j]+=v
  if missing:vals[1:]=['']*4
  rows.append([i,'+'.join(fs),'+'.join(geo),'+'.join(missing),*vals])
 assert len(rows)==120
 emit('estimates.csv','iso flags area missing '+' '.join(valkeys),rows)
def load():
 rows={}
 for r in read('cells.csv'):
  if not all(r[f]for f in ['consumption','territory','transfers']):continue
  e=int(r['edition']);y=int(r['year'])
  if y<2021:continue
  k=(e,y);i=r['iso']
  assert i not in rows.setdefault(k,{})
  rows[k][i]=(D(r['consumption'])+D(r['transfers'])-D(r['territory']))*D('3.664')
 return rows
cut=D('.002')
def score():
 obs=load();tags=labels()
 results=[];summary=[]
 for (e,y),g in sorted(obs.items()):
  for (a,b),fl in tags.items():
   panel=sorted(g.keys()&fl.keys())
   if not panel:continue
   splits=[[i for i in panel if bool(fl[i])==x and (abs(g[i])>cut)==z]for x,z in [(1,1),(1,0),(0,1),(0,0)]]
   results.append([e,y,a,b,len(panel),*map(len,splits),','.join(splits[1]),','.join(splits[2])])
 emit('panels.csv','book year label_edition label_year n tp fp fn tn false_positives false_negatives',results)
 rows=list(read('estimates.csv'));old=obs[2026,2023];g=obs[2026,2024];assert set(g)==set(old)=={r['iso']for r in rows} and len(rows)==120
 out=[]
 for r in rows:
  i=r['iso'];aff=abs(g[i])>cut
  tag=('TP' if aff else 'FP')if r['flags']else ('FN' if aff else 'TN')
  out.append([i,tag,r['flags'],r['missing'],*[obs[2026,y][i]for y in range(2021,2025)],*[r[t]for t in valkeys[1:]]])
 emit('cases.csv','iso status fuels missing gap21 gap22 gap23 gap24 A B C D',out)
 for v in valkeys:
  for name,s in [('common',False),('affected',True)]:
   sample=[r for r in rows if (not s or abs(g[r['iso']])>cut)and not r['missing']]
   values=[(D(r[v]),g[r['iso']])for r in sample]
   err=[abs(a-b)for a,b in values]
   summary.append([v,name,len(err),*[sum(e<=D(k)for e in err)for k in ('.00001','.002','.1','1')],sum(a*b>0 for a,b in values),sum(err)/len(err),max(err),sample[err.index(max(err))]['iso']])
 emit('accuracy.csv','method subset n t10 t2000 mt01 mt1 samesign mae worst iso',summary)
if __name__=='__main__':estimate();score()
