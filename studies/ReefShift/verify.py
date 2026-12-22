from pathlib import Path
import hashlib
if not __debug__:raise SystemExit('Enable assertions')
items=Path('SHA256SUMS').read_text().splitlines()
for line in items:
    h,name=line.split('  ',1)
    assert Path(name).name==name and hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,name
print(len(items),'file checksums verified')
