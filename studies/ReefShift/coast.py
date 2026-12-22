"""Clip Natural Earth land at 1:10m to the study viewport. No external tile service."""
import shapefile,shapely as sh,json,hashlib
from shapely.geometry import shape
from pathlib import Path
url='https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip'
s=shapefile.Reader('land.zip')
window=sh.box(140.7,-25.34,154.45,-9.62)
result=[]
def append(p):
    if p.is_empty:return
    if p.geom_type=='Polygon':
        if p.area>0.001:
            result.append([[round(x,4),round(y,4)]for x,y in p.exterior.coords])
    elif hasattr(p,'geoms'):
        for q in p.geoms:append(q)
for g in s.iterShapes():
    if not sh.intersects(sh.box(*g.bbox),window):continue
    cut=sh.clip_by_rect(shape(g.__geo_interface__),*window.bounds)
    append(cut.simplify(.014,preserve_topology=True))
Path('land.json').write_text(json.dumps(result,separators=(',',':')))
print(len(result),sum(map(len,result)),hashlib.sha256(Path('land.zip').read_bytes()).hexdigest())
