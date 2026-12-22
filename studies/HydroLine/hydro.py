"""Wind, solar and hydro. Work in GWh and exact rational numbers until export."""
import csv,gzip,calendar,math
from collections import defaultdict
from fractions import Fraction as F
from itertools import chain
S,W,A,H,T,D='Solar','Wind','Wind and solar','Hydro','Total generation','Demand'
def save(name,head,rows):
 with open(name+'.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(rows)
def val(x,k=6):return round(float(x),k)
def data(tag):
 x=defaultdict(lambda:defaultdict(dict))
 with gzip.open(tag+'.csv.gz','rt')as f:
  for r in csv.DictReader(f):
   p=x[r['market']][r['period']];s=r['series'];assert s not in p
   p[s]=int(r['GWh'])
 return x
mths=['%04d-%02d'%(y,m)for y in range(2019,2027)for m in range(1,13)if(y,m)<=(2026,10)]
days={k:calendar.monthrange(int(k[:4]),int(k[5:]))[1]for k in mths}
year=data('annual')['World']
def bestpair(a,b):return min(s+w for s,w in zip(sorted(a),sorted(b,reverse=True)))
def ways(solar,wind,target,inclusive=False):
 # Place each successive solar month from lowest to highest. Earlier used choices form a subset.
 n=1
 for i,s in enumerate(sorted(solar)):
  opts=sum(s+w>target or (inclusive and s+w==target)for w in wind)
  n*=max(0,opts-i)
 return n
def analyse():
 tracks=[];records=[];alignment=[];moves=[];tests=[];markets=[];annual=[];regions=[];twin=[];winners=[]
 for version in ['old','new']:
  db=data(version);a=db.pop('World')
  assert sorted(a)==mths and len(mths)==94
  def arr(k):return [a[t][k]for t in mths]
  def rates(k):return [F(a[t][k],days[t])for t in mths]
  def ratios(k):return [F(a[t][k],a[t][T])*100 for t in mths]
  assert max(abs(r[S]+r[W]-r[A])for r in a.values())<=1
  for t in mths:
   r=a[t];tracks.append([version,t,days[t],r[W],r[S],r[A],r[H],r[T],*[val(F(r[k],days[t])) for k in (W,S,A,H)],sum(t in v and T in v[t] for v in db.values())])
  for metric,f in [('total',arr),('daily',rates),('share',ratios)]:
   sw=f(A);hyd=f(H)
   for stop in range(12,95):
    end=stop-1;begin=stop-12
    lo=min(range(begin,stop),key=sw.__getitem__);hi=max(range(stop),key=hyd.__getitem__)
    records.append([version,metric,mths[begin],mths[end],mths[lo],mths[hi],val(sw[lo]),val(hyd[hi]),val(sw[lo]-hyd[hi]),val((sw[lo]/hyd[hi]-1)*100),sum(x>hyd[hi]for x in sw[begin:stop]),sum(x>y for x,y in zip(sw[begin:stop],hyd[begin:stop]))])
   for method in ['same_month','entire_series']:
    test=[x>(y if method=='same_month'else max(hyd)) for x,y in zip(sw,hyd)]
    j=max([-1]+[i for i,r in enumerate(test)if not r])+1
    winners.append([version,metric,method,mths[j]if j<94 else '',94-j,sum(test)])
  for stop in range(12,95):
   i=stop-12;ms=mths[i:stop];s=rates(S)[i:stop];w=rates(W)[i:stop];c=[x+y for x,y in zip(s,w)]
   target=max(rates(H)[:stop])
   opt=bestpair(s,w);ceiling=min(s)+max(w)
   assert min(c)<=opt<=ceiling
   alignment.append([version,ms[0],ms[-1],ms[s.index(min(s))],ms[w.index(max(w))],ms[c.index(min(c))],val(min(s)),val(max(w)),val(min(c)),val(opt),val(opt-min(c)),int(min(c)==opt),int(min(c)==ceiling),ways(s,w,target),ways(s,w,min(c),True)])
  for shift in range(12):
   z=[q+w[(k-shift)%12] for k,q in enumerate(s)]
   moves.append([version,shift,ms[z.index(min(z))],val(min(z)),val(min(z)-target),sum(v>target for v in z)])
  # Annual adjustments are illustrations. The ratios are specific to each source and year.
  ratio={};add={}
  for y in sorted(year):
   for k in (A,W,S,H,T):
    level=sum(a[t][k]for t in mths if t.startswith(y))
    yr=year[y][k]
    ratio[y,k]=F(yr,level);add[y,k]=F(yr-level,12)
    annual.append([version,y,k,level,yr,yr-level,val(ratio[y,k],9)])
  for method in ['raw','proportional','equal_gap']:
   for reference in (['none'] if method=='raw' else ['none','2024','2025']):
    def adjust(k,t):
     y=t[:4]if t[:4]in year else reference
     x=F(a[t][k])
     if method=='raw'or y=='none':return x
     return x*ratio[y,k]if method=='proportional'else x+add[y,k]
    for pieces in [False,True]:
     for metric in ['total','daily']:
      def scale(t):return days[t]if metric=='daily'else 1
      z={t:(adjust(W,t)+adjust(S,t) if pieces else adjust(A,t))/scale(t)for t in ms}
      h={t:adjust(H,t)/scale(t)for t in mths}
      lo=min(z,key=z.get);hi=max(h,key=h.get)
      tests.append([version,method,reference,'sum' if pieces else 'combined',metric,lo,hi,val(z[lo]),val(h[hi]),val(z[lo]-h[hi]),val((z[lo]/h[hi]-1)*100),sum(k>h[hi]for k in z.values())])
  # Recompute both records after deleting one complete country or a pair of large producers.
  full=[name for name,v in db.items()if all({A,H,T}<=v.get(t,{}).keys()for t in mths)]
  for omit in [[],['China','United States']]+[[i]for i in sorted(full)]:
   for metric in ['total','daily']:
    def residual(k,t):return F(a[t][k]-sum(db[market][t][k]for market in omit),days[t]if metric=='daily'else 1)
    z={t:residual(A,t)for t in ms};h={t:residual(H,t)for t in mths}
    lo=min(z,key=z.get);hi=max(h,key=h.get)
    markets.append([version,' + '.join(omit) or 'none',metric,lo,hi,val(z[lo]),val(h[hi]),val(z[lo]-h[hi]),sum(k>h[hi]for k in z.values()),sum(z[t]>h[t] for t in ms)])
  for scope,subset in [('all months',mths),('event plus 2024-07',['2024-07']+ms),('pair',['2024-07','2026-02'])]:
   ids=[name for name,v in db.items()if all({A,H,T}<=v.get(t,{}).keys()for t in subset)]
   for t in subset:
    regions.append([version,scope,t,len(ids),*[sum(db[i][t][k] for i in ids)for k in [A,H,T]],a[t][T]])
   if scope=='pair':
    for i in sorted(ids):twin.append([version,i,db[i]['2024-07'][H],db[i]['2026-02'][A],db[i]['2026-02'][A]-db[i]['2024-07'][H]])
 for name,head,rows in [
  ('months','release month days wind solar combined hydro total wind_day solar_day combined_day hydro_day markets_with_total',tracks),
  ('windows','release metric start end low high floor peak gap margin_pct cleared same_month',records),
  ('alignment','release start end solar_low wind_high sum_low solar_min wind_max floor best shortfall optimal ceiling count_above_hydro count_at_least_floor',alignment),
  ('shifts','release delay low floor gap months_above',moves),
  ('controls','release method factor_2026 wind_solar metric low high floor peak gap margin_pct months_above',tests),
  ('exclusions','release omitted metric low high floor peak gap clear_record clear_concurrent',markets),
  ('years','release year series sum_months annual difference ratio',annual),
  ('panels','release scope month n combined hydro generation world_generation',regions),
  ('pair','release market july2024_hydro feb2026_combined difference',twin),
  ('streaks','release metric rule start consecutive all_passes',winners)]:
  save(name,head,rows)
 print('Latest',records[-84],alignment[-1])
if __name__=='__main__':analyse()
