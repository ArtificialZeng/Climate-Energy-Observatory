"""Project two RAPID v2024-2 NetCDF inputs onto a common seasonal grid.
This file prepares inputs only. No temporal contrasts or study verdicts.
Moat et al. (2026) doi:10.5285/5c39bf4e-5140-5546-e063-7086abc027bc.
"""
from pathlib import Path
import hashlib, datetime as dt
import h5py
import numpy as np
root=Path(__file__).resolve().parent
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  for block in iter(lambda:r.read(2**20),b''): h.update(block)
 return h.hexdigest()
def check_file(f,digest):
 if sha(f)!=digest:raise ValueError(f'Unexpected file {f}')
 return h5py.File(f,'r')
def project(g,s):
 assert g.attrs['Dataset_version']==s.attrs['Dataset_version']==b'v2024-2'
 assert np.array_equal(g['time_1m'][:],s['time_1m'][:])
 dates=[dt.date(1950,1,1)+dt.timedelta(days=float(t)) for t in s['time_1m'][8:]]
 assert [(t.year,t.month) for t in dates]==[(2004+(11+i)//12,(11+i)%12+1) for i in range(240)]
 area=g['area'][:]
 assert np.all(np.isfinite(area)) and np.min(area)>=0
 wet=area>0
 z=np.broadcast_to(g['depth'][:],wet.shape)[wet]
 col=np.broadcast_to(np.arange(wet.shape[0])[:,None],wet.shape)[wet]
 A=area[wet]
 def field(key):
  v=g[key][8:][:,wet].reshape(20,12,-1)
  assert np.isfinite(v).all()
  return v
 c=field('CT_1m')
 v=field('V_insitu_1m')
 e=field('V_ekman_1m')
 f=(col==0)
 w=(col>0)&(col<4)
 i=(col>=4)
 masks={'F':f,'W0':w&(z<=800),'W1':w&(z>800)&(z<=1100),
        'I0':i&(z<=800),'I1':i&(z>800)&(z<=1100),
        'L':(~f)&(z>1100)&(z<=1800),'D':(~f)&(z>1800)}
 assert np.all(np.sum(list(masks.values()),axis=0)==1)
 rows=['BEGIN AM01']
 for name,mask in [*masks.items(),('E',np.ones(A.shape,dtype=bool))]:
  vel=e if name=='E' else v
  mat=np.zeros((20,20))
  for m in range(12):
   # Both blocks are 20 years x wet cells. Each dot product uses one calendar month.
   x=vel[:,m,:][:,mask]*A[mask]
   y=c[:,m,:][:,mask]
   mat+=x@y.T
  mat=mat/(12*1e6)
  rows.append(name)
  for yr in np.rint(mat*10000).astype('int64'):
   rows.append(' '.join(map(str,yr)))
 h=s['heat_trans_1m'][8:]
 assert np.isfinite(h).all() and s['heat_trans_1m'].attrs['Units']==b'PW'
 rows.append('M')
 for year in h.reshape(20,12):
  rows.append(' '.join(map(str,np.rint(year*1000000).astype('int64'))))
 rows.append('END AM01')
 return ('\n'.join(rows)+'\n').encode()
if __name__=='__main__':
 with check_file(root/'grid.nc','92c1c50ec884bd69d4513c40cfd6e2d1ad3feb02c0febdb8775750e62422b626') as g,check_file(root/'v24.nc','80e5e2c84db7c4d3fd36a47d57f61469618afbffd977cd94dfedcd11fc8fffd4') as s:
  data=project(g,s)
 (root/'data.txt').write_bytes(data)
 print(len(data),sha(root/'data.txt'))
