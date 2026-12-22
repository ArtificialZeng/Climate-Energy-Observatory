"""Offline analysis of paired monthly departures. Requires Python 3.10+ and NumPy."""
import datetime,csv,json
import numpy as np
from pathlib import Path
S=48000
def code(n):return f'{2012+n//12}-{n%12+1:02}'
def write(k,s,rows):
 with open(k+'.csv','w',newline='')as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(s.split());w.writerows(rows)
z=np.load('departures.npz')
y=z['y'].astype(int);x=z['x'].astype(int);la=y-29.5;lo=x+.5
def area(lat,step=1):
 return 6371.0088**2*np.radians(step)*(np.sin(np.radians(lat+step/2))-np.sin(np.radians(lat-step/2)))
wt=area(la)
station=np.column_stack([y,x])
assert len(np.unique(station,axis=0))==15456 and abs(wt.sum()-182804831.69545)<.001
o=z['o'];j=z['j'];both=np.minimum(o,j)
assert both.shape==(178,15456)and o.dtype==j.dtype==np.int32
eras=[('2015-16',36,60),('2023-24',132,156)]
def span(v,lo,hi,L):
 # Minimum monthly departure by cell over each possible run.
 return np.lib.stride_tricks.sliding_window_view(v[lo:hi],L,axis=0).min(axis=-1)
def wmed(q,w):
 ids=np.argsort(q);a=w[ids].cumsum()
 return q[ids[np.searchsorted(a,a[-1]/2)]]
def best(seq,threshold,weights):
 a=(seq>threshold)*weights
 totals=a.sum(axis=1)
 loc=int(totals.argmax())
 return loc,totals[loc],int((seq[loc]>threshold).sum())
def peakrows(dual,weights,scale=S):
 rows=[]
 for era,l,h in eras:
  for period in range(1,25):
   arr=span(dual,l,h,period)
   for hundredths in ([*range(0,101,5)] if period==12 else [0,10,20,50]):
    i,s,n=best(arr,round(scale*hundredths/100),weights)
    gap=arr[i]
    sel=gap>round(scale*hundredths/100)
    rows.append([era,period,hundredths/100,code(l+i)if n else '',code(l+i+period-1)if n else '',n,round(s,3),round(wmed(gap[sel],weights[sel])/scale,5)if n else ''])
 return rows
def main():
 rows=peakrows(both,wt)
 write('peaks','event months extra_C start end cells area_km2 weighted_median_C',rows)
 for v in rows:
  if v[1]==12 and v[2]in(0,.1,.2,.5)or v[1]==18 and v[2]==0:print(v)
 windows=[];points=[];pairs=[];timeline=[]
 for L in [12,18,24,36]:
  seq=span(both,0,len(both),L)
  for i,q in enumerate(seq):
   timeline.append([code(i),code(i+L-1),L,*[round(wt[q>c].sum(),3)for c in (0,4800,9600,24000)]])
  if L!=12:continue
  for i,q in enumerate(seq):
   sv=[v[i:i+12].min(axis=0)for v in [j,o]]
   row=[code(i),code(i+11),int((q>0).sum()),*[round(wt[v>0].sum(),3)for v in sv],*[round(wt[q>c].sum(),3)for c in (0,4800,9600,24000)],round(wt[q>0].sum()/wt.sum(),8)]
   windows.append(row)
   if i in (*range(36,49),*range(132,145)):
    for k in np.flatnonzero(q>0):
     points.append([code(i+11),la[k],lo[k],round(wt[k],6),int(sv[0][k]),int(sv[1][k]),int(q[k])])
 for L in [12,18]:
  v=[span(both,l,h,L) for a,l,h in eras]
  for extra in (0,4800,9600,24000):
   peaks=[best(i,extra,wt)[0] for i in v]
   a,b=[i[k]for i,k in zip(v,peaks)]
   bothhit=(a>extra)&(b>extra)
   pairs.append([L,extra/S,*[code(l+idx+L-1) if (curve[idx]>extra).any() else '' for (_,l,h),idx,curve in zip(eras,peaks,v)],*[round(wt[t].sum(),3)for t in [(a>extra),(b>extra),bothhit,(a>extra)|(b>extra),bothhit&(a>b)]],int(bothhit.sum())])
 write('windows','start end cells jma_km2 noaa_km2 joint_km2 extra10_km2 extra20_km2 extra50_km2 fraction',windows)
 write('timeline','start end months joint_km2 extra10_km2 extra20_km2 extra50_km2',timeline)
 write('cells','end lat lon km2 jma_min_units noaa_min_units joint_min_units',points)
 write('overlap','months extra_C end1 end2 early_km2 late_km2 intersection_km2 union_km2 earlier_warmer_km2 intersection_cells',pairs)
 # Matched end months (also includes both possible December windows).
 paired=[]
 for i in range(13):
  early=both[36+i:48+i].min(axis=0);late=both[132+i:144+i].min(axis=0)
  for e in [0,4800,9600,24000]:
   paired.append([code(47+i),code(143+i),e/S,round(wt[early>e].sum(),3),round(wt[late>e].sum(),3)])
 write('aligned','early_end late_end extra_C early_km2 late_km2',paired)
 print('End October',windows[-1])
 print('Reference overlap',pairs[0])
 for c in [0,.1,.2,.5]:
  print('Matched finishes',c,sum(r[3]>r[4] for r in paired if r[2]==c),sum(r[3]<r[4]for r in paired if r[2]==c))
if __name__=='__main__':main()
