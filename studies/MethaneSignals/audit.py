"""UNEP IMEO MARS public data, 21 Dec 2026. Python 3.10+, standard library.
No named sources, source identifiers, coordinates or flux estimates are exported."""
from collections import Counter, defaultdict
from pathlib import Path
from datetime import date
from statistics import mean
import sys, io, hashlib, zipfile, csv, json

EXPECTED='79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a'
PC,RV='Potentially ceased','In review'
stages=[PC,RV,'Ongoing','Undetermined','Blank']
freqs=['absent','sporadic','frequent','persistent','Undetermined']
fields=['country_group','source_type_group','first_flag_quarter','last_plume_quarter','quiet_7mo','feedback','status','frequency','sources']

def quarter(s):
    t=date.fromisoformat(s[:10])
    return f'{t.year}Q{(t.month-1)//3+1}'

def extract(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:
        raise SystemExit('This archive differs from the study snapshot. Do not mix revisions.')
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        def table(tag):
            n='unep_methanedata_detected_'+tag+'.csv'
            return list(csv.DictReader(io.TextIOWrapper(z.open(n),encoding='utf-8-sig')))
        s=table('sources')
        p=table('plumes')
    assert len(p)==len({r['id_plume']for r in p})==32685
    assert len(s)==len({r['source_id']for r in s})==4445
    assert Counter((r['notified'],r['feedback'])for r in s)=={
        ('No','Not Applicable'):2048,('Yes','Not Applicable'):397,('Yes','No'):1619,('Yes','Yes'):381}
    eligible=[r for r in s if r['feedback']in ('Yes','No')]
    assert len(eligible)==2000 and all(r['sector']=='Oil and Gas'for r in eligible)
    by_id=defaultdict(list)
    for plume in p:by_id[plume['source_id']].append(plume)
    def codes(key,label):
        return {k:f'{label}{i:02d}'for i,k in enumerate(sorted({r[key]for r in eligible}),1)}
    country,kind=codes('country','C'),codes('source_type','T')
    assert len(country)==40
    out=Counter()
    for r in eligible:
        assert (r['feedback']=='Yes')==('Yes'in (r['feedback_operator'],r['feedback_government']))
        q=by_id[r['source_id']]
        first=min(t['plume_date_utc']for t in q if t['notified']=='True')
        last=max(t['plume_date_utc']for t in q)
        assert last[:10]==r['last_plume_date'][:10]
        f=r['persistency_category']
        assert (f=='Undetermined')==(r['persistency']=='')
        assert (f=='absent')==(r['persistency']!=''and float(r['persistency'])==0)
        status=r['emission_status']or 'Blank'
        assert status in stages and f in freqs
        out[country[r['country']],kind[r['source_type']],quarter(first),quarter(last),
            str(int(last[:10]<'2026-05-21')),r['feedback'],status,f]+=1
    return [dict(zip(fields,[*k,str(v)]))for k,v in sorted(out.items())]

def csvtext(keys,rows):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=keys,lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()

def groups(rows):
    expanded=[r for r in rows for _ in range(int(r['sources']))]
    assert len(expanded)==2000
    absent=[r for r in expanded if r['frequency']=='absent']
    return {
        'tracked':expanded,
        'known_frequency':[r for r in expanded if r['frequency']!='Undetermined'],
        'zero_frequency':absent,
        'two_statuses':[r for r in expanded if r['status']in (PC,RV)],
        'zero_two':[r for r in absent if r['status']in (PC,RV)],
        'zero_two_quiet':[r for r in absent if r['status']in (PC,RV)and r['quiet_7mo']=='1'],
        'prior_first':[r for r in expanded if r['first_flag_quarter']<'2026Q1'],
        'zero_two_prior':[r for r in absent if r['status']in (PC,RV)and r['first_flag_quarter']<'2026Q1']}

def cross(g):
    cell=Counter((r['feedback'],r['status'],r['frequency'])for r in g)
    return [dict(feedback=b,status=k,**{t:cell[b,k,t]for t in freqs},
                 total=sum(cell[b,k,t]for t in freqs))for b in ['Yes','No']for k in stages]

def rates(sets):
    out=[]
    for tag,rows in sets.items():
        for label,fn in [('potential',lambda r:r['status']==PC),('pending',lambda r:r['status']==RV),
                        ('zero',lambda r:r['frequency']=='absent'),('ongoing',lambda r:r['status']=='Ongoing'),
                        ('potential_or_pending',lambda r:r['status']in (PC,RV))]:
            if label=='zero' and tag.startswith('zero'):continue
            if 'two'in tag and label in ('ongoing','potential_or_pending'):continue
            def totals(b):
                a=[x for x in rows if x['feedback']==b]
                return sum(fn(x)for x in a),len(a)
            y,a=totals('Yes');n,b=totals('No')
            out.append(dict(sample=tag,measure=label,yes_n=y,yes_total=a,no_n=n,no_total=b,
                       yes_pct=round(100*y/a,5),no_pct=round(100*n/b,5),gap_pp=round(100*(y/a-n/b),5)))
    return out

def match(rows,keys,min_each=1):
    cells=defaultdict(lambda:[[],[]])
    for r in rows:
        cells[tuple(r[k]for k in keys)][int(r['feedback']=='Yes')].append(r['status']==PC)
    vals=[]
    for k,(no,yes) in cells.items():
        a,b=len(yes),len(no)
        if min(a,b)<min_each:continue
        vals.append((k[0],a,b,a*b/(a+b),mean(yes),mean(no)))
    if not vals:return {}
    def weighted(j,x):
        return sum(r[j]*r[3]for r in x)/sum(r[3]for r in x)
    u,v=weighted(4,vals),weighted(5,vals)
    ct=sorted(set(x[0]for x in vals))
    loo=[]
    if len(ct)>1:
        for country in ct:
            subset=[r for r in vals if r[0]!=country]
            loo.append(100*(weighted(4,subset)-weighted(5,subset)))
    return dict(strata=' + '.join(keys),min_each=min_each,cells=len(vals),countries=len(ct),
        yes_total=sum(r[1]for r in vals),no_total=sum(r[2]for r in vals),
        yes_pct=round(100*u,5),no_pct=round(100*v,5),gap_pp=round(100*(u-v),5),
        drop_country_low=round(min(loo),5)if loo else '',drop_country_high=round(max(loo),5)if loo else '',
        positive=sum(r[4]>r[5]for r in vals),negative=sum(r[4]<r[5]for r in vals),equal=sum(r[4]==r[5]for r in vals))

def comparisons(sets):
    c,t,f,l=fields[:4]
    out=[]
    for tag in ['tracked','zero_frequency','zero_two']:
        for keys in [[c],[c,f],[c,l],[c,t],[c,f,t],[c,l,t],[c,f,l],[c,f,l,t]]:
            for n in (1,3,5,10):
                row=match(sets[tag],keys,n)
                if row:out.append(dict(sample=tag,**row))
    return out

def main():
    if not __debug__:raise SystemExit('Enable assertions')
    write='--write'in sys.argv
    def verify(name,txt):
        p=Path(name)
        if write:p.write_text(txt)
        assert p.read_text()==txt,name
    if '--archive' in sys.argv:
        verify('groups.csv',csvtext(fields,extract(sys.argv[sys.argv.index('--archive')+1])))
        print('Two source tables, joins, zero values, and grouped counts verified.')
    else:assert not write
    with open('groups.csv')as fp:sets=groups(list(csv.DictReader(fp)))
    agg=cross(sets['tracked']);r=rates(sets);m=comparisons(sets)
    for file,a in [('cells',agg),('rates',r),('matched',m)]:
        verify(file+'.csv',csvtext(list(a[0]),a))
    assert [len(sets[k])for k in ('tracked','known_frequency','zero_frequency','zero_two')]==[2000,1633,1037,788]
    for key,y,a,n,b in [('tracked',218,381,302,1619),('zero_frequency',155,203,238,834),('zero_two',155,172,238,616)]:
        q=next(t for t in r if t['sample']==key and t['measure']=='potential')
        assert (q['yes_n'],q['yes_total'],q['no_n'],q['no_total'])==(y,a,n,b)
        print(key,y,a,n,b,q['gap_pp'])
    print(len(agg),'rows of counts,',len(r),'contrasts and',len(m),'within-group comparisons verified.')
if __name__=='__main__':main()
