"""Verify the published monthly means against every daily OISST AVHRR file in selected months."""
import requests,datetime,calendar,time,hashlib,csv,threading,concurrent.futures
from pathlib import Path
import h5py
import numpy as np
from cobeprep import months
folder=Path('days');folder.mkdir(exist_ok=True)
base='https://noaa-cdr-sea-surface-temp-optimum-interpolation-pds.s3.amazonaws.com/data/v2.1/avhrr/'
ss=threading.local()
def get(k):
 path=folder/(k+'.nc')
 url=base+k[:6]+'/oisst-avhrr-v02r01.'+k+'.nc'
 if not path.exists():
  if not hasattr(ss,'s'):ss.s=requests.Session()
  for i in range(4):
   try:
    r=ss.s.get(url,timeout=32);r.raise_for_status()
    assert r.content[:4]==b'\x89HDF'
    tmp=path.with_suffix('.tmp');tmp.write_bytes(r.content);tmp.replace(path);break
   except Exception as e:
    if i==3:raise
    time.sleep(1+i)
 return [k,url,hashlib.sha256(path.read_bytes()).hexdigest()]
def run(code):
 t=months.index(code)+4
 values=np.load('oi/%02d.npy'%(t//24))[t%24,60:300,:]
 dates=[code+f'{d:02}'for d in range(1,1+calendar.monthrange(int(code[:4]),int(code[4:]))[1])]
 with concurrent.futures.ThreadPoolExecutor(5) as ex:hashes=list(ex.map(get,dates))
 out=[]
 for k in dates:
  with h5py.File(folder/(k+'.nc'))as h:
   a=h['sst']
   assert abs(float(np.asarray(a.attrs['scale_factor']).item())-.01)<1e-7
   assert a.shape==(1,1,720,1440) and h['lon'][0]==.125 and h['lat'][240]==-29.875
   out.append(a[0,0,240:480,:])
 x=np.stack(out);ok=(x!=-999).all(axis=0)
 assert np.array_equal(ok,values!=-32768)
 diff=np.abs(x[:,ok].sum(axis=0,dtype='i4')-len(dates)*values[ok].astype('i4'))/len(dates)
 print(code,len(dates),ok.sum(),float(diff.max()),int((diff>.500001).sum()),flush=True)
 with open('daily'+code+'.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['day','url','sha256']);w.writerows(hashes)
 assert diff.max()<=.500001 and ok.sum()==257062
if __name__=='__main__':
 for code in ('202402','201603','202404'):run(code)
