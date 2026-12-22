"""Sweep smallest 0.05 C step across selected references and all matched annual windows."""
from summarize import *
def compare():
 c=np.load('cycles.npz')
 rows=[]
 for key,f in [('warmest',both),('same_month',c['season']),('JMA',j),('NOAA',o)]:
  u,v=[span(f,low,high,12)for _,low,high in eras]
  for step in range(21):
   a,b=[(values>step*2400)@wt for values in [u,v]]
   i,k=int(a.argmax()),int(b.argmax())
   rows.append([key,step*.05 if step==0 else round(step*.05,2),code(i+47)if a[i]else '',code(k+143)if b[k]else '',*[round(v,3)for v in [a[i],b[k],a.mean(),b.mean()]],int((a>b).sum()),int((b>a).sum()),int((a==b).sum())])
 write('sweep','comparison extra_C early_end late_end early_max late_max early_mean late_mean early_wins late_wins ties',rows)
 for k in ['warmest','same_month','JMA','NOAA']:
  vals=[v for v in rows if v[0]==k]
  print(k,'Earlier larger',sum(v[4]>v[5]for v in vals),'Late larger',sum(v[4]<v[5]for v in vals),'Earlier wins mean',sum(v[6]>v[7]for v in vals))
  print('Earlier no larger at', [v[1]for v in vals if v[4]<=v[5]][:8], 'later no larger at', [v[1]for v in vals if v[4]>=v[5]][:8])
if __name__=='__main__':compare()
