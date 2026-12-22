"""Offline audit of dated NOAA Coral Reef Watch fields. Requires NumPy.
No download, and no inference from cell counts to physical reef area.
"""
from collections import defaultdict
from pathlib import Path
from datetime import date,timedelta
import numpy as np
import gzip,csv,hashlib,json,sys
if not __debug__:raise SystemExit('Run with assertions enabled.')
WRITE='--write'in sys.argv
def read(path):
    with open(path,newline='')as fp:return list(csv.DictReader(fp))
def output(filename,rows):
    import io
    s=io.StringIO()
    writer=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    if WRITE:Path(filename).write_text(s.getvalue())
    assert Path(filename).read_text()==s.getvalue(),filename
def load(name):
    dates=Path(name+'_dates.txt').read_text().splitlines()
    assert sorted(set(dates))==dates
    z=np.frombuffer(gzip.decompress(Path(name+'_centi.bin.gz').read_bytes()),dtype='<i2').reshape(len(dates),len(frame))
    assert ((z==-32768)|((z>=0)&(z<=10000))).all()
    assert np.array_equal((z>=0).all(0),(z>=0).any(0))
    return dates,z
def period(d):return int(d[:4])+int(d[5:7]>='07')
def group(dates):
    r=defaultdict(list)
    for i,d in enumerate(dates):r[period(d)].append(i)
    return r
def cutoff(x,metric):
    if metric.startswith('top'):
        k=(len(x)*int(metric[3:])+99)//100
        return int(np.partition(x,-k)[-k])
    return 100*int(metric)
def lat_stats(lats):
    if len(lats)==0:return ''
    return round(float(np.median(lats)),4)
def overlap(mask,x,y,metric):
    u,v=x[mask],y[mask];lat=lats[mask]
    a,b=cutoff(u,metric),cutoff(v,metric)
    hit1=u>=a;hit2=v>=b;common=hit1&hit2;union=hit1|hit2
    n1,n2,inter,anyhit=map(lambda m:int(m.sum()),[hit1,hit2,common,union])
    y1=lat_stats(lat[hit1]);y2=lat_stats(lat[hit2])
    gap=round(y2-y1,4)if n1 and n2 else ''
    return dict(metric=metric,eligible=len(u),cut1=a,cut2=b,n1=n1,n2=n2,both=inter,either=anyhit,
        overlap_pct=round(100*inter/anyhit,6)if anyhit else '',again_pct=round(100*inter/n2,6)if n2 else '',
        median_lat1=y1,median_lat2=y2,north_deg=gap,north_km=round(gap*111.195,1)if gap!=''else '',
        strict_both=int(((u>a)&(v>b)).sum()))
def pressure(z,ix,valid,windows,name):
    out=[];summ=[];high=[]
    counts={}
    for y in windows:
        vals=z[ix[y]]
        high.append(vals.max(0))
        for t in (4,8,12,16):
            count=(vals>=t*100).sum(0)
            counts[t,y]=count
            for k,m in masks.items():
                use=m&valid;hot=(count>0)&use
                summ.append(dict(series=name,season_end=y,maps=len(vals),sample=k,threshold=t,eligible=int(use.sum()),hits=int(hot.sum()),
                    cell_dates=int(count[use].sum()),median_lat=lat_stats(lats[hot])))
    if len(windows)==23:
        for t in (4,8,12,16):
            v=np.stack([counts[t,y]for y in windows])
            for k,scope in masks.items():
                m=valid&scope;tot=v[:,m].sum(0)
                for i in range(21):
                    recent=v[i:i+3,m].sum(0);base=tot-recent
                    p=recent>base
                    out.append(dict(series=name,sample=k,threshold=t,season1=windows[i],season3=windows[i+2],eligible=len(base),
                        three_sum=int(recent.sum()),other_twenty_sum=int(base.sum()),more=int(p.sum()),
                        more_prior_nonzero=int((p&(base>0)).sum()),only_in_three=int((p&(base==0)).sum()),
                        tie_both_zero=int((tot==0).sum()),tie_both_positive=int(((tot>0)&(recent==base)).sum()),
                        fewer=int((recent<base).sum())))
    return summ,out,dict(zip(windows,high))
def upper_check(daily,D,valid):
    # DHW is a rolling sum over 84 nonnegative daily contributions.
    # For missing day t, two observed windows ending on dates i<t<j with j-i<=84
    # cover its entire 84-day window. A margin of .02 per published field is allowed.
    first=date(2023,1,1);end=date(2025,12,31)
    cal=[str(first+timedelta(days=i))for i in range((end-first).days+1)]
    p=np.full((len(cal),int(valid.sum())),30000,dtype=np.int32)
    index={d:i for i,d in enumerate(daily)}
    for i,d in enumerate(cal):
        if d in index:p[i]=D[index[d],valid]
    lo=cal.index('2023-07-01');mid=cal.index('2024-07-01');hi=cal.index('2025-06-30')+1
    r=[];peak=[]
    for a,b in [(lo,mid),(mid,hi)]:
        obs=np.where(p[a:b]<30000,p[a:b],-1)
        mx=obs.max(0)
        up=mx.copy()
        for i in range(a,b):
            if p[i,0]!=30000:continue
            # Minimise over all pairs. The first index can be 1 to 83 days earlier.
            upper=(p[i-83:i]+np.minimum.accumulate(p[i+1:i+84],axis=0)).min(0)+4
            up=np.maximum(up,upper)
            for name,flag in masks.items():
                m=flag[valid]
                r.append(dict(date=cal[i],sample=name,max_upper_centi=int(upper[m].max()),possible_new_at_8=int((m&(upper>=800)&(mx<800)).sum()),
                    possible_new_top10=int((m&(upper>=cutoff(mx[m],'top10'))&(mx<cutoff(mx[m],'top10'))).sum())))
        peak.append((mx,up))
    (x,xmax),(y,ymax)=peak
    checks=[]
    for name,mask in masks.items():
        m=mask[valid]
        for rule in ['8','10','top10']:
            a=cutoff(x[m],rule);b=cutoff(y[m],rule)
            f=(x>=a)&m;g=(y>=b)&m;u=(xmax>=a)&m;v=(ymax>=b)&m
            checks.append(dict(sample=name,metric=rule,both_observed=int((f&g).sum()),both_ceiling=int((u&v).sum()),either_observed=int((f|g).sum()),either_ceiling=int((u|v).sum())))
    # For each observed day as a pseudo-gap, test 83 pairs whose end dates
    # are exactly 84 days apart. An extra .02 covers rounding of the target.
    worst=-1
    for h in range(1,84):
        z=p[lo-h:hi-h]+p[lo+84-h:hi+84-h]
        worst=max(worst,int(np.where(p[lo:hi]<30000,p[lo:hi]-z,-1).max()))
    print('84-day identity check, largest excess in hundredths',worst)
    assert worst<=6
    output('missing_dates.csv',r)
    output('missing_bounds.csv',checks)
    print('Conditional bounds',*[u for u in checks if u['sample']=='reference'])
frame=read('frame.csv')
keys=np.asarray([int(x['key'])for x in frame])
assert len(set(keys))==len(keys)==4055
lats=np.array([float(r['lat'])for r in frame])
lons=np.array([float(r['lon'])for r in frame])
assert np.allclose((-10.275-lats)*20,keys//227)and np.allclose((lons-141.925)*20,keys%227)
masks={name:np.array([int(r[field])>0 for r in frame]) for name,field in [('reference','refs'),('touching','polygon'),('center','center'),('inside_reference','inside_refs')]}
w,W=load('week');d,D=load('day')
assert len(w)==1196 and len(d) in (1091,8395) # Calendar is checked below.
full=len(d)>1091
beg=date(2003,7,1) if full else date(2023,1,1)
end=date(2026,6,30) if full else date(2025,12,31)
expected=[str(beg+timedelta(days=i)) for i in range((end-beg).days+1)]
gaps=sorted(set(expected)-set(d))
assert gaps==['2024-01-30','2024-07-04','2024-07-05','2024-07-06','2024-07-25']+(['2026-04-25'] if full else [])
assert d==[s for s in expected if s not in gaps]
ix={t:i for i,t in enumerate(d)}
shared=[(j,ix[t])for j,t in enumerate(w)if t in ix]
assert all((W[j]==D[i]).all()for j,i in shared)
valid=D.min(0)>=0
assert np.array_equal(valid,W.min(0)>=0)
assert [int((m&valid).sum())for m in masks.values()]==[2317,4037,864,2189]
print('Daily dates, weekly matches, cells',len(d),len(shared),int(valid.sum()))
dg,wg=group(d),group(w)
assert all(len(v)==52 for v in wg.values())
years=list(range(2004,2027));dailyyears=years if full else [2024,2025]
season,triple,wh=pressure(W,wg,valid,years,'weekly')
s2,t2,dh=pressure(D,dg,valid,dailyyears,'daily')
output('seasons.csv',season+s2);output('three_vs_twenty.csv',triple+t2)
intersection=set(d[i][5:]for i in dg[2024])&set(d[i][5:]for i in dg[2025])
assert len(intersection)==360
matched={y:D[[i for i in dg[y]if d[i][5:]in intersection]].max(0)for y in [2024,2025]}
table=[];peaks=[]
for src,ss in [('daily',dh),('weekly',wh),('common_dates',matched)]:
    for y in sorted(ss)[1:]:
        for name,mask in masks.items():
            for metric in ['4','6','8','10','12','top5','top10','top20','top25']:
                row=overlap(mask&valid,ss[y-1],ss[y],metric)
                table.append(dict(series=src,season1=y-1,season2=y,sample=name,**row))
                if src=='daily' and y==2025 and name=='reference' and metric in ('8','top10'):print(row)
for i,c in enumerate(frame):
    if not valid[i]:continue
    peaks.append(dict(key=c['key'],lat=c['lat'],lon=c['lon'],refs=c['refs'],center=c['center'],inside_refs=c['inside_refs'],**{str(y):int(dh[y][i]) for y in dh}))
output('peak_centi.csv',peaks)
output('pairs.csv',table)
upper_check(d,D,valid)
for sample,exp1,exp2 in [('reference',(831,526,47,1310),(232,233,0,465)),('touching',(1336,1000,120,2216),(408,408,2,814)),('center',(196,224,20,400),(87,87,4,170))]:
    for rule,expect in [('8',exp1),('top10',exp2)]:
        x,=[r for r in table if r['series']=='daily'and r['sample']==sample and r['metric']==rule and r['season2']==2025]
        assert tuple(x[k]for k in ('n1','n2','both','either'))==expect
print('PASS',len(table),'paired comparisons.',len(peaks),'locations with peak histories.')
