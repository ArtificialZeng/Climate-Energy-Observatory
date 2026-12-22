"""Sensitivity to reference period, spatial scale, data source and event boundaries."""
from pair import load,margin
from summarize import *
O,J,K,W=load()
assert (O.shape==J.shape==W.shape==(538,15456))
cases=[]
def assess(name,z,wei,scale=48000,shift=0):
 for dur in [12,18]:
  for e in (0,10,20,50):
   row=[name,dur,e/100,len(wei),round(sum(wei),3)]
   for label,l,h in eras:
    begin,end=l+360+shift,h+360+shift
    seq=span(z,begin,end,dur)
    i,s,n=best(seq,e*scale/100,wei)
    row.extend([code(begin-360+i+dur-1)if n else '',n,round(s,3)])
   cases.append(row)
def stronger_conditions():
 for start,end in [(1982,2011),(1982,2001),(1985,2014),(1991,2020)]:
  l=(start-1982)*12;h=(end-1981)*12;N=(h-l)//12
  def mar(U):
   return U.astype('i4')*N-U[l:h].reshape(N,12,-1).sum(axis=0,dtype='i4').max(axis=0)
  a,b=mar(O),mar(J)*160
  Z=np.minimum(a,b)
  assess(f'base {start}-{end}',Z,wt,1600*N)
  if start!=1982 or end!=2011:continue
  assert (Z[360:]==both).all()
  assess('JMA alone',b,wt);assess('NOAA alone',a,wt)
  for shift in [-6,6]:assess('shift '+str(shift)+' months',Z,wt,shift=shift)
  assess('record month',np.minimum(O-O[:360].max(axis=0),160*(J-J[:360].max(axis=0))),wt,1600)
  assess('own rounded data lower bound',np.minimum(a-480,b-4800),wt)
  assess('own rounded data upper bound',np.minimum(a+480,b+4800),wt)
  def coarsen(q,r):
   d=np.zeros((538,60,360),dtype='i4')
   d[:,K]=q
   return d.reshape(538,60//r,r,360//r,r).sum(axis=(2,4),dtype='i4')
  for r in [2,3,4,5]:
   valid=K.reshape(60//r,r,360//r,r).all(axis=(1,3))
   G=coarsen(O,r)[:,valid];H=coarsen(J,r)[:,valid]
   wei=area(-30+r/2+np.where(valid)[0]*r,r)
   assess(f'{r} degree blocks',np.minimum(mar(G),mar(H)*160),wei,48000*r*r)
  for sep in [0,1,2]:
   from scipy.ndimage import minimum_filter
   if sep==0:continue
   interior=minimum_filter(K.astype(int),size=2*sep+1,mode=['nearest','wrap'])[K]>0
   assess(f'coastal buffer {sep}',Z[:,interior],wt[interior])
  alt=W.astype(float)/100
  diff=alt-alt[:360].reshape(30,12,-1).mean(axis=0).max(axis=0)
  assess('cosine subcells',np.minimum(diff,b/48000),wt,1)
def fine():
 # Require each of the 16 subcells to clear its own local baseline.
 active=K.copy();summary=[]
 for row in range(0,60,10):
  block=np.concatenate([np.load('oi/%02d.npy'%k,mmap_mode='r')[:,60+4*row:60+4*(row+10),:]for k in range(23)])[4:]
  block=block.reshape(538,10,4,360,4).transpose(0,1,3,2,4)[:,K[row:row+10]].reshape(538,-1,16).astype('i4')
  assert (block>-300).all()
  mx=block[:360].reshape(30,12,-1,16).sum(axis=0,dtype='i4').max(axis=0)
  summary.append((block*30-mx).min(axis=2))
 strict=np.concatenate(summary,axis=1)*16
 assess('all 16 NOAA subcells',np.minimum(strict,margin(J,0)*160),wt)
if __name__=='__main__':
 stronger_conditions();fine()
 write('controls','choice months extra_C n study_km2 earlier_end earlier_cells earlier_km2 later_end later_cells later_km2',cases)
 for r in cases:
  if r[1]==12 and r[2]in [0,.5]:print(r[0],r[2],round(r[7]/1e6,3),round(r[10]/1e6,3))
