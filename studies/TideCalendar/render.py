from compare import *
import json
j,f=series()
data={}
for k in ['KR','HN']:
 a=j[k];flags=f[k]
 data[k]={'levels':[a.get(t) for t in range(12*1961,end+1)],'flags':[int(flags.get(t,0)!=0)for t in range(12*1961,end+1)]}
from pathlib import Path
Path('TideCalendar.html').write_text(Path('template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':'))))
