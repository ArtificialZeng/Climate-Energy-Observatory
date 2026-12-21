"""Gross generation up and electricity emissions down, every year or endpoints only.
Run next to panel.csv with Python 3.10+. All changes compare consecutive 12-month totals.
"""
import csv
from collections import defaultdict
from decimal import Decimal
from datetime import date
if not __debug__:
    raise SystemExit('Run with assertions enabled.')
markets=defaultdict(dict)
with open('panel.csv',newline='') as f:
    for row in csv.DictReader(f):
        month=date.fromisoformat(row['month'])
        data=markets[row['iso']]
        assert month not in data
        data[month]=(Decimal(row['TWh']),Decimal(row['MtCO2e']))
dates=sorted(next(iter(markets.values())))
assert len(markets)==51 and len(dates)==52 and all(sorted(d)==dates for d in markets.values())
assert [d.year*12+d.month for d in dates]==list(range(2022*12+7,2026*12+11))
def both(a,b):
    return a[0]<b[0] and a[1]>b[1]
out=[]
for end in range(48,53):
    each=[];direct=[];none=[]
    for market,data in sorted(markets.items()):
        series=[data[d] for d in dates[end-48:end]]
        years=[tuple(map(sum,zip(*series[k:k+12])))for k in range(0,48,12)]
        hit=sum(both(x,y)for x,y in zip(years,years[1:]))
        if both(years[0],years[-1]):
            direct.append(market)
            if hit==0:none.append(market)
        if hit==3:each.append(market)
    assert set(each)<=set(direct)
    print(dates[end-1].strftime('%Y-%m'),'endpoints',len(direct),'all three',len(each),'endpoints but no qualifying step',none)
    out.append((len(direct),len(each)))
assert out==[(20,3),(20,2),(22,1),(21,0),(22,0)]
assert none==['CZE','DEU']
