"""Use counts over months and distinct sets to cross-check all paired windows."""
import csv,numpy as np
a=np.load('departures.npz');b=np.load('cycles.npz')
degrees=np.pi/180
lat=np.asarray(a['y'],float)-29.5
w=(degrees*6371.0088)**2*np.cos(degrees*lat)*np.sinc(1/360)
data={'warmest':[a['j'],a['o']],'same_month':[b['season']],'JMA':[a['j']],'NOAA':[a['o']]}
rows=list(csv.DictReader(open('sweep.csv')))
assert len(rows)==len(set((r['comparison'],r['extra_C'])for r in rows))==84
for r in rows:
 k=r['comparison'];limit=round(float(r['extra_C'])*48000)
 pair=[]
 for label,base in [('early',36),('late',132)]:
  arr=np.concatenate([mat[base:base+24]for mat in data[k]],axis=0)
  ok=(arr>limit).reshape(-1,24,len(w)).all(axis=0)
  totals=np.array([w[ok[n:n+12].sum(axis=0)==12].sum()for n in range(13)])
  pair.append(totals)
  for field,z in [('max',max(totals)),('mean',np.mean(totals))]:
   assert abs(z-float(r[label+'_'+field]))<.000501
 u,v=pair;assert np.sum(u>v)==int(r['early_wins'])and np.sum(u<v)==int(r['late_wins'])
 if k in ['warmest','same_month']:assert (max(u)>max(v))==(k=='warmest') and max(u)!=max(v)
print('All 84 threshold comparisons checked, including both references at each of 21 cutoffs')
