"""Generate an alternative reference and annual cycle sizes from matched cells."""
from pair import load
import numpy as np
o,j,keep,w=load()
def yearly(v,scale):
 u=v[:360].reshape(30,12,-1).sum(axis=0,dtype='i4')*scale
 return (np.ptp(u,axis=0),v[360:]*(30*scale)-u[np.arange(178)%12])
ao,mo=yearly(o,1);aj,mj=yearly(j,160)
z=np.load('departures.npz')
assert (mo>=z['o']).all() and (mj>=z['j']).all()
np.savez_compressed('cycles.npz',ampO=ao,ampJ=aj,season=np.minimum(mo,mj))
