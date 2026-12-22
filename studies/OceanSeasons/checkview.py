"""Audit all 16 interactive views against the original integer differences."""
import csv,numpy as np,json,base64
from pathlib import Path
s=Path('OceanSeasons.html').read_text().split('const DATA=')[1].split(';\n')[0]
data=json.loads(s)['views']
z=np.load('departures.npz')
lat=z['y'].astype(float)-29.5
weights=(np.pi*6371.0088/180)**2*np.sinc(1/360)*np.cos(np.radians(lat))
peak=np.minimum(z['o'],z['j'])
calendar=np.load('cycles.npz')['season']
assert np.all(calendar>=peak)and len(data)==16
def month(i):return '%04d-%02d'%(2012+i//12,i%12+1)
def unpack(k):
 r=np.unpackbits(np.frombuffer(base64.b64decode(k),dtype=np.uint8)).reshape(60,360)[::-1]
 arr=r[z['y'],z['x']]
 assert arr.sum()==r.sum()
 return arr
for name,v in data.items():
 rule,length,cut=name.split('-');L=int(length)
 x=(peak if rule=='peak' else calendar)>int(cut)*480
 t=np.cumsum(np.concatenate((np.zeros_like(x[:1]),x)),axis=0)
 q=t[L:]-t[:-L]==L
 series=[round(weights[m].sum())for m in q]
 assert series==v['series']
 masks=[]
 for i,start in enumerate([36,132]):
  j=max(range(start,start+25-L),key=series.__getitem__)
  d1,d2,km,n=v['peaks'][i]
  assert km==series[j]and n==q[j].sum()
  assert [d1,d2]==([month(j),month(j+L-1)]if n else ['',''])
  assert np.array_equal(unpack(v['ab'[i]]),q[j])
  masks.append(q[j])
 assert round(weights[masks[0]&masks[1]].sum())==v['overlap']
print('16 maps, 32 peaks and 2,624 area totals verified')
