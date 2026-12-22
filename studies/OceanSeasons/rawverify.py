"""Original-file checks, alternative integer parsing and direct checks of the monthly summary."""
import csv,hashlib,datetime
from pathlib import Path
import numpy as np
def files(k):return list(csv.DictReader(open(k+'.csv')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 packed=np.load('departures.npz');y=packed['y'].astype(int);x=packed['x'].astype(int)
 jm=[]
 src=files('jma')
 assert len(src)==550
 for r in sorted(src,key=lambda x:x['month']):
  p=Path('jma/'+r['month']+'.txt');assert sha(p)==r['sha256']
  if r['month'].startswith('norm'):continue
  data=p.read_bytes().splitlines()
  i=len(jm)
  assert data[0].split()==[str(1982+i//12).encode(),str(i%12+1).encode()]
  # A second parse via Python int on the full tropical band, using the original line orientation.
  vals=np.fromiter((int(row[c:c+3]) for row in data[61:121] for c in range(0,1080,3)),dtype='int16',count=21600).reshape(60,360)
  jm.append(vals[::-1])
 jm=np.asarray(jm,dtype='i4')
 oi=[];valid=[]
 for idx,r in enumerate(files('oi')):
  p=Path('oi/%02d.npy'%idx);assert sha(p)==r['sha256']
  v=np.load(p)
  s=np.zeros((len(v),60,360),dtype='i4')
  ok=np.ones_like(s,dtype=bool)
  for a in range(4):
   for b in range(4):
    sub=v[:,60+a:300:4,b::4]
    ok&=sub!=-32768
    s+=sub
  valid.append(ok)
  oi.append(s)
 oi=np.concatenate(oi)[4:]
 mask=(jm!=999).all(axis=0)&np.concatenate(valid)[4:].all(axis=0)
 assert np.array_equal(np.argwhere(mask),np.column_stack((y,x)))
 departures=[]
 cycles=np.load('cycles.npz')
 for k,v,f in [('o',oi,1),('j',jm,160)]:
  z=v[:,y,x]
  assert np.all(z>0)and np.all(z<65000)
  ref=np.maximum.reduce([z[i:360:12].sum(axis=0)for i in range(12)])
  monthly=np.stack([np.sum(z[n:360:12],axis=0)*f for n in range(12)])
  assert np.array_equal(np.ptp(monthly,axis=0),cycles['amp'+k.upper()])
  departures.append(z[360:]*30*f-monthly[np.arange(178)%12])
  assert np.array_equal((z[360:]*30-ref)*f,packed[k])
 assert np.array_equal(np.minimum(*departures),cycles['season'])
 for row in files('controls'):
  if row['choice']=='record month' and row['extra_C']=='0.0':
   assert float(row['earlier_km2'])==float(row['later_km2'])==0
 print('Confirmed both departure arrays directly against 538 months of raw inputs')
if __name__=='__main__':main()
