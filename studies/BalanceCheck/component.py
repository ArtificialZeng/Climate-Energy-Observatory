from freeze import read,emit
from decimal import Decimal as D
fields='Coal Oil Gas Cement Flaring Other'.split()
z={(t['iso'],t['year']):t for t in read('zenodo.csv')if t['edition']=='2026'}
v=[]
for t in read('against_sources.csv'):
 k=t['iso'],t['year']
 g=abs(D(t['subtraction'])-D(t['negated_transfer']))
 if g<=1:continue
 h=z[k]
 a=[(abs(D(h[f])-g),f,D(h[f]))for f in fields if h[f]]
 u,f,r=min(a)
 v.append([*k,g,f,r,u])
emit('nearest.csv','iso year absolute_gap closest_category amount distance',v)
print(len(v),*[sum(vv[-1]<=D(v0)for vv in v)for v0 in ['.002','.1']])
for r in v:
 if r[-1]<=D('.1'):print(*r)

assert len(v)==53 and min(x[-1]for x in v)>D('0.1')
