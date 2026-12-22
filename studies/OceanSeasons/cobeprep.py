"""Read fixed-width JMA values in tenths of a degree. Preserve the exact grid."""
import numpy as np
from pathlib import Path
months=[f'{y}{m:02}'for y in range(1982,2027)for m in range(1,13)if(y,m)<=(2026,10)]
def parse(code):
 x=Path(f'jma/{code}.txt').read_bytes().splitlines()
 assert len(x)==(362 if code.startswith('norm')else 181)
 yy,mm=map(int,x[0].split())
 assert mm==int(code[-2:])and yy==(9999 if code.startswith('norm')else int(code[:4]))
 r=x[61:121]
 assert all(len(i)==1080 for i in r)
 z=np.frombuffer(b''.join(r),dtype='S3').astype('int16').reshape(60,360)[::-1]
 assert ((z==999)|((z>=-22)&(z<=430))).all()
 return z
def grid():
 a=np.stack([parse(k)for k in months])
 assert a.shape==(538,60,360)
 return a
if __name__=='__main__':
 a=grid();np.save('cobe.npy',a);mask=(a!=999).all(axis=0)
 print('complete',mask.sum(),'partial',((a!=999).any(axis=0)&~mask).sum())
 norm=np.stack([parse('norm%02d'%i)for i in range(1,13)])
 for begin in [0,108]:
  threshold=a[begin:begin+360].astype('i4').reshape(30,12,60,360).sum(axis=0).max(axis=0)
  if begin:
   dif=norm[:,mask]-(a[108:468].reshape(30,12,60,360).mean(axis=0)[:,mask])
   print('normal comparison tenths',np.percentile(abs(dif),[50,95,99,100]))
  lat=np.arange(-29.5,30);area=np.cos(np.deg2rad(lat))[:,None]*12364
  print('first',months[begin])
  hi=[]
  for end in range(begin+371,len(a)):
   diff=a[end-11:end+1].min(axis=0).astype('i4')*30-threshold
   val=np.sum(area*(mask&(diff>0)))/1e6
   hi.append((round(val,3),months[end]))
   if months[end][-2:]=='12' or end==537:print(months[end],round(val,3),round(np.sum(area*(mask&(diff>30)))/1e6,3))
  print('top',sorted(hi,reverse=True)[:4])
