import io,csv,gzip,hashlib,zipfile,collections
from pathlib import Path
def out(name,header,rows):
 with open(name+'.csv','w') as w:
  f=csv.writer(w,lineterminator='\n');f.writerow(header.split());f.writerows(rows)
if __name__=='__main__':
 path=Path('rlr_monthly.zip');assert hashlib.sha256(path.read_bytes()).hexdigest()=='9be7692d3cc218c8d1af9d65aaf7d869bd9d70ec153bc1f2fd3174b42698e9da'
 archive=zipfile.ZipFile(path)
 def get(name):return archive.read('rlr_monthly/'+name).decode('latin1').strip().splitlines()
 print(get('extracted_from_database'))
 stations=[];counts=collections.Counter()
 with gzip.open('record.csv.gz','wt')as w:
  f=csv.writer(w,lineterminator='\n');f.writerow('id year month mm missing flag'.split())
  for line in get('filelist.txt'):
   i,lat,lon,label,coast,loc,qc=[x.strip() for x in line.split(';')];stations.append([i,lat,lon,label,coast,loc,qc])
   last=None
   for text in get('data/'+i+'.rlrdata'):
    y,h,md,q=[x.strip()for x in text.split(';')]
    yr=int(y.split('.')[0]);m=int(float(y)*12)%12+1;t=12*yr+m
    assert last==None or t==last+1;last=t
    if yr<1931 or yr>2025:continue
    counts[qc,q,int(md)]+=1;f.writerow([i,yr,m,int(h),int(md),q])
 out('station','id lat lon name coast site qc',stations)
 print(len(stations),counts.most_common(12))
