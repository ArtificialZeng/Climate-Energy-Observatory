import json
from freeze import read
from pathlib import Path
def pack(n,cols,ed=None):
 return [[t[c] for c in cols.split()]for t in read(n+'.csv')if not ed or t['edition']==ed]
def mix(n):return {t['iso']:t['economy']for t in read(n+'.csv')}
d={'balance':pack('balance','iso year territorial consumption transfer_raw subtraction negated_transfer gap opposite territorial_at consumption_at transfer_at','2026'),'names':{**mix('land'),**mix('balance')},'land':pack('land','iso start published24 published26 blue24 blue26 mean24 mean26 oscar24 oscar26 luce24 luce26'),'windows':pack('windows','start published blue mean neither_fixed'),'yearly':pack('yearly','year n over_002 over_1 opposite sum_abs','2026')}
Path('BalanceCheck.html').write_text(Path('template.html').read_text().replace('@@data@@',json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')))
