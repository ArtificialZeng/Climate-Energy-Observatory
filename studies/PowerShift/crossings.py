"""World minus China uses the published World total. Rolling windows overlap."""
from decimal import Decimal as D
import csv
x={(r['Date'][:7],r['Area'],r['Electricity source']):D(r['Generation (TWh)'])for r in csv.DictReader(open('monthly_scope.csv'))if r['Generation (TWh)']}
months=sorted({m for m,g,k in x if g=="World"})
assert len(months)==94
for k,n in [('Wind',21),('Nuclear',14),('Hydro',0),('Gas',0),('Coal',0)]:
 dates=[m for m in months if x[m,'World','Solar']>x[m,'World',k]]
 assert len(dates)==n
 print(k,len(dates),dates[:1],max((round(x[m,'World','Solar']/x[m,'World',k]*100,2),m)for m in months))
for r in ['World','China','World minus China']:
 def val(i,k):
  g=months[i],r,k
  return x[g] if r!='World minus China'else x[months[i],'World',k]-x[months[i],'China',k]
 for frozen in (False,True):
  gaps=[]
  for i in range(36 if frozen else 0,len(months)):
   y=val(i,'Renewables')-val(i,'Coal')
   if frozen:y+=sum(val(i-j,'Hydro')for j in [12,24,36])/3-val(i,'Hydro')
   gaps.append(y)
  sums=[sum(gaps[j-11:j+1])for j in range(11,len(gaps))]
  wins=sum(a>0 for a in sums)
  print(r,'fixed hydro'if frozen else 'observed',wins,len(sums),round(sums[-1],2))
  if r=='World':
   assert wins==(13 if frozen else 14)
   assert all(a>0 for a in sums[-wins:])
  if r=='World minus China':assert wins==len(sums)
