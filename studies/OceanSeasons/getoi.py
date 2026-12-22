from pathlib import Path
import numpy as np,icechunk,zarr,os,sys,time,hashlib,datetime as dt
url="https://data.source.coop/ocean-icechunks/noaa-oisst/oisst.icechunk"
snap="3F2QC3QCSFH8YBXVS01G"
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def openstore():
 zarr.config.set({'async.concurrency':12})
 r=icechunk.Repository.open(icechunk.http_storage(url))
 ss=r.readonly_session(snapshot_id=snap)
 assert str(ss.snapshot_id)==snap
 g=zarr.open_group(store=ss.store,mode='r',path='monthly',zarr_format=3,use_consolidated=False)
 a=g['sst_mean']
 assert a.shape==(542,1,720,1440) and a.attrs['scale_factor']==.01 and a.attrs['_FillValue']==-32768
 assert np.allclose(g['lat'][:],np.arange(-89.875,90,.25)) and np.allclose(g['lon'][:],np.arange(.125,360,.25))
 codes=[(dt.date(1981,9,1)+dt.timedelta(days=int(z))).strftime('%Y%m')for z in g['time'][:]]
 assert codes==[str(y)+str(m).zfill(2)for y in range(1981,2027)for m in range(1,13)if (1981,9)<=(y,m)<=(2026,10)]
 return a
def collect():
 a=openstore();Path('oi').mkdir(exist_ok=True)
 for k in list(range(22,-1,-1)):
  p=Path('oi/%02d.npy'%k)
  if p.exists():continue
  start=k*24;end=min(start+24,542)
  pieces=[]
  for y in [180,360]:
   for retry in range(4):
    try:
     block=a[start:end,0,y:y+180,:]
     assert block.shape==(end-start,180,1440)
     assert block.max()<=4500 and block.max()>2000 and ((block==-32768)|(block>=-230)).all()
     pieces.append(block);break
    except Exception as exc:
     print(k,y,type(exc),str(exc)[:180],flush=True)
     if retry==3:raise
     time.sleep(2+retry*2)
  raw=np.concatenate(pieces,axis=1)
  tmp=p.with_suffix('.tmp')
  with tmp.open('wb')as stream:np.save(stream,raw)
  tmp.replace(p);print(time.strftime('%H:%M:%S'),k,raw.shape,digest(p)[:15],flush=True)
if __name__=='__main__':collect()
