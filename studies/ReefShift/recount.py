"""Independent check using only Python's standard library and the compressed matrices."""
from pathlib import Path
import csv,sys,gzip,math,io,statistics
from collections import defaultdict
from array import array
if not __debug__: raise SystemExit('Enable assertions')
def rows(filename):
    with open(filename,newline='') as f:return list(csv.DictReader(f))
def save(filename,data):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    if '--write' in sys.argv:Path(filename).write_text(s.getvalue())
    assert Path(filename).read_text()==s.getvalue(),filename
frame=rows('frame.csv')
dates=Path('day_dates.txt').read_text().splitlines()
weeks=Path('week_dates.txt').read_text().splitlines()
assert len(dates)==8395 and len(weeks)==1196 and set(weeks)<=set(dates)
def read(fp):
    x=array('h')
    x.frombytes(fp.read(len(frame)*2))
    assert x.itemsize==2 and len(x)==len(frame)
    if sys.byteorder!='little':x.byteswap()
    return x
def season(d):return int(d[:4])+(d[5:7]>='07')
pair=[2024,2025]
shared=set.intersection(*[{d[5:] for d in dates if season(d)==y} for y in pair])
assert len(shared)==360
weekly=set(weeks)
hist={};mat={};dur={};months={};peak={}
with gzip.open('day_centi.bin.gz') as f,gzip.open('week_centi.bin.gz') as g:
    for i,d in enumerate(dates):
        x=read(f)
        if d in weekly:assert x==read(g)
        if not i:
            refs={j for j,t in enumerate(frame)if int(t['refs'])>0 and x[j]>=0}
            assert len(refs)==2317
        y=season(d)
        if y not in hist:
            hist[y]=dict.fromkeys(refs,0)
            peak[y]=dict.fromkeys(refs,0)
            dur[y]=defaultdict(int);mat[y]=set()
        counts=hist[y];p=peak[y]
        for j in refs:
            v=x[j]
            assert v>=0
            if v>p[j]:p[j]=v
            if v>=800:counts[j]+=1
        if y in pair and d[5:] in shared:
            h={j for j in refs if x[j]>=800}
            mat[y].update(h)
            months.setdefault((y,d[5:7]),set()).update(h)
    assert f.read()==g.read()==b''
assert len(hist)==23
def med(s):return round(statistics.median(float(frame[j]['lat'])for j in s),4) if s else ''
out=[]
def compare(label,a,b):
    row=dict(rule=label,n1=len(a),n2=len(b),both=len(a&b),either=len(a|b),lat1=med(a),lat2=med(b))
    out.append(row)
    print(*row.values())
    return list(row.values())[1:5]
def ranked(y,bands=False):
    parts=defaultdict(list)
    for j in refs:parts[math.floor(float(frame[j]['lat'])) if bands else 0].append(j)
    ret=set()
    for sample in parts.values():
        bound=sorted([peak[y][j]for j in sample],reverse=True)[(len(sample)-1)//10]
        ret.update(j for j in sample if peak[y][j]>=bound)
    return ret
a,b=[{j for j in refs if hist[y][j]}for y in pair]
assert compare('DHW8',a,b)==[831,526,47,1310]
assert (med(a),med(b))==(-21.025,-11.525)
assert mat[2024]==a and mat[2025]==b
assert compare('top10',*(ranked(y)for y in pair))==[232,233,0,465]
assert compare('top10_by_degree',*(ranked(y,True)for y in pair))==[238,241,69,410]
for k in [7,14,28,42]:
    compare('days_ge_'+str(k),*[{j for j in refs if hist[y][j]>=k}for y in pair])
for m in '07 08 09 10 11 12 01 02 03 04 05 06'.split():
    compare('matched_'+m,*(months[y,m]for y in pair))
def coords(s):return [divmod(int(frame[j]['key']),227)for j in s]
def dilation(s):
    return {(r+i,c+l)for r,c in coords(s)for i in [-1,0,1]for l in [-1,0,1]}
print('within one cell including diagonals',len(dilation(a)&set(coords(b))),len(dilation(b)&set(coords(a))))
blocks=[]
for scale in [1,2,4,8,16]:
    ratios=[]
    for i in range(scale):
        for j in range(scale):
            first,last=[{((r+i)//scale,(c+j)//scale) for r,c in coords(s)}for s in (a,b)]
            both=len(first&last);either=len(first|last)
            ratios.append(both/either)
            blocks.append(dict(side=scale,row_offset=i,col_offset=j,both=both,either=either,percent=round(100*both/either,5)))
    print('blocks',scale,100*min(ratios),100*max(ratios))
save('extra_checks.csv',out);save('block_checks.csv',blocks)
annual=[r for r in rows('seasons.csv')if r['sample']=='reference'and r['series']=='daily'and r['threshold']=='8']
assert len(annual)==23
for row in annual:
    v=hist[int(row['season_end'])]
    assert sum(v.values())==int(row['cell_dates'])
    assert sum(x>0 for x in v.values())==int(row['hits'])
early={j:sum(h[j]for y,h in hist.items()if y<=2023)for j in refs}
late={j:sum(h[j]for y,h in hist.items()if y>2023)for j in refs}
recent=next(r for r in rows('three_vs_twenty.csv') if r['sample']=='reference'and r['series']=='daily'and r['threshold']=='8'and r['season3']=='2026')
assert sum(late[j]>early[j]for j in refs)==int(recent['more'])
assert sum(late[j]>early[j]>0 for j in refs)==int(recent['more_prior_nonzero'])
print('No earlier crossing, recent crossings',sum(early[j]==0 for j in refs),sum(early[j]==0<late[j]for j in refs))
print('Daily recent > earlier, possible maximum with 6 extra days',recent['more'],sum(late[j]+6>early[j]for j in refs))
print('Independent checks passed')
