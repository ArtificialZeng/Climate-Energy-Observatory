"""Local monthly, same-calendar-month extremes. Positive gaps mean above the old maximum."""
import csv,collections,itertools,gzip
from ingest import out
def month(t):return '%d-%02d'%(t//12,t%12+1) if t is not None else ''
def rows(fn):
 with open(fn+'.csv')as f:return list(csv.DictReader(f))
def peak(w,first,span=30,sign=1):
 p=[[(v*sign,t)for t,v in w.items() if first<=t//12<first+span and t%12==m]for m in range(12)]
 if not all(p):return None
 return [max(L)[0] for L in p],min(map(len,p)),sum(map(len,p))
def runs(w,first=1961,span=30,year=2025,sign=1,allmonths=False):
 z=peak(w,first,span,sign)
 if not z:return None
 hi,n,total=z
 if allmonths:hi=[max(hi)]*12
 a=(first+span)*12;b=12*(year+1)
 v={t:x*sign-hi[t%12] for t,x in w.items() if a<=t<b}
 groups=[list(q)for on,q in itertools.groupby(range(a,b),lambda t:v.get(t,0)>0) if on]
 best=max(groups,key=len,default=[])
 tail=groups[-1] if groups and b-1==groups[-1][-1] else []
 return [n,total,len(v),sum(u>0 for u in v.values()),len(best),month(best[0] if best else None),month(best[-1]if best else None),min((v[t]for t in best),default=''),len(tail)]
def read_jp():
 q=collections.defaultdict(dict);lost=collections.defaultdict(dict)
 for r in rows('jpseries'):
  k=r['code'];t=int(r['year'])*12+int(r['month'])-1;h=int(r['mm']);f=int(r['missingHours'])
  if h!=9999:q[k][t]=h;lost[k][t]=f
 return q,lost
def read_ps():
 ps={int(r['id']):r for r in rows('station')if r['qc']=='N'}
 d=collections.defaultdict(dict);lost=collections.defaultdict(dict)
 for line in gzip.open('record.csv.gz','rt'):
  if line.startswith('id,'):continue
  i,y,m,h,md,f=map(int,line.split(','))
  if i not in ps or h==-99999 or f or md==99:continue
  d[i][12*y+m-1]=h;lost[i][12*y+m-1]=md
 return d,lost,ps
header='code name min_per_month baseline_observed followup_observed above longest start end margin_mm tail'
def main():
 q,lost=read_jp();names={r['code']:r['name']for r in rows('japan')};w=q['KR']
 ps,miss,info=read_ps()
 for file,data,ref in [('jma',q,names),('psmsl',ps,{i:t['name']for i,t in info.items()})]:
  for sign in [1,-1]:
   z=[]
   for i,s in data.items():
    r=runs(s,sign=sign)
    if r and r[0]>=27:z.append([i,ref[i],*r])
   z.sort(key=lambda x:(-x[6],x[0]))
   print(file,sign,len(z),sum(x[4]==420 for x in z),sum(x[4]>0 for x in z),z[:3])
   out(file+('high' if sign==1 else 'low'),header,z)
 z=[]
 for start in range(1947,1982):
  for length in [10,20,30]:
   r=runs(w,start,length)
   z.append([start,start+length-1,length,*r])
 out('sweep','start_year end_year length '+header.split('name ')[-1],z)
 for rule,v in [('all',999),('no gaps',0),('up to 24 hours',24),('up to 72 hours',72)]:
  print(rule,runs({t:y for t,y in w.items()if lost['KR'][t]<=v}))
 mths=[t for t in range(12*1994+11,2026*12)]
 print('hours missing',sum(lost['KR'][t]>0 for t in mths),sum(lost['KR'][t]for t in mths),max(lost['KR'][t]for t in mths))
 print('all months',runs(w,allmonths=True))
 print('filled hist months by year',[(y,sum(k//12==y for k in w))for y in range(1961,1991)if sum(k//12==y for k in w)<12])
if __name__=='__main__':main()
