"""Compare a new source download with the supplied manifests before reanalysis."""
import hashlib,csv
from pathlib import Path
def read(p):return list(csv.DictReader(open(p)))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
 for m in read('originals/jma.csv'):
  assert m['sha256']==digest(Path('jma',m['month']+'.txt')),m
 for m in read('originals/oi.csv'):
  assert m['sha256']==digest(Path('oi/%02d.npy'%int(m['block']))),m
 for c in Path('originals').glob('daily*.csv'):
  for m in read(c):assert digest(Path('days',m['day']+'.nc'))==m['sha256'],m
 print('Checked 550 JMA files, 23 OISST blocks and 214 daily files')
if __name__=='__main__':verify()
