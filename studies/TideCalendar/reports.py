from pathlib import Path
import re,csv,hashlib,time
from decimal import Decimal as D
from ingest import out
def parse(s,yr,m):
 assert ('%d年%2d月 潮汐概況'%(yr,m)) in s
 rows=re.findall(r'<tr align="right">(.*?)</tr>',s,re.S);data={}
 for row in rows:
  td=re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)
  if len(td)<2:continue
  place=''.join(td[0].split());value=td[1].strip();data[place]=value
 return data
if __name__=='__main__':
 import requests
 base=Path('months');base.mkdir(exist_ok=True)
 s=requests.Session();q=[]
 for y,m in [(2025,12)]+[(2026,m)for m in range(1,12)]:
  p=base/('%d%02d.html'%(y,m));url=f'https://www.data.jma.go.jp/kaiyou/db/tide/gaikyo/index.php?year={y}&month={m:02d}&koumoku=kencho'
  if not p.exists():
   a=s.get(url,timeout=25);a.raise_for_status();p.write_bytes(a.content);time.sleep(.4)
  z=parse(p.read_text(),y,m)['釧路'];print(y,m,z,flush=True)
  q.append((y,m,int(D(z.strip('* '))*10),int('*'in z),url,hashlib.sha256(p.read_bytes()).hexdigest()))
 out('continuation','year month mm star url sha256',q)
