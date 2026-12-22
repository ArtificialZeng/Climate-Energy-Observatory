"""Daily adjudication. Two concurrent requests at most. Save each validated quarter as a compressed integer grid."""
from fetch import base,dates,np,Path,dt,ThreadPoolExecutor,netcdf_file,csv,hashlib,time,subprocess
import os,sys
def periods():
    chosen={}
    for i,d in enumerate(dates):
        if '2003-07-01'<=d<='2026-06-30':
            chosen.setdefault(d[:4]+'Q'+str((int(d[5:7])-1)//3+1),[]).append(i)
    assert len(chosen)==92
    return chosen
def urlpart(ind):
    return f'CRW_DHW[{ind[0]}:1:{ind[-1]}][(-10.275):1:(-24.725)][(141.925):1:(153.225)]'
def load(p):
    with np.load(p)as z:return z['grid'],z['days']
def get(pair):
    k,ind=pair
    name=Path('daily',k+'.npz')
    if not name.exists():
        tmp=name.with_suffix('.part')
        for attempt in range(4):
            try:
                # Use a pre-fetched data slice only after checking its calendar and grid.
                if not tmp.exists() or attempt>0:
                    subprocess.run(['curl','-fsSL','--compressed','--connect-timeout','20','-m','220','--get',base,'--data-urlencode',urlpart(ind),'-o',str(tmp)],check=True)
                with netcdf_file(tmp,mmap=False)as f:
                    v=f.variables
                    days=np.array([dt.datetime.fromtimestamp(t,dt.timezone.utc).date().isoformat()for t in v['time'].data])
                    assert days.tolist()==[dates[i] for i in ind]
                    assert np.allclose(v['latitude'].data,-10.275-.05*np.arange(290),atol=1e-5,rtol=0)
                    assert np.allclose(v['longitude'].data,141.925+.05*np.arange(227),atol=1e-5,rtol=0)
                    ar=v['CRW_DHW'].data
                    assert ar.shape==(len(ind),290,227) and ((ar==-327.68)|((ar>=0)&(ar<=100))).all()
                    grid=np.rint(100*ar).astype('<i2')
                    assert abs(grid*.01-ar).max()<1e-6
                with name.with_suffix('.stage').open('wb') as fp:np.savez_compressed(fp,grid=grid,days=days)
                name.with_suffix('.stage').replace(name)
                tmp.unlink();break
            except Exception as e:
                print('retry',k,str(e)[:170],flush=True)
                time.sleep(10*(attempt+1))
    grid,days=load(name)
    assert days.tolist()==[dates[i]for i in ind]
    assert grid.shape==(len(ind),290,227)
    h=hashlib.sha256(grid.astype('<i2',copy=False).tobytes()).hexdigest()
    print(k,days[0],days[-1],len(days),h[:9],flush=True)
    return k,days[0],days[-1],len(days),urlpart(ind),h
if __name__=='__main__':
    Path('daily').mkdir(exist_ok=True)
    periods_ordered=list(periods().items())
    if '--test'in sys.argv:
        get(periods_ordered[0]);get(periods_ordered[-1])
        sys.exit()
    with ThreadPoolExecutor(2)as t:out=sorted(t.map(get,periods_ordered[::-1]))
    header=['quarter','first','last','n','query','dhw_centi_sha256']
    if Path('daily_requests.csv').exists():
        assert list(csv.reader(open('daily_requests.csv')))==[header]+[list(map(str,r))for r in out]
    else:
        with open('daily_requests.csv','w',newline='')as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(out)
    print(len(out),sum(a[3]for a in out),'complete',flush=True)
