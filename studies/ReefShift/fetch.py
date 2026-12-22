"""Recreate sampling weeks from a frozen ERDDAP time index. Cache the downloaded subsets locally."""
from pathlib import Path
import csv,datetime as dt,hashlib,time,subprocess,os,sys
import numpy as np
from scipy.io import netcdf_file
from concurrent.futures import ThreadPoolExecutor
dates=[r[0][:10] for r in list(csv.reader(open('time.csv')))[2:]]
base='https://pae-paha.pacioos.hawaii.edu/erddap/griddap/dhw_5km.nc'
def indices(y):
    start=dates.index(str(y)+'-07-03')
    seq=list(range(start,start+7*52,7))
    assert dates[seq[-1]]<=str(y+1)+'-06-30'
    return seq
def query(y):
    s=indices(y)
    return f'CRW_DHW[{s[0]}:7:{s[-1]}][(-10.275):1:(-24.725)][(141.925):1:(153.225)]'
def verify(f,y):
    with netcdf_file(f,mmap=False) as data:
        v=data.variables
        assert [dt.datetime.fromtimestamp(t,dt.timezone.utc).date().isoformat() for t in v['time'].data]==[dates[i] for i in indices(y)]
        lat,lon=v['latitude'].data,v['longitude'].data
        assert len(lat)==290 and len(lon)==227 and np.allclose(lat,-10.275-.05*np.arange(290),atol=1e-5,rtol=0)
        assert np.allclose(lon,141.925+.05*np.arange(227),atol=1e-5,rtol=0)
        a=v['CRW_DHW'].data
        assert a.shape==(52,290,227) and ((a==-327.68)|((a>=0)&(a<=100))).all()
        h=hashlib.sha256(np.rint(100*a).astype('<i2').tobytes()).hexdigest()
    return h
def download(y):
    name=Path('grid',str(y)+'.nc')
    tmp=name.with_suffix('.partial')
    if not name.exists():
        for attempt in range(3):
            try:
                subprocess.run(['curl','-sSfL','--compressed','--connect-timeout','16','-m','175','--get',base,'--data-urlencode',query(y),'-o',str(tmp)],check=True)
                verify(tmp,y)
                tmp.replace(name)
                break
            except Exception as exc:
                print('retry',y,str(exc)[:160],flush=True)
                time.sleep(5*(1+attempt))
    h=verify(name,y)
    print(y,h[:10],flush=True)
    return y,dates[indices(y)[0]],dates[indices(y)[-1]],query(y),h
if __name__=='__main__':
    Path('grid').mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        rows=sorted(pool.map(download,[2003,2025,2024,2023,*range(2004,2023)]))
    header=['start_year','first','last','query','dhw_centi_sha256']
    if Path('requests.csv').exists():
        assert list(csv.reader(open('requests.csv')))==[header]+[list(map(str,r))for r in rows]
    else:
        with open('requests.csv','w',newline='')as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)
    print('COMPLETE',len(rows))
