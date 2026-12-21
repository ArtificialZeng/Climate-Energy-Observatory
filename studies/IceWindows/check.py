from pathlib import Path
from datetime import date,timedelta
import calendar,csv,glob,os,statistics
os.chdir(Path(__file__).resolve().parent)
def save(n,rows):
 with open(n,'w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def months():
 v={(int(y),int(m),h.strip()):(float(e),float(a)) for f in glob.glob('monthly/*.csv')for y,m,s,h,e,a in list(csv.reader(open(f)))[1:]}
 rows=[]
 for end in range(1,12):
  for metric in (0,1):
   for weight in ['calendar','365','monthly']:
    series={}
    for y in range(1979,2027):
     k=[(y if m<=end else y-1,m,h) for m in range(1,13)for h in 'NS']
     if any(q not in v or v[q][metric]<0 for q in k):continue
     w={q:1 if weight=='monthly'else calendar.monthrange(2001 if weight=='365'else q[0],q[1])[1]for q in k}
     series[y]=sum(v[q][metric]*w[q] for q in k)/sum(w[q]for q in k if q[2]=='N')
    rank=sorted(series,key=series.get)
    if weight=='calendar'and end>=9:print(end,metric,len(rank),[(y,round(series[y],4))for y in rank[:5]])
    if weight=='calendar'and end==11:
     print('increase in both 2025 and 2026 that could close the gap',min(series[y]for y in rank if y<2023)-max(series[y]for y in (2025,2026)))
    rows.append(dict(end=end,metric=['extent','area'][metric],weight=weight,n=len(rank),**{'y'+str(i+1):r for i,r in enumerate(rank[:5])},gap=round(series[rank[4]]-series[rank[3]],6),recent=int(set(rank[:4])=={2023,2024,2025,2026})))
 save('monthly_ranks.csv',rows)
 print('windows yielding four lowest',[(m,[r['end']for r in rows if r['metric']==m and r['weight']=='calendar'and r['recent']])for m in ['extent','area']])
def daily():
 years=range(1989,2027)
 dat={(int(y),int(m),int(d),h):float(v)for h in 'NS'for y,m,d,v,*rest in list(csv.reader(open(h+'.csv')))[2:]if float(v)>=0}
 span=[(d.month,d.day)for d in (date(2001,1,1)+timedelta(n)for n in range(354))]
 assert span[-1]==(12,20)
 def rank(y,m,d,h):return 1+sum(dat[u,m,d,h]<dat[y,m,d,h]for u in years)
 rows=[]
 for y in years:
  both=sum(max(rank(y,m,d,h)for h in 'NS')<=5 for m,d in span)
  avg=statistics.mean(dat[y,m,d,'N']+dat[y,m,d,'S']for m,d in span)
  rows.append(dict(year=y,both=both,mean=round(avg,6)))
 print('top overlaps',sorted(rows,key=lambda t:-t['both'])[:4])
 print('lowest averages',sorted(rows,key=lambda t:t['mean'])[:5])
 save('dual.csv',rows)
if __name__=='__main__':months();daily()
