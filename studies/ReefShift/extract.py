"""Validate grid and calendar alignment, then assemble a compact daily panel.
Optional full analysis requires all 92 checked quarters. Run in this directory.
"""
from pathlib import Path
from daily import load,periods
from fetch import netcdf_file,dates,indices,verify
import hashlib,csv,gzip,datetime as dt,sys
import numpy as np
def read(fn):
    with open(fn,newline='')as f:return list(csv.DictReader(f))
def writez(name,data):
    with open(name,'wb')as fp,gzip.GzipFile(filename='',fileobj=fp,mode='wb',compresslevel=7,mtime=0)as g:
        g.write(data.astype('<i2',copy=False).tobytes())
def weekly(keys):
    chunks=[];days=[]
    for r in read('requests.csv'):
        y=int(r['start_year'])
        name=Path('grid',str(y)+'.nc')
        assert verify(name,y)==r['dhw_centi_sha256']
        with netcdf_file(name,mmap=False)as f:
            raw=f.variables['CRW_DHW'].data
            chunks.append(np.rint(raw.reshape(52,-1)[:,keys]*100).astype('<i2'))
            days.extend(dates[j]for j in indices(y))
    return days,np.concatenate(chunks)
def daily(keys,full):
    h={r['quarter']:r['dhw_centi_sha256']for r in read('daily_requests.csv')}if full else {}
    dates0=[];arr=[];sums=[]
    for k,ix in periods().items():
        if not full and not 2023<=int(k[:4])<=2025:continue
        z,t=load(Path('daily',k+'.npz'))
        assert [dates[i]for i in ix]==list(t)
        digest=hashlib.sha256(z.astype('<i2',copy=False).tobytes()).hexdigest()
        if full:assert h[k]==digest
        dates0+=list(t)
        arr.append(z.reshape(len(t),-1)[:,keys])
        sums.append([k,digest])
    return dates0,np.concatenate(arr),sums
def main(full):
    sites=read('frame.csv')
    keys=np.array([int(r['key'])for r in sites])
    assert len(keys)==len(set(keys))==4055 and all(keys==sorted(keys))
    ref=np.array([int(r['refs'])for r in sites])
    a,z=weekly(keys)
    t,d,h=daily(keys,full)
    assert len(set(t))==len(t) and sorted(t)==t
    ix={day:i for i,day in enumerate(t)}
    n=0
    for i,q in enumerate(a):
        if q in ix:
            assert (z[i]==d[ix[q]]).all(),q
            n+=1
    valid=(d>=0).all(axis=0)
    print('daily maps,weekly cross checks, always valid,partial',len(d),n,valid.sum(),((~valid)&(d>=0).any(axis=0)).sum())
    assert len(a)==1196 and valid.sum()==4037 and (valid==(z>=0).all(0)).all()
    assert ((~valid)&(d>=0).any(axis=0)).sum()==0
    assert (valid&(ref>0)).sum()==2317 and ref[valid].sum()==3855
    for label,day_list,data in [('week',a,z),('day',t,d)]:
        Path(label+'_dates.txt').write_text('\n'.join(day_list)+'\n')
        writez(label+'_centi.bin.gz',data)
    with open('slice_checks.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['quarter','dhw_centi_sha256']);w.writerows(h)
    print(t[0],t[-1],len(t),len(a))
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    main('--full'in sys.argv)
