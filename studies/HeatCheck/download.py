import concurrent.futures, csv, os, pathlib, hashlib, gzip, subprocess, time
root=pathlib.Path(__file__).resolve().parent
os.chdir(root)
pathlib.Path('raw').mkdir(exist_ok=True)
def gather(k):
 out=pathlib.Path('raw')/(k+'.csv.gz')
 try:
  if out.exists():data=gzip.decompress(out.read_bytes())
  else:
   data=subprocess.check_output(['curl','--fail','--silent','--show-error','--max-time','90','--retry','2','https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/'+k+'.csv'])
   assert data.startswith(b'ID,DATE,ELEMENT,DATA_VALUE,') and data.split(b'\n',2)[1].startswith(k.encode()+b',')
   out.write_bytes(gzip.compress(data,compresslevel=3,mtime=0))
  return (k,len(data),hashlib.sha256(data).hexdigest())
 except Exception as exc:
  print(k,str(exc)[:100],flush=True)
  return k,0,''
if __name__=='__main__':
 with open('frame.csv')as f:keys=[r['station']for r in csv.DictReader(f)]
 with concurrent.futures.ThreadPoolExecutor(5)as pool,open('manifest.csv','w')as f:
  w=csv.writer(f);w.writerow(['station','raw_bytes','sha256'])
  for i,v in enumerate(pool.map(gather,keys),1):
   w.writerow(v);f.flush()
   if i%20==0:print(i,flush=True)
