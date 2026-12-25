"""Reformat CPC's monthly data without calculating scores. Keep original signs."""
from pathlib import Path
from decimal import Decimal
import hashlib

def rows(name):
    return Path(name).read_text('ascii').splitlines()

def scaled(x, scale):
    v=Decimal(x)
    assert abs(v)<100 and v*scale==int(v*scale)
    return int(v*scale)

def wind(name):
    doc=rows(name)
    start=next(i for i,row in enumerate(doc) if row.strip()=='ANOMALY')
    end=next(i for i,row in enumerate(doc) if i>start and 'STANDARDIZED' in row)
    data={}
    for s in doc[start:end]:
        if not s[:4].isdigit():continue
        y=int(s[:4])
        for m in range(1,13):
            if (y,m)>(2026,11):continue
            data[y,m]=scaled(s[4+(m-1)*6:4+m*6],10)
    return data

def eqsoi():
    data={}
    for row in rows('reqsoi.for'):
        y,*fields=row.split()
        assert len(fields)==12
        for m,s in enumerate(fields,1):
            if (1979,1)<=(int(y),m)<=(2026,11):
                data[int(y),m]=scaled(s,10)
    return data

def olr():
    out={}
    for row in rows('cpolr.mth.91-20.ascii')[1:]:
        y,m,val=row.split()
        if (int(y),int(m))>(2026,11):continue
        assert (int(y),int(m)) not in out
        out[int(y),int(m)]=scaled(val,100)
    return out

if __name__=='__main__':
    dates=[(1979+i//12,1+i%12) for i in range(575)]
    cols=[eqsoi(),wind('cpac850'),wind('zwnd200'),olr()]
    assert all(sorted(c)==dates for c in cols)
    lines=['EQ10 C8510 Z2010 OLR100']+[' '.join(str(c[t]) for c in cols)for t in dates]
    b=('\n'.join(lines)+'\n').encode('ascii')
    Path('EN01.txt').write_bytes(b)
    print(len(b),hashlib.sha256(b).hexdigest())
