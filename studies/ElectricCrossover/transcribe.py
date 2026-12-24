from pathlib import Path as P
import re,hashlib
root=P(__file__).resolve().parent
names={'O6':'October_2026','N6':'November_2026','N5':'November_2025','D5':'December_2025','O5':'October_2025','N4':'November_2024','D4':'December_2024'}
def read(stem,idx):
 page=(root/(stem+'.txt')).read_text().split('BATTERY ELECTRIC')[idx]
 rows={}
 for ln in page.splitlines():
  if not rows and not re.match('^ *Austria ',ln):continue
  m=re.match(r'^ *([a-zA-Z. ]+?) +([0-9].*)$',ln)
  if not m:continue
  name=m.group(1).strip().replace('EUROPEAN UNION','EU')
  ids=re.findall(r'(?<!\S)[0-9,ꟷ-]+(?=\s|$)',m.group(2))
  assert len(ids)==14,(name,ln)
  fields=[ids[k].replace(',','')for k in [0,8,12,1,9,13]]
  assert all(v.isdigit()for v in fields)
  rows[name]=fields
  if name=='EU':break
 assert len(rows)==28
 return rows
if __name__=='__main__':
 tables={}
 for key,stem in names.items():
  print(key,stem,hashlib.sha256((root/(stem+'.pdf')).read_bytes()).hexdigest())
  for idx in (1,2):
   if key+str(idx) in ['O62','N62','N51','D51','O52','N52','N41','D41','D52','D42','N61']:
    tables[key+str(idx)]=read(stem,idx)
 base=tables['O62']
 assert all(list(t)==list(base)for t in tables.values())
 rows=['BEGIN EV01','source country B P T prevB prevP prevT']
 for tag,t in tables.items():
  for country,vs in t.items():
   assert ' 'not in country,country
   rows.append(' '.join([tag,country,*vs]))
 rows.append('END EV01')
 data=('\n'.join(rows)+'\n').encode()
 print('bytes',len(data),'SHA256',hashlib.sha256(data).hexdigest())
 (root/'extract.txt').write_bytes(data)
