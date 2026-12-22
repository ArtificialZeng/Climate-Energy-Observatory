"""Evaluate the fixed choices in selection.csv against 2024."""
from fit68 import *
from collections import Counter
from freeze import sha
from pathlib import Path
def q(x):return f'{x:.10f}'if x is not None else ''
for row in Path('precheck68.sha').read_text().splitlines():
 digest,path=row.split('  ');assert sha(path)==digest,path
data=list(read('selection.csv'));d24=gaps(2024)
ei={(r['iso'],r['fuel']):r for r in read('energy_ratios.csv')}
def estimate(t,g='g24',donor=None):
 if int(t['terms'])==0:return None
 total=0
 for j in range(1,1+int(t['terms'])):
  mode=t['fuel'+str(j)]
  gr=ei[donor or t['iso'],mode][g]
  if not gr:return None
  total+=D(t['offset23_'+str(j)])*D(gr)
 return total
def main():
 out=[];by=[];tests=[]
 for r in data:
  i=r['iso'];fuel=[r['fuel'+str(k)] for k in range(1,int(r['terms'])+1)];area=[ei[i,f]['area']for f in fuel]
  m=estimate(r);v=d24[i]
  def error(x):return abs(v-x) if x is not None else None
  e=error(m);s=error(D(r['gap23']));p=error(estimate(r,'g23'));l=error(estimate(r,'g22'))
  scope='national'if all(z==i for z in area)else 'proxy'
  donors=[(u,estimate(r,donor=u))for u in sorted(d24)if u!=i]
  donors=[(u,x)for u,x in donors if x is not None]
  h=sum(error(x)<=eps for u,x in donors)
  clean=[(u,x)for u,x in donors if all(ei[u,f]['area']!=ei[i,f]['area']for f in fuel)]
  b=sum(error(x)<=eps for u,x in clean)
  out.append([i,scope,'+'.join(fuel),'+'.join(area),q(D(r['gap22'])),q(D(r['gap23'])),q(m),q(v),q(e),int(e is not None and e<=eps),q(s),q(p),q(l),len(donors),h,len(clean),b])
  for label,x in [('primary',e),('no_growth',s),('prior_year',p),('two_years_prior',l)]:tests.append((label,i,scope,len(fuel),x))
 emit('replay.csv','iso basis fuels areas gap22 gap23 replay24 observed24 error hit_10t unchanged_error prior_growth_error two_years_prior_error other_areas other_hits disjoint_areas disjoint_hits',out)
 for name in ('primary','no_growth','prior_year','two_years_prior'):
  for criterion in ('all','national','proxy','1','2','minus_eight_examples'):
   pre={'CHN','MYS','PAK','ARG','BGD','JAM','EGY','OMN'}
   ww=[x for lab,i,scope,n,x in tests if lab==name and(criterion in ('all',scope,str(n))or (criterion=='minus_eight_examples' and i not in pre))]
   ok=[x for x in ww if x is not None]
   by.append([name,criterion,len(ww),len(ok),*[sum(x<=D(a)/1000000 for x in ok)for a in [1,10,100,2000,100000,1000000]]])
 emit('controls.csv','rule group n usable t1 t10 t100 t2000 t100000 t1000000',by)
 print('wrong area',*[sum(t[j]for t in out)for j in range(-4,0)])
 print('not matched',' '.join(t[0]+':'+t[2]+'='+str(round(float(t[8]or 99),5)) for t in out if not t[9]))
if __name__=='__main__':main()
