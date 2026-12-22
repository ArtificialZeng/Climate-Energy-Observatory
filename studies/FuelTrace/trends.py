from freeze import read,emit
from decimal import Decimal as D
from itertools import combinations
terms='territory consumption transfers'.split()
p={(r['iso'],r['year']):r for r in read('cells.csv')if r['edition']=='2026' and all(r[k]for k in terms)}
def net(i,y):
 a=p[i,y];t,c,x=(D(a[k])*D('3.664')for k in terms)
 return c-t,-x,'/'.join(a[k+'_at']for k in terms)
out=[];details=[]
for m,n in combinations('2021 2022 2023 2024'.split(),2):
 counts=[];common=sorted({i for i,y in p if y==m and(i,n)in p})
 for i in common:
  a,b,f=net(i,m);c,d,g=net(i,n)
  u=c-a;v=d-b
  if u*v>=0:continue
  exceptional=int(min(a*b,c*d)<0)
  counts.append((min(abs(u),abs(v)),exceptional))
  details.append([m+'-'+n,i,*[f'{t:.8f}' for t in (a,b,c,d,u,v)],exceptional,f,g])
 out.append([m+'-'+n,len(common),*[sum(x>cut and e<=allowed for x,e in counts)for allowed in (1,0)for cut in (0,D('.1'),1,5)]])
emit('trendcounts.csv','pair n opposite gt01 gt1 gt5 without_opposing_endpoints stable_gt01 stable_gt1 stable_gt5',out)
emit('trends.csv','pair iso a_start b_start a_end b_end change_a change_b opposite_endpoint cells_start cells_end',details)
assert len(details)==61
for r in details:
 if min(abs(D(r[6])),abs(D(r[7])))>5:print(*r)
