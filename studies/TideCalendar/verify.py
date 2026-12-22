"""Cross-check the national screen and every reported value with independent grouping and joins."""
import hashlib,sys,gzip,csv,sqlite3,re,collections,calendar
from pathlib import Path
from html.parser import HTMLParser
def read(n):return list(csv.DictReader(open(n+'.csv')))
d=sqlite3.connect(':memory:')
d.executescript('create table x(s text,y int,m int,v int,h int,primary key(s,y,m));')
with gzip.open('history.csv.gz','rt')as f:
 rd=csv.reader(f);next(rd);d.executemany('insert into x values(?,?,?,?,?)',rd)
d.execute('create view base as select s,m,count(*) as n,max(v)as hi,min(v)as lo from x where y between 1961 and 1990 group by s,m')
names={r['code']:r['name'] for r in read('japan')};assert len(names)==90
qual=dict(d.execute('select s,sum(n)from base group by s having count(*)=12 and min(n)>=27'))
assert len(qual)==32
for mode,flag in [('high','v>hi'),('low','v<lo')]:
 stats=read('jma'+mode);assert {r['code']for r in stats}==set(qual)
 for r in stats:
  k=r['code']
  assert int(r['baseline_observed'])==qual[k]
  hits=list(d.execute('select 12*y+m,('+flag+') from x join base using(s,m) where s=? and y>=1991 order by y,m',(k,)))
  seq=collections.Counter(t-j for j,t in enumerate(t for t,b in hits if b))
  assert (len(hits),sum(b for t,b in hits),max(seq.values(),default=0))==tuple(int(r[f])for f in ['followup_observed','above','longest'])
assert sum(r['baseline_observed']=='360'and r['followup_observed']=='420'for r in read('jmahigh'))==4
published=read('bulletins')
for r in published:
 k=r['code'];y,m,v=map(int,[r['year'],r['month'],r['mm']])
 if y==2025:assert d.execute('select v from x where s=? and y=? and m=?',(k,y,m)).fetchone()==(v,)
 else:d.execute('insert into x values(?,?,?,?,?)',(k,y,m,v,-int(r['starred'])))
def audit(k):
 t=list(d.execute("select printf('%04d-%02d',y,m),v,hi,v-hi,h from x join base using(s,m) where s=? and (y between 1995 and 2025 or y=1994 and m>=12 or y=2026 and m<=11) order by y,m",(k,)))
 assert len(t)==384
 assert [(r['month'],int(r['mean_mm']),int(r['old_high_mm']),int(r['gap_mm']),int(r['flagged']))for r in read('months')if r['code']==k and r['month']>='1994-12']==[(m,v,u,g,int(h!=0))for m,v,u,g,h in t]
 assert min(z[3]for z in t)=={'HN':12,'KR':18}[k] and min(z[3]for z in t)>0
 assert d.execute('select count(*)from x join base using(s,m) where s=? and y<1961 and v>hi',(k,)).fetchone()==(0,)
 for r in read('baselines'):
  if r['code']!=k:continue
  first=int(r['first']);last=int(r['last'])
  x=d.execute('''select count(*),sum(v>b),max(case when v<=b then 12*y+m else 0 end) from x join (select m,max(v) b from x where s=? and y between ? and ? group by m)using(m) where s=? and 12*y+m>=?''',(k,first,last,k,max(1994*12+12,12*(last+1)+1))).fetchone()
  assert (x[0],x[1],min(x[0],2026*12+11-x[2]))==tuple(int(r[f])for f in ['tested','passed','tail'])
 print(k,len(t),'months, margin',min(x[3]for x in t),'mm, flags',sum(bool(x[4])for x in t))
for k in ['HN','KR']:audit(k)
assert d.execute("select v-hi from x join base using(s,m) where s='KR' and y=1994 and m=11").fetchone()==(-10,)
alt=read('alternate')
for k,n in [('HN',365),('KR',372)]:
 a=[r for r in alt if r['code']==k and r['origin']=='PSMSL'];assert len(a)==n
 for r in a:assert d.execute('select v from x where s=? and y=? and m=?',(k,r['year'],r['month'])).fetchone()==(int(r['total']),)
for typ,n in [('UH-FD',381),('UH-RQ',347)]:
 q=[(int(r['year']),int(r['month']),int(r['total'])/int(r['count']))for r in alt if r['origin']==typ]
 g=[v-max(b for yy,mm,b in q if 1961<=yy<=1990 and mm==m)for y,m,v in q if y*12+m>=1994*12+12]
 assert len(g)==n and round(min(g),3)==17.032
if '--raw'in sys.argv:
 for r in read('sources'):assert hashlib.sha256(Path(r['name']).read_bytes()).hexdigest()==r['sha256']
 for k in names:
  file=Path('jma',k+'.txt');assert hashlib.sha256(file.read_bytes()).hexdigest()==next(r['sha256']for r in read('japan') if r['code']==k)
  wanted=[]
  for ln in file.read_text().splitlines():
   y=int(ln.split()[-2])
   if y<1961 and k not in ('HN','KR'):continue
   for j in range(12):
    # Parse each pair by whitespace, retaining fixed-width fallback for touching fields.
    p=ln[9*j:9*(j+1)].split()
    if len(p)!=2:p=ln[9*j:9*j+5],ln[9*j+5:9*j+9]
    v,h=map(int,p)
    if v!=9999:wanted.append((y,j+1,v,h))
  assert list(d.execute('select y,m,v,h from x where s=? and y<=2025 order by y,m',(k,)))==wanted
 for r in published:
  p=Path('months',r['year']+r['month'].zfill(2)+'.html')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  s=''.join(re.sub('<[^>]+>',' ',p.read_text()).split())
  token=names[r['code']]+('*'if int(r['starred'])else '')+('%.1f'%(int(r['mm'])/10))
  assert s.count(token)==1 and r['year']+'年'+r['month']+'月潮汐概況'in s
 print('All 90 station files and 12 monthly reports checked.')
print('Verified national screen, thresholds, paired months, 82 moving baselines and coverage checks.')
