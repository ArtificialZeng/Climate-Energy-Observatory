"""Identify which locations drive the intersection and compare a calendar-month control."""
from summarize import *
def run():
 c=np.load('cycles.npz')
 amp=np.maximum(c['ampO'],c['ampJ'])
 center=(lo>=160)&(lo<220)&(abs(la)<5)
 rows=[];split=[]
 for era,l,h in eras:
  for test,data in [('peak',both),('calendar',c['season'])]:
   arr=span(data,l,h,12)
   for cut in [0,4800,9600,24000,48000,72000]:
    idx,km,count=best(arr,cut,wt)
    chosen=arr[idx]>cut
    if not count:continue
    row=[era,test,cut/S,code(l+idx+11),count,*[round(wt[chosen&v].sum()) for v in [chosen,center,amp<=S,amp<=S*2]],round(wmed(amp[chosen],wt[chosen])/S,3)]
    rows.append(row)
    if cut in (0,24000):print(row)
    if test=='peak':
     t=l+idx
     a,b=[v[t:t+12].min(axis=0)>cut for v in [j,o]]
     assert np.array_equal(a&b,chosen)
     parts=[round(wt[v].sum())for v in [a&~b,~a&b,chosen,a|b]]
     split.append([era,cut/S,code(t+11),*parts,round(wt[chosen].sum()/wt[a|b].sum(),6)])
     if cut in (0,24000):print(split[-1])
 write('seasonality','event reference extra_C end cells km2 equatorial_160E_140W_km2 range_le1_km2 range_le2_km2 median_range_C',rows)
 write('agreement','event extra_C end jma_only_km2 noaa_only_km2 joint_km2 either_km2 jaccard',split)
if __name__=='__main__':run()
