"""Build the self-contained bilingual report from the checked summaries."""
import json,csv
from pathlib import Path
def rows(name):
    with open(name+'.csv',newline='')as f:return list(csv.DictReader(f))
def number(x):
    try:return float(x)if '.'in x else int(x)
    except ValueError:return x
records=rows('pairs')
def pair(sample,series,y):
    return {r['metric']:{k:number(v)for k,v in r.items()}for r in records if r['sample']==sample and r['series']==series and int(r['season2'])==y}
points=[[float(r['lat']),float(r['lon']),int(r['2024']),int(r['2025']),int(r['refs']),int(r['center'])]for r in rows('peak_centi')]
assert len(points)==4037
full=len(Path('day_dates.txt').read_text().splitlines())==8395
mode='daily' if full else 'weekly'
def subset(name):
    return [r for r in rows(name)if r['series']==mode and r['sample']=='reference'and r['threshold']=='8']
years=[int(r['hits'])for r in subset('seasons')]
assert len(years)==23
hist=next(r for r in subset('three_vs_twenty')if r['season3']=='2026')
payload=dict(land=json.loads(Path('land.json').read_text()),records=[pair(s,'daily',2025)for s in ('reference','touching','center')],points=points,full=full,years=years,adj=[pair('reference',mode,y)['8']for y in [2017,2025]],h={k:number(v)for k,v in hist.items()})
doc=Path('story.html').read_text().replace('__DATA__',json.dumps(payload,separators=(',',':'))).replace('__CODE__',Path('app.js').read_text())
Path('ReefShift.html').write_text(doc)
print('Built',len(doc),mode,len(points))
