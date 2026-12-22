"""For each two-year period evaluate every 12-month finish and allow gaps."""
from summarize import *
from scipy import ndimage
def relax():
 rows=[]
 for limit in [0,4800,9600,24000]:
  for need in [12,11,10]:
   v=[]
   for tag,l,h in eras:
    x=(both[l:h]>limit).astype(int)
    cumulative=np.cumsum(np.vstack([np.zeros(x.shape[1],int),x]),axis=0)
    valid=cumulative[12:]-cumulative[:-12]>=need
    counts=(valid*wt).sum(axis=1)
    v.append((counts,valid.any(axis=0)))
   (a,ac),(b,bc)=v
   rows.append([limit/S,need,round(max(a)),round(max(b)),round(a.mean()),round(b.mean()),int((a>b).sum()),int((a<b).sum()),round(wt[ac].sum()),round(wt[bc].sum()),round(wt[ac&bc].sum()),round(wt[ac|bc].sum())])
 write('relaxed','extra_C required max1 max2 mean1 mean2 earlier_wins later_wins union1 union2 overlap either',rows)
 for r in rows:print(*r)
def longest():
 cells=[]
 for s,arr,coords,lon in [('both',both,la,lo),('jma_matched',j,la,lo),('noaa_matched',o,la,lo)]:
  for threshold in [0,4800,24000]:
   k=np.zeros(len(wt),dtype=int);maxv=k.copy();end=k.copy()
   for i,z in enumerate(arr):
    k=np.where(z>threshold,k+1,0);end[k>maxv]=i;maxv=np.maximum(maxv,k)
   for v in np.where(maxv==maxv.max())[0]:
    cells.append([s,threshold/S,coords[v],lon[v],maxv[v],code(end[v]-maxv[v]+1),code(end[v])])
 write('runs','product extra_C lat lon months start end',cells)
def bound():
 from pair import area as grid
 data=np.load('cobe.npy');k=(data!=999).all(axis=0)
 q=data[:,k].astype('i4');z=q[360:]*30-q[:360].reshape(30,12,-1).sum(axis=0).max(axis=0)
 w=grid[k]
 for L in [12,18,24]:
  seq=span(z,0,178,L);i,n,points=best(seq,0,w)
  mask=np.zeros((60,360),bool);mask[k]=seq[i]>0
  assert not mask[:,0].any()
  cls,count=ndimage.label(mask)
  connected=np.bincount(cls.ravel(),weights=grid.ravel())[1:]
  print('only JMA all',code(i+L-1),L,n,points,connected.max())
  if L==12:assert abs(n-9891839.5)<.1 and abs(connected.max()-9052665)<1
if __name__=='__main__':relax();longest()
