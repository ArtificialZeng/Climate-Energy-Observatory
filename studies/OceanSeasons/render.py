"""Build the offline bilingual report and export its entire data view."""
import base64
from summarize import *
c=np.load('cycles.npz')
def compact(mask):
 return base64.b64encode(np.packbits(mask).tobytes()).decode()
data={'sea':compact(np.unpackbits(z['ocean']).reshape(240,1440)[::-1]),'views':{}}
rows=[]
for key,mat in [('peak',both),('calendar',c['season'])]:
 for L in [12,18]:
  seq=span(mat,0,len(mat),L)
  for plus in (0,10,20,50):
   cut=plus*480
   valid=seq>cut
   sums=valid@wt
   charts=[round(v)for v in sums]
   peaks=[];selected=[]
   for era,l,h in eras:
    i=l+int(sums[l:h-L+1].argmax())
    hit=valid[i]
    selected.append(hit)
    peaks.append([code(i)if hit.any()else '',code(i+L-1)if hit.any()else '',round(sums[i]),int(hit.sum())])
    rows.append([key,L,plus/100,era,*peaks[-1]])
   raster=np.zeros((60,360),np.uint8)
   for k,hit in enumerate(selected):raster[59-y[hit],x[hit]]+=1<<k
   assert np.count_nonzero(raster==3)==(selected[0]&selected[1]).sum()
   data['views'][f'{key}-{L}-{plus}']={'peaks':peaks,'overlap':round(wt[selected[0]&selected[1]].sum()),'series':charts,'a':compact(raster&1),'b':compact(raster>>1)}
write('display','reference months extra_C event start end area_km2 cells',rows)
Path('OceanSeasons.html').write_text(Path('story.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':'))))
