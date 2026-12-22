"""Validate portable outputs. With --raw, independently read Excel XML and original CSV files."""
from freeze import read,sha
import sys,csv,zipfile,re,xml.etree.ElementTree as ET
from decimal import Decimal as D
def verify_raw():
 from freeze import extract
 saved=[sha(f) for f in ('snapshots.csv','zenodo.csv')]
 extract()
 assert saved==[sha(f)for f in ('snapshots.csv','zenodo.csv')]
 names={t['source']:t['iso'] for t in read('names.csv')}
 tab={(t['edition'],t['iso'],t['year']):t for t in read('cells.csv')}
 labels={'Consumption Emissions':'consumption','Emissions Transfers':'transfers','Territorial Emissions':'territory','BLUE':'blue','LUCE':'luce','OSCAR':'oscar','H&C2023':'hc'}
 expected={(k,c)for k,t in tab.items() for c in labels.values()if t[c]}
 seen=set()
 for doc in read('originals.csv'):
  f=doc['file'];assert sha(f)==doc['sha256'],f
  with zipfile.ZipFile(f)as z:
   def xml(name):return ET.fromstring(z.read(name))
   strings=[''.join(v.text or ''for v in s.findall('.//{*}t'))for s in xml('xl/sharedStrings.xml')]
   path={v.get('Id'):v.get('Target')for v in xml('xl/_rels/workbook.xml.rels')}
   for sh in xml('xl/workbook.xml').find('{*}sheets'):
    title=sh.get('name')
    if title not in labels:continue
    col=labels[title];h=8 if f.startswith('land')else 12 if col=='territory'else 9
    p=path[next(v for k,v in sh.attrib.items()if k.endswith('}id'))];p=p[1:]if p.startswith('/')else 'xl/'+p
    index={}
    for r in xml(p).find('{*}sheetData'):
     num=int(r.get('r'))
     if num<h:continue
     vals={}
     for a in r.findall('{*}c'):
      v=a.findtext('{*}v')
      if not v:continue
      addr=a.get('r');letter=addr.rstrip('0123456789')
      if a.get('t')=='s':v=strings[int(v)].strip()
      elif a.get('t')not in (None,'n'):continue
      vals[letter]=(v,addr)
     if num==h:
      index={j:names[v]for j,(v,_) in vals.items()if v in names};continue
     y=vals.get('A',('',))[0].removesuffix('.0')
     if not y.isdigit()or not 1990<=int(y)<=2025:continue
     for j,i in index.items():
      if j not in vals:continue
      v,addr=vals[j];k=doc['edition'],i,y
      assert tab[k][col+'_at']==addr,(k,addr,title)
      assert abs(D(tab[k][col])-D(v))<D('1e-10'),(k,title,v)
      assert (k,col)not in seen
      seen.add((k,col))
  print(f,'matched')
 assert seen==expected,(len(seen),len(expected))
 print('Values, years, headers and cell addresses checked:',len(seen))
if __name__=='__main__':
 if '--raw'in sys.argv:verify_raw()
 rows=list(read('balance.csv'));op=list(read('opposite.csv'))
 assert len(rows)==16025 and len(op)==7
 pairs=set()
 for x in rows:
  t,c,v,a,b,d=map(lambda f:D(x[f]),'territorial consumption transfer_raw subtraction negated_transfer gap'.split())
  assert abs(c-t-a)<=D('.000001') and -v==b and abs(a-b-d)<=D('.000001')
  if a*b<0:pairs.add((x['edition'],x['iso'],x['year']))
 assert pairs=={(r['edition'],r['iso'],r['year'])for r in op}
 assert all(D(t['owid_catalog'])*D(t['negated_transfer'])<0 for t in op)
 one=[t for t in read('land.csv')if t['start']=='1990']
 for col in ('mean_flip','blue_flip'):assert {t['iso']for t in one if t[col]=='1'}=={'PRK','SWE'}
 assert set.intersection(*(set(t['economies'].split())for t in read('windows.csv')))=={'KAZ','UZB'}
 print('Verified',len(rows),len(op),len(one))
