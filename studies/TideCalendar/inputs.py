"""Extract the official fixed-width tables. Optional raw checks use original bytes on disk."""
import csv,hashlib,gzip,io,calendar,re
from pathlib import Path
from scan import rows,read_jp
from ingest import out
from jp_read import load
def save(name,cols,items):
 s=io.StringIO();w=csv.writer(s,lineterminator='\n');w.writerow(cols.split());w.writerows(items)
 Path(name+'.csv.gz').write_bytes(gzip.compress(s.getvalue().encode(),mtime=0))
def make():
 from reports import parse
 full=load();assert len(full)==110160
 save('history','code year month mm missingHours',(r for r in full if r[3]!=9999 and (r[1]>=1961 or r[0]in ['HN','KR'])))
 q=[];hashes=[]
 for r in rows('continuation'):
  y=int(r['year']);m=int(r['month']);p=Path('months/%d%02d.html'%(y,m))
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
  a=parse(p.read_text(),y,m)
  for k,label in [('HN','花咲'),('KR','釧路')]:
   text=a[label];v=round(float(text.strip('* '))*10)
   q.append([k,y,m,v,int('*'in text),r['url'],r['sha256']])
 out('bulletins','code year month mm starred url sha256',q)
 details=[]
 for i,n in [('HN','hn_metric.txt'),('KR','kr_metric.txt')]:
  for l in open(n):
   e,h,md,fl=l.split(';');t=int(float(e)*12)
   if int(h)==-99999 or int(fl) or int(md)==99:continue
   if 1994*12+11<=t<2026*12:details.append([i,t//12,t%12+1,'PSMSL',int(h),1])
 for typ,n in [('UH-RQ','dailyKR.csv'),('UH-FD','fdKR.csv')]:
  a={}
  for l in list(csv.reader(open(n)))[2:]:
   y,m,d=map(int,l[0][:10].split('-'))
   if y<1961 or y>2026 or l[1]in ['NaN','']:continue
   assert int(l[2])==350
   s=a.setdefault((y,m),{});assert d not in s;s[d]=int(l[1])
  for (y,m),v in sorted(a.items()):
   if set(v)==set(range(1,calendar.monthrange(y,m)[1]+1)):details.append(['KR',y,m,typ,sum(v.values()),len(v)])
 out('alternate','code year month origin total count',details)
 for n in ['hn_metric.txt','kr_metric.txt','dailyKR.csv','fdKR.csv','jpstations','kr0','HN.html','rlr_monthly.zip']:
  p=Path(n);url=p.with_suffix('.url').read_text().strip()if n!='rlr_monthly.zip'else 'https://psmsl.org/data/obtaining/rlr.monthly.data/rlr_monthly.zip'
  hashes.append((n,url,hashlib.sha256(p.read_bytes()).hexdigest()))
 out('sources','name url sha256',hashes)
if __name__=='__main__':make()
