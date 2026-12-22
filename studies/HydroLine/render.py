from pathlib import Path
import csv,json
def rows(n):return list(csv.DictReader(open(n+'.csv')))
v={}
for label in ['old','new']:
 def collect(n):return [r for r in rows(n)if r['release']==label]
 months=collect('months')
 v[label]={'m':[[r['month'],int(r['days']),int(r['wind']),int(r['solar']),int(r['combined']),int(r['hydro']),int(r['total'])]for r in months],
 'a':[int(collect('alignment')[-1][k])for k in ['count_above_hydro','count_at_least_floor']],
 'e':[[r['omitted'],int(r['clear_record']),int(r['clear_concurrent'])]for r in collect('exclusions')if r['metric']=='daily' and r['omitted']in ['China','United States','Germany','China + United States']],
 'c':[float(r['margin_pct'])for r in collect('controls')if r['metric']=='daily'and r['factor_2026']=='2025'and r['method']=='proportional'and r['wind_solar']=='combined']}
 assert len(v[label]['e'])==4 and len(v[label]['c'])==1
Path('HydroLine.html').write_text(Path('template.html').read_text().replace('/*RAW*/',json.dumps(v,separators=(',',':'))))
