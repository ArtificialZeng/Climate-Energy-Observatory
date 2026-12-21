"""Check metadata only. Coordinates across ISD vintages need station-history review."""
import csv,json,hashlib,io,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
rows=[['station','year','first_timestamp','latitude','longitude','elevation','csv_sha256','url']]
for y in [1981,1985,1990,1995,2000,2006,2010,2015,2020,2023,2024]:
 k='91376040710' if y<2001 else '91376000492'
 url=f'https://noaa-global-hourly-pds.s3.amazonaws.com/{y}/{k}.csv'
 if '--fetch' in sys.argv:
  data=subprocess.check_output(['curl','-fsSL','--max-time','90','--retry','2',url])
 else:data=(root/'hourly'/f'{k}-{y}.csv').read_bytes()
 records=list(csv.DictReader(io.StringIO(data.decode())))
 assert records[0]['STATION']==k
 r=records[0]
 rows.append([k,y,r['DATE'],r['LATITUDE'],r['LONGITUDE'],r['ELEVATION'],hashlib.sha256(data).hexdigest(),url])
buf=io.StringIO(newline='')
csv.writer(buf,lineterminator='\n').writerows(rows)
path=root/'hourly_metadata.csv'
if '--build' in sys.argv:path.write_bytes(buf.getvalue().encode())
assert path.read_bytes()==buf.getvalue().encode()
print('First-record metadata checked for',len(rows)-1,'hourly files.')
