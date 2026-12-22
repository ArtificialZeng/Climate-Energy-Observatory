"""Separate verification via SQLite, exact integer scaling and a subset dynamic program."""
from pathlib import Path
import csv,datetime as dt,gzip,sqlite3,math,sys
def read(k):
 with open(k+'.csv')as f:return list(csv.DictReader(f))
def duration(k):
 t=dt.date.fromisoformat(k+'-01');return ((t+dt.timedelta(days=32)).replace(day=1)-t).days
def near(x,y):assert abs(float(x)-float(y))<.00000055,(x,y)
def permcount(s,w,level,eq):
 # Recursive count via unused wind-month sets, without any sorting.
 from functools import lru_cache
 @lru_cache(None)
 def rec(mask):
  i=mask.bit_count()
  if i==12:return 1
  return sum(rec(mask|(1<<j)) for j in range(12) if not mask>>j&1 and s[i]+w[j]>=level+int(not eq))
 return rec(0)
def checks():
 con=sqlite3.connect(':memory:')
 con.execute('create table obs(ver text, line int, place text, period text, fuel text, g int, primary key (ver,place,period,fuel))')
 for ver in ['annual','old','new']:
  with gzip.open(ver+'.csv.gz','rt')as f:
   r=csv.reader(f);next(r);con.executemany('insert into obs values(?,?,?,?,?,?)',([ver]+row for row in r))
 con.execute('create view matrix as select ver,place,period,max(case fuel when "Wind" then g end) w,max(case fuel when "Solar" then g end) s,max(case fuel when "Wind and solar" then g end) a,max(case fuel when "Hydro" then g end) h,max(case fuel when "Total generation" then g end) z from obs group by ver,place,period')
 cols=['Wind','Solar','Wind and solar','Hydro','Total generation']
 scale=math.lcm(28,29,30,31)
 for ver in ['old','new']:
  raw=con.execute("select period,w,s,a,h,z from matrix where ver=? and place='World' order by period",(ver,)).fetchall()
  periods=[r[0]for r in raw]
  assert periods==['%04d-%02d'%(2019+i//12,i%12+1)for i in range(94)]
  perday=[scale//duration(t)for t in periods]
  rates=[[v*m for v in r[1:]]for r,m in zip(raw,perday)]
  records=[r for r in read('months')if r['release']==ver];assert len(records)==94
  for i,(z,r)in enumerate(zip(records,raw)):
   assert z['month']==r[0] and int(z['days'])==duration(r[0])
   assert tuple(int(z[k])for k in ('wind','solar','combined','hydro','total'))==r[1:]
   for k,v in zip(('wind_day','solar_day','combined_day','hydro_day'),rates[i]):near(z[k],v/scale)
  windows=[r for r in read('windows')if r['release']==ver]
  assert len({(r['metric'],r['end'])for r in windows})==len(windows)==249
  for r in windows:
   i=periods.index(r['end']);j=i-11
   ds=[duration(t)if r['metric']=='daily'else 1 if r['metric']=='total'else m[5]/100 for t,m in zip(periods,raw)]
   z=[m[3]/d for m,d in zip(raw,ds)];h=[m[4]/d for m,d in zip(raw,ds)]
   mx=max(h[:i+1]);lo=min(z[j:i+1])
   for k,q in zip(('floor','peak','gap','margin_pct'),(lo,mx,lo-mx,100*(lo/mx-1))):near(r[k],q)
   assert int(r['cleared'])==sum(a>mx for a in z[j:i+1])
   assert int(r['same_month'])==sum(z[b]>h[b]for b in range(j,i+1))
   assert r['start']==periods[j]and r['high']==periods[h.index(mx)] and r['low']==periods[z.index(lo,j)]
   assert (lo>mx)==(i==93 and r['metric']!='share')
  records=[r for r in read('alignment')if r['release']==ver];assert len(records)==83
  for i,r in enumerate(records):
   w,s,_,_,_=zip(*rates[i:i+12])
   obs=min(x+y for x,y in zip(w,s));best=min(a+b for a,b in zip(sorted(w),sorted(s,reverse=True)))
   assert r['end']==periods[i+11]
   assert (i==82)==(best==obs)==(r['optimal']=='1')
   assert r['solar_low']==periods[i+s.index(min(s))]and r['wind_high']==periods[i+w.index(max(w))]
   near(r['floor'],obs/scale);near(r['best'],best/scale)
   # Positive count at optimum and zero above it prove the optimum independently.
   assert permcount(s,w,best,True)>0 and permcount(s,w,best,False)==0
   assert int(r['count_above_hydro'])==permcount(s,w,max(k[3]for k in rates[:i+12]),False)
   assert int(r['count_at_least_floor'])==permcount(s,w,obs,True)
  assert w.index(max(w))==s.index(min(s))==1 and periods[-11]=='2025-12'
  for r in read('shifts'):
   if r['release']!=ver:continue
   x=w[-int(r['delay']):]+w[:-int(r['delay'])]
   v=[a+b for a,b in zip(s,x)]
   near(r['floor'],min(v)/scale)
   assert int(r['months_above'])==sum(a>max(k[3]for k in rates)for a in v)
  # Check each exclusion and hypothetical country substitution against the compressed rows.
  for label in ['exclusions','counter']:
   if label=='counter'and ver=='old':continue
   for r in read(label):
    if r.get('release',ver)!=ver:continue
    if label=='exclusions':
     names=r['omitted'].split(' + ')
     sub={t:(a,h)for t,a,h in con.execute('select period,sum(a),sum(h) from matrix where ver=? and place in ('+','.join('?'*len(names))+') group by period',[ver,*names])}
    else:
     sub={}
     for k,c in enumerate(['Wind and solar','Hydro']):
      result=con.execute("""select n.period,sum(n.g-o.g) from obs n join obs o using (period,place,fuel) where n.ver='new' and o.ver='old' and n.place!='World' and n.fuel=? and (n.place=? or ?='all matched') group by n.period""",(c,r['market'],r['market']))
      for t,v in result:sub.setdefault(t,[0,0])[k]=v
    pairs=[((a-sub.get(t,[0,0])[0])/d,(h-sub.get(t,[0,0])[1])/d) for t,_,_,a,h,_ in raw for d in [duration(t)if r['metric']=='daily'else 1]]
    peak=max(p[1]for p in pairs);low=min(p[0]for p in pairs[-12:])
    near(r['gap'],low-peak)
    assert sum(p[0]>peak for p in pairs[-12:])==int(r.get('clear',r.get('clear_record')))
  for r in read('controls'):
   if r['release']!=ver:continue
   # Apply annual adjustments to a second year-by-series matrix.
   levels={t:(w,s,a,h,z)for t,w,s,a,h,z in con.execute("select period,w,s,a,h,z from matrix where ver='annual' and place='World'")}
   sums={t:[sum(a[j]for a in raw if a[0].startswith(t))for j in range(1,6)]for t in levels}
   def curve(row):
    t=row[0];y=t[:4]if t[:4]in levels else r['factor_2026']
    def norm(j):
     v=row[j+1]
     if y in levels and r['method']!='raw':
      annual=levels[y][j];m=sums[y][j]
      if r['method']=='equal_gap':v+=(annual-m)/12
      else:v*=annual/m
     return v/(duration(t)if r['metric']=='daily'else 1)
    return (norm(2)if r['wind_solar']=='combined'else norm(0)+norm(1)),norm(3)
   a,h=zip(*map(curve,raw));near(r['gap'],min(a[-12:])-max(h));near(r['margin_pct'],100*(min(a[-12:])/max(h)-1))
  print(ver,'94 months, 249 windows, 83 assignment bounds and counts, alternatives verified')
 if '--raw'in sys.argv:
  for ver,src in zip(('old','new','annual'),sys.argv[2:],strict=True):
   with open(src,encoding='utf-8-sig',newline='')as f:
    q=csv.reader(f);header=next(q);idx={k:i for i,k in enumerate(header)};out=[]
    for line,fields in enumerate(q,2):
     t=fields[idx['Year' if ver=='annual'else 'Date']][:7]
     if not '2019'<=t<='2026-10':continue
     a=fields[idx['Area']];k=fields[idx['Electricity source']];v=fields[idx['Generation (TWh)']]
     if k not in cols+['Fossil','Demand','Coal']or not v:continue
     if a!='World'and (k=='Demand'or ver=='annual'or fields[idx['Area type']]!='Country or economy'):continue
     out.append((line,a,t,k,round(float(v)*1000)))
    assert con.execute('select line,place,period,fuel,g from obs where ver=? order by line',(ver,)).fetchall()==out
    print('Original source rows checked',ver,len(out))
if __name__=='__main__':checks()
