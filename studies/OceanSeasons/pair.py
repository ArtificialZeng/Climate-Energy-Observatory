"""Build equal-angle cells with 16 valid OISST subcells throughout and an unbroken JMA series."""
import numpy as np
import csv,hashlib
from pathlib import Path
from cobeprep import months
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lats=np.arange(-29.5,30)
area=(6371.0088**2*np.pi/180*(np.sin(np.radians(lats+.5))-np.sin(np.radians(lats-.5))))[:,None]*np.ones((1,360))
def combine():
 vals=[];wg=[];check=[]
 phi=np.arange(-29.875,30,.25)
 wc=np.cos(np.deg2rad(phi)).reshape(1,60,4,1)
 wc=wc/wc.sum(axis=2,keepdims=True)
 for k in range(23):
  p=Path('oi/%02d.npy'%k)
  z=np.load(p)[:,60:300,:]
  assert z.shape==(24 if k<22 else 14,240,1440)
  u=z.reshape(len(z),60,4,360,4)
  ok=(u!=-32768).all(axis=(2,4))
  a=u.sum(axis=(2,4),dtype='i4')
  v=(u.sum(axis=4)*wc).sum(axis=2)/4
  v[~ok]=-32768;a[~ok]=-100000
  vals.append(a);wg.append(v);check.append([k,digest(p)])
 with open('oi.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['block','sha256']);w.writerows(check)
 o=np.concatenate(vals)[4:]
 v=np.concatenate(wg)[4:]
 j=np.load('cobe.npy')
 assert o.shape==j.shape==(538,60,360)
 keep=(o!=-100000).all(axis=0)&(j!=999).all(axis=0)
 print('joint',keep.sum(),area[keep].sum(),'partial',((o==-100000).any(axis=0)&(o!=-100000).any(axis=0)).sum())
 np.savez_compressed('matched.npz',o=o[:,keep],j=j[:,keep],keep=keep,weighted=v[:,keep].astype('f4'))
def load():
 z=np.load('matched.npz')
 return z['o'],z['j'].astype('i4'),z['keep'],z['weighted']
def margin(x,base):
 return x.astype('i4')*30-x[base:base+360].reshape(30,12,-1).sum(axis=0,dtype='i4').max(axis=0)
if __name__=='__main__':
 combine()
 o,j,mask,w=load()
 for base in (0,108):
  m=np.minimum(margin(o,base),margin(j,base)*160)
  for L in [12,18,24,36]:
   vals=[]
   for t in range(base+360+L-1,538):
    low=m[t-L+1:t+1].min(axis=0)
    a=area[mask][low>0].sum()
    vals.append((a,months[t],area[mask][low>4800].sum(),(low>0).sum()))
   print('peak',base,L,max(vals),'last',vals[-1])
   if L==12:print([(v[1],int(v[0]))for v in vals if v[1].endswith('12')])
