"""Export after-baseline anomalies only. One integer unit is 1/48,000 degree C."""
from pair import *
o,j,keep,w=load()
y,x=np.where(keep)
mask=np.load('oi/22.npy')[0,60:300]!=-32768
u=margin(o,0)[360:].astype('i4')
v=(margin(j,0)[360:]*160).astype('i4')
assert (u.shape==v.shape==(178,15456))
np.savez_compressed('departures.npz',y=y.astype('u1'),x=x.astype('<u2'),o=u,j=v,ocean=np.packbits(mask))
np.savez_compressed('joint.npz',y=y.astype('u1'),x=x.astype('<u2'),gap=np.minimum(u,v))
