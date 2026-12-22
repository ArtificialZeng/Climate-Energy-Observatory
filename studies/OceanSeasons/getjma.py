import requests,csv,threading,time,concurrent.futures,hashlib,sys
from pathlib import Path
root='https://ds.data.jma.go.jp/gmd/goos/data/pub/JMA-product/cobe2_sst_glb_M/'
local=threading.local()
def get(k):
 key='Norm' if k.startswith('norm')else k[:4]
 uri=root+key+'/cobe2_sst_glb_M'+k+'.txt'
 path=Path('jma',k+'.txt')
 if not path.exists():
  if not hasattr(local,'s'):local.s=requests.Session()
  for i in range(4):
   try:
    response=local.s.get(uri,timeout=27)
    response.raise_for_status()
    r=response.content
    assert len(r.splitlines())==(362 if key=='Norm' else 181) and len(r.splitlines()[1])>=1080,(k,len(r),r[:25])
    path.with_suffix('.tmp').write_bytes(r);path.with_suffix('.tmp').replace(path)
    time.sleep(.15);break
   except Exception as e:
    if i==3:print('failed',k,e,flush=True);return
    time.sleep(2+i)
 return k,uri,hashlib.sha256(path.read_bytes()).hexdigest()
if __name__=='__main__':
 Path('jma').mkdir(exist_ok=True)
 keys=['norm%02d'%i for i in range(1,13)]+['%d%02d'%(y,m)for y in range(2026,1981,-1)for m in range(1,13)if(y,m)<=(2026,10)]
 if '--sample'in sys.argv:keys=['202401','norm01','198201','202610']
 with concurrent.futures.ThreadPoolExecutor(5)as pool:
  rows=[]
  for j,k in enumerate(pool.map(get,keys)):
   if k:rows.append(k)
   if j%50==0 or len(keys)<5:print(j,k[0]if k else 'fail',flush=True)
 if '--sample'not in sys.argv:
  assert len(rows)==len(keys)
  with open('jma.csv','w',newline='')as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['month','url','sha256']);w.writerows(rows)
