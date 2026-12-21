"""Build the standalone English/Chinese HTML from the checked aggregates."""
import csv,json,hashlib,zipfile,sys,shutil
from pathlib import Path
def table(s):
    with open(s+'.csv')as f:return list(csv.DictReader(f))
def num(r):
    return {k:float(v) if '.'in v else int(v)for k,v in r.items()if v and k not in ('sample','strata','measure')}
r={x['sample']+'/'+x['measure']:num(x)for x in table('rates')}
fields=['country_group'+(' + '+k if k else '')for k in ('','first_flag_quarter','last_plume_quarter','source_type_group')]
m={str(fields.index(x['strata']))+'/'+x['min_each']:num(x)for x in table('matched')if x['sample']=='zero_two' and x['strata']in fields}
w=[]
rows=table('window_groups')
for k in list(rows[0])[3:-1]:
    a={}
    for j in ('yes','no'):
        b=[x for x in rows if x['feedback'].lower()==j]
        a[j+'_n']=sum(int(t['n'])*int(t[k]) for t in b)
        a[j+'_total']=sum(int(t['n']) for t in b)
        a[j+'_pct']=100*a[j+'_n']/a[j+'_total']
    a['gap_pp']=a['yes_pct']-a['no_pct']
    w.append(a)
assert len(w)==5 and len(r)==28 and round(m['1/5']['gap_pp'],1)==-2.1
file=Path('MethaneSignals.html')
file.write_text(Path('story.html').read_text().replace('__DATA__',json.dumps(dict(r=r,m=m,w=w),separators=(',',':'))))
if '--bundle' in sys.argv:
    dest=Path(sys.argv[sys.argv.index('--bundle')+1])
    parts='audit.py sql_check.py windows.py publish.py story.html MethaneSignals.html groups.csv window_groups.csv rates.csv cells.csv matched.csv LICENSE-CC-BY-NC-SA.txt README.md README.zh-CN.md'.split()
    Path('SHA256SUMS').write_text(''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n'for p in parts))
    with zipfile.ZipFile(dest/'MethaneSignals-evidence.zip','w',zipfile.ZIP_DEFLATED)as z:
        for p in parts+['SHA256SUMS']:z.write(p)
    shutil.copy(file,dest/file.name)
print('Built',file,len(m),'selectable estimates')
