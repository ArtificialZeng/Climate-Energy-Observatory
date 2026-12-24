"""Extract November columns from two local CSVs. No anomaly calculation.
Usage: python3 prepare.py C3S.csv monthly.csv > tb01_input.txt
"""
from pathlib import Path
import sys, csv, hashlib
def checked(path, expected):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != expected:
        raise SystemExit("The archived source digest differs for " + path)
    return f
if len(sys.argv) != 3:
    raise SystemExit(__doc__)
a = checked(sys.argv[1], "fa8a115c7d167bba2d44699880ea00103ca5d00b664a0fe9f277378975cd2024")
b = checked(sys.argv[2], "1f647f0eaef032213746773ff20431ab72fedd71e074171fc0480d8486960912")
with a.open() as fh:
 era={int(r['date'][:4]):r['anom_1991_2020'] for r in csv.DictReader(l for l in fh if not l.startswith('#')) if r['date'].endswith('-11-01')}
with b.open() as fh:
 d={(r['Source'],int(r['Year'][:4])):r['Mean'] for r in csv.DictReader(fh) if r['Year'].endswith('-11')}
def values(year):
 if year<1940:return [str(year),d['GCAG',year],'-','-']
 return [str(year),d['GCAG',year] if year<2026 else '-',era[year],d['GISTEMP',year]]
rows=[','.join(values(y)) for y in [*range(1850,1901),*range(1940,2027)]]
data = ("BEGIN TB01\nYear,HadCRUT5,ERA5,GISTEMP\n" + "\n".join(rows) + "\nEND TB01\n").encode("utf-8")
if hashlib.sha256(data).hexdigest() != "993be43decfce67b47943a6338490194406bf8e11f2ae1a051d9ce4d3a4dae2a":
    raise SystemExit("Extract does not match the report input")
sys.stdout.buffer.write(data)
