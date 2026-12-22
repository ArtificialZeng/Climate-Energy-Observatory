"""Hold the selected terms fixed. Round only the multipliers."""
from freeze import read,emit
from decimal import Decimal as D, getcontext
getcontext().prec=38
terms=list(read('selection.csv'))
observed={r['iso']:D(r['observed24'])for r in read('replay.csv')}
g={(r['iso'],r['fuel']):D(r['g24'])for r in read('energy_ratios.csv')if r['g24']}
rows=[]
for decimals in [None,*range(9,1,-1)]:
 cases=[]
 for t in terms:
  i=t['iso'];v=[D(t['offset23_1']),D(t['offset23_2']or '0')]
  group='single'if t['terms']=='1'else ('same'if v[0]*v[1]>0 else 'opposite')
  rates=[g[i,t['fuel'+str(k+1)]]for k in range(int(t['terms']))]
  s=sum(x*(round(y,decimals)if decimals else y) for x,y in zip(v,rates))
  cases.append((i,group,abs(s-observed[i]),sum(map(abs,v))/abs(sum(v))))
 for label in (['all','single','same','opposite']if not decimals else ['all']):
  sub=[t for t in cases if label=='all'or t[1]==label]
  worst=max(sub,key=lambda t:t[2])
  rows.append([decimals or 'full',label,len(sub),*[sum(t[2]<=D(h)for t in sub)for h in ('.00001','.002','.1')],max(t[3]for t in sub),worst[0],worst[2]])
emit('rounding.csv','places group n t10 t2000 mt01 max_cancellation worst_iso worst_error',rows)
