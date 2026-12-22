from freeze import read
from pathlib import Path
import json
def csvs(n):return list(read(n+'.csv'))
names={t['iso']:t['economy']for t in csvs('balance')if t['edition']=='2026'}
reg={t['iso']:t for t in csvs('selection')}
energy={(t['iso'],t['fuel']):t for t in csvs('energy_ratios')}
xls={(t['iso'],t['fuel']):t for t in csvs('excel_inputs')}
cases=[]
for a in csvs('replay'):
 i=a['iso'];row=reg[i];pieces=[]
 for j in range(1,1+int(row['terms'])):
  f=row['fuel'+str(j)];k=i,f;g=energy[k];r=xls[k]
  pieces.append([f,g['area'],r['name'],r['address'],float(row['offset23_'+str(j)]),float(g['g24']),float(g['g23']),float(g['g22'])])
 cases.append([i,names[i],a['basis'],float(a['gap23']),float(a['observed24']),float(a['replay24']),*[float(a[k])*1e6 for k in ('error','unchanged_error','prior_growth_error','two_years_prior_error')],pieces])
a=Path('trace.html').read_text().replace('@@cases@@',json.dumps(cases,separators=(',',':'),ensure_ascii=False).replace('</','<\\/'))
Path('FuelTrace.html').write_text(a)
