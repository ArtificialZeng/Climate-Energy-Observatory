"""Recount from grouped, location-free data or regenerate from UNEP's pinned download."""
import sys,csv,zipfile,io,hashlib,datetime,json
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parent
DIGEST="79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a"
COLUMNS=['country_group','feedback','sector','span','named_span','days','pre24','post25','pre25','post26','pre25_named','post26_named','pre25_insert','post26_other','pre25_s2','post26_no_s2','pre25_og','post26_og','post26_all','post26_h2','pre25_q3','post26_q3','post26_families','pre25_janoct']
def generate(path):
 raw=Path(path).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=DIGEST:raise SystemExit('Different vintage. Archive this release and rerun as a new cohort.')
 z=zipfile.ZipFile(io.BytesIO(raw))
 def table(k):return list(csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_'+k+'.csv'),encoding='utf-8-sig')))
 s,p=table('sources'),table('plumes')
 assert len(s)==len({x['source_id'] for x in s})==4445
 assert len(p)==len({x['id_plume'] for x in p})==32685
 assert sum(i['notified']=='True' for i in p)==9907
 assert sum(i['notified']=='True' and not i['source_id'] for i in p)==8
 assert all(i['source_id'] for i in p if i['notified']=='True' and i['plume_date_utc'][:4] in ('2025','2026'))
 src={x['source_id']:x for x in s if x['notified']=='Yes'}
 assert {i['source_id'] for i in p if i['notified']=='True' and i['source_id']}==set(src)
 assert len(src)==2397
 by=defaultdict(list)
 for i in p:
  if i['source_id'] in src:by[i['source_id']].append(i)
 countries=Counter(x['country'] for x in src.values())
 def span(a):
  if not a:return 0
  return (datetime.date.fromisoformat(max(a))-datetime.date.fromisoformat(min(a))).days
 c=Counter()
 for k,events in by.items():
  x=src[k]
  def days(start='0000',end='9999',which='any'):
   return {r['plume_date_utc'][:10] for r in events if start<=r['plume_date_utc'][:10]<end and
      (which=='all' or r['notified']=='True') and
      (which!='named' or r['plume_name']) and
      (which!='entered' or r['insert_date']<'2026') and
      (which!='s2' or r['satellite']=='Sentinel-2 - ESA') and
      (which!='other' or r['satellite']!='Sentinel-2 - ESA') and
      (which!='og' or r['sector']=='Oil and Gas') and
      (which!='independent' or r['satellite'] not in prior)}
  prior={r['satellite'] for r in events if r['notified']=='True' and r['plume_date_utc'][:4]=='2025'}
  def a(f='any'):return len(days('2025','2026',f))
  def b(f='any'):return len(days('2026','2026-11',f))
  families={r['satellite'] for r in events if r['notified']=='True' and '2026'<=r['plume_date_utc']<'2026-11'}
  c[(x['country'] if countries[x['country']]>=40 else 'Other countries',x['feedback'], 'Oil and Gas' if x['sector']=='Oil and Gas' else 'Other',span(days()),span(days(which='named')),len(days()),len(days('2024','2025')),len(days('2025','2025-11')),a(),b(),a('named'),b('named'),a('entered'),b('independent'),a('s2'),b('other'),a('og'),b('og'),b('all'),len(days('2026-07','2026-11')),len(days('2025','2025-10')),len(days('2026','2026-10')),len(families),len(days('2025','2025-11')))]+=1
 return [list(t)+[cnt] for t,cnt in sorted(c.items())]
def load():
 with (ROOT/'groups.csv').open(encoding='utf8',newline='') as f:
  rows=list(csv.reader(f))
 assert rows[0]==COLUMNS+['sources']
 return [r[:3]+list(map(int,r[3:])) for r in rows[1:]]
def summary(rows):
 records=[dict(zip(COLUMNS,r[:-1])) for r in rows for _ in range(r[-1])]
 def cohort(a,b,data=records,cut=10):
  total=sum(r[b] for r in data)
  ret=[]
  for group in [lambda v:v>=cut,lambda v:1<v<cut,lambda v:v==1]:
   sub=[r for r in data if group(r[a])]
   hit=[r for r in sub if r[b]>0]
   ret.append([len(sub),len(hit),sum(r[b] for r in sub),total,sum(r['feedback']=='No' for r in hit)])
  return ret
 m={}
 for title,a,b in [('main','pre25','post26'),('2024 to 2025','pre24','post25'),('named only','pre25_named','post26_named'),('entered by Dec 31','pre25_insert','post26'),('Jan to Oct both','pre25_janoct','post26'),('oil and gas plume','pre25_og','post26_og'),('any later plume','pre25','post26_all'),('July to October','pre25','post26_h2'),('through September','pre25','post26_q3'),('new sensor family at source','pre25','post26_other'),('S2 to non-S2','pre25_s2','post26_no_s2')]:
  m[title]=cohort(a,b)
 for cut in (3,5,15,20):m['cut '+str(cut)]=cohort('pre25','post26',cut=cut)
 m['without Turkmenistan']=cohort('pre25','post26',[r for r in records if r['country_group']!='Turkmenistan'])
 m['at least two follow-up sensors']=sum(r['pre25']>=10 and r['post26_families']>=2 for r in records)
 for field in ('span','named_span'):
  for span in (0,90,180,365,730):
   sub=[r for r in records if r[field]>=span]
   m[field+str(span)]=[len(sub),sum(r['days'] for r in sub),dict(Counter(r['feedback'] for r in sub))]
 assert sum(r['pre25']>0 for r in records)==975
 assert m['main']==[[50,40,708,3558,22],[283,141,654,3558,96],[642,99,167,3558,86]]
 return m
if __name__=='__main__':
 if not __debug__:sys.exit("Enable assertions")
 rows=load()
 if len(sys.argv)>1: assert generate(sys.argv[1])==rows
 m=summary(rows)
 assert m==json.loads((ROOT/'results.json').read_text())
 print('Reproduced',len(m),'contrasts. Order is 10+, 2 to 9, 1.')
 print('[sources, returning, follow-up source-days, all follow-up source-days, returning with no feedback]')
 for k,v in m.items():print(k,v)
