"""Calendar-month comparisons never join heights across different local datums."""
from scan import *
from fractions import Fraction
start=1994*12+11
end=2026*12+10
def key(r):return int(r['year'])*12+int(r['month'])-1
def series():
 j=collections.defaultdict(dict);flags=collections.defaultdict(dict)
 for r in csv.DictReader(gzip.open('history.csv.gz','rt')):
  k=r['code'];t=key(r);assert t not in j[k]
  j[k][t]=int(r['mm']);flags[k][t]=int(r['missingHours'])
 for r in rows('bulletins'):
  k=r['code'];t=key(r)
  if r['year']=='2025':assert j[k][t]==int(r['mm']);continue
  assert t not in j[k];j[k][t]=int(r['mm']);flags[k][t]=-int(r['starred'])
 return j,flags
def tables():
 q,flags=series()
 results=[];gaps=[];grids=[];bench=[];others=[];windows=[]
 for k in ('KR','HN'):
  w=q[k];hi,n,total=peak(w,1961);assert all(t in w for t in range(start,end+1))
  old= {t:v for t,v in w.items() if 1961<=t//12<=1990}
  for m in range(12):
   oldm=[(t,v)for t,v in old.items() if t%12==m];h=hi[m]
   t,v=min(((t,v)for t,v in w.items() if t>=start and t%12==m),key=lambda a:a[1])
   bench.append([k,m+1,len(oldm),h,'/'.join(str(t//12)for t,z in oldm if z==h),v,month(t),v-h])
  for t in range(start-1,end+1):
   h=hi[t%12];v=w[t];gaps.append([k,month(t),v,h,v-h,v-max(hi),flags[k][t]if t<2026*12 else '',int(flags[k][t]!=0)])
  for t in range(1961*12,1991*12):
   if t not in w:
    later=min(w[u]for u in range(start,end+1)if u%12==t%12)
    grids.append([k,month(t),hi[t%12],later,later-hi[t%12]])
  print(k,'full',[(s,runs(w,s))for s in [1961,1964,1971]][:1])
  for low in range(1951,1992):
   high=low+29
   b,nn,nt=peak(w,low)
   u=list(range(max(start,(high+1)*12),end+1));v=[w[t]-b[t%12]for t in u]
   passed=sum(a>0 for a in v);last=next((t for t in reversed(u)if w[t]<=b[t%12]),u[0]-1)
   windows.append([k,low,high,nn,nt,len(u),passed,end-last,month(last)if last>=u[0]else '',min(v)])
  for condition,old0 in [('anchor',old),('post_move',{t:v for t,v in old.items() if t>=1977*12+6}),('earlier_history',{t:v for t,v in w.items()if t<1991*12})]:
   b=[max(v for t,v in old0.items()if t%12==m)for m in range(12)]
   for rule in ['calendar','absolute','zero_gaps','plus20','plus50','plus100']:
    if condition!='anchor'and rule!='calendar':continue
    u=[t for t in range(start,end+1) if rule!='zero_gaps'or flags[k][t]==0]
    g={t:w[t]-(max(b)if rule=='absolute'else b[t%12])-(int(rule[4:])if rule.startswith('plus')else 0)for t in u}
    runs0=[list(z)for y,z in itertools.groupby(range(start,end+1),lambda t:g.get(t,0)>0)if y]
    results.append([k,condition,rule,len(old0),len(u),sum(a>0 for a in g.values()),min(g.values()),max((len(r)for r in runs0),default=0),sum(1 for _ in itertools.takewhile(lambda t:g.get(t,0)>0,range(end,start-1,-1)))])
  for origin in (['PSMSL','UH-RQ','UH-FD']if k=='KR'else ['PSMSL']):
   a={key(r):Fraction(int(r['total']),int(r['count'])) for r in rows('alternate')if r['code']==k and r['origin']==origin}
   s={t:v for t,v in a.items()if t>=start}
   if origin=='PSMSL':
    assert all(w[t]==v for t,v in s.items())
    others.append([k,origin,month(max(s)),len(s),end-start+1-len(s),len(s),'','exact agreement in mm'])
   else:
    b,n,nt=peak(a,1961)
    z=[v-b[t%12]for t,v in s.items()]
    others.append([k,origin,month(max(s)),len(s),end-start+1-len(s),sum(x>0 for x in z),round(float(min(z)),3),str(nt)+' baseline months with all days'])
 out('thresholds','code month n_old high_mm high_year low_mm low_date gap_mm',bench)
 out('months','code month mean_mm old_high_mm gap_mm allgap_mm hours_missing flagged',gaps)
 out('absent','code absent_month old_high_mm break_at_mm extra_mm',grids)
 out('checks','code baseline rule nold months passed margin_mm longest tail',results)
 out('baselines','code first last min_n n_old tested passed tail last_failure margin_mm',windows)
 out('archives','code source through count outside hits min_mm criterion',others)
if __name__=='__main__':tables()
