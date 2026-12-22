"""A second, run-length based implementation. No imports from the analysis."""
import sys,csv,datetime,math
from pathlib import Path
import numpy as np
def rows(name):
 return list(csv.DictReader(open(name+'.csv')))
def date(t):return f'{2012+t//12}-{1+t%12:02}'
def test():
 z=np.load('departures.npz')
 lat=z['y'].astype(float)-29.5;lon=z['x'].astype(float)+.5
 assert len(lat)==15456
 w=(6371.0088*math.pi/180)**2*np.cos(np.radians(lat))*np.sinc(1/360)
 assert abs(w.sum()-182804831.69545)<.001
 windows=rows('windows');assert len(windows)==167
 history=rows('timeline')
 assert len(history)==sum(179-i for i in (12,18,24,36))
 lookup={(int(r['months']),r['end']):r for r in history}
 raw=np.stack((z['o'],z['j']))
 def trace(field,limit):
  cur=np.zeros(len(w),int);out=[]
  for x in field:
   cur=(cur+1)*(x>limit);out.append(cur)
  return np.asarray(out)
 for k,name in enumerate(['noaa_km2','jma_km2']):
  run=trace(raw[k],0)
  for t in range(11,len(run)):assert abs(float(windows[t-11][name])-w[run[t]>=12].sum())<=.00051
 allpeaks=rows('peaks');assert len(allpeaks)==226
 maps={}
 for h in range(0,101,5):
  # Strict inequalities are checked separately in both datasets
  runs=np.minimum(trace(raw[0],h*480),trace(raw[1],h*480))
  if h in (0,10,20,50):
   key='joint_km2' if not h else f'extra{h}_km2'
   for d in (12,18,24,36):
    for t in range(d-1,len(runs)):
     row=lookup[d,date(t)]
     assert row['start']==date(t-d+1)
     assert abs(w[runs[t]>=d].sum()-float(row[key]))<=.00051
   for i,r in enumerate(windows):assert r[key]==lookup[12,date(11+i)][key]
  for r in allpeaks:
   if round(float(r['extra_C'])*100)!=h:continue
   base={'2015-16':36,'2023-24':132}[r['event']]
   d=int(r['months']);ts=list(range(base+d-1,base+24))
   totals=[w[runs[t]>=d].sum()for t in ts]
   at=ts[np.argmax(totals)];hit=runs[at]>=d
   assert abs(max(totals)-float(r['area_km2']))<=.00051
   assert int(hit.sum())==int(r['cells'])
   if hit.any():assert date(at)==r['end']and date(at-d+1)==r['start']
   else:assert not r['end']
   maps[d,h,base]=hit
 for r in rows('overlap'):
  d=int(r['months']);h=round(float(r['extra_C'])*100)
  a=maps[d,h,36];b=maps[d,h,132]
  assert abs(w[a&b].sum()-float(r['intersection_km2']))<=.00051
  assert abs(w[a|b].sum()-float(r['union_km2']))<=.00051
 for r in rows('relaxed'):
  passes=np.all(raw>round(float(r['extra_C'])*48000),axis=0)
  for k,b in enumerate((36,132),1):
   u=np.array([passes[i:i+12].sum(axis=0)>=int(r['required'])for i in range(b,b+13)])
   assert round(w[u.any(axis=0)].sum())==int(r['union'+str(k)])
   assert round(np.mean([sum(w[f])for f in u]))==int(r['mean'+str(k)])
 ids={(a,b):i for i,(a,b)in enumerate(zip(lat,lon))};seen=set()
 for r in rows('cells'):
  at=(int(r['end'][:4])-2012)*12+int(r['end'][-2:])-1
  loc=ids[float(r['lat']),float(r['lon'])]
  p,q=raw[:,at-11:at+1,loc].min(axis=1)
  assert int(r['noaa_min_units'])==p and int(r['jma_min_units'])==q and int(r['joint_min_units'])==min(p,q)>0
  assert (at,loc)not in seen;seen.add((at,loc))
 assert len(seen)==sum(int(r['cells']) for i,r in enumerate(windows)if 36<=i<=48 or 132<=i<=144)
 print('Verified',len(allpeaks),'peaks,',len(history),'windows and',len(seen),'cell records')
if __name__=='__main__':test()
