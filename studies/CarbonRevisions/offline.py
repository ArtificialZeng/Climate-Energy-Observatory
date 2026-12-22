"""Compare estimates for the same economy and historical year in fixed OWID snapshots."""
import csv,itertools,collections
from decimal import Decimal as D
def write(fn,fields,data):
 with open(fn+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields.split());w.writerows(data)
def read(fn):
 with open(fn+'.csv')as f:return list(csv.DictReader(f))
def number(v):return D(v)if v else None
q={};names={}
for r in read('annual4'):
 i=r['iso_code'];k=int(r['release']),i,int(r['year'])
 assert k not in q
 q[k]=tuple(number(r[x])for x in ['co2','consumption_co2','trade_co2','land_use_change_co2'])
 if k[0]==2026:names[i]=r['country']
yrs=range(1990,2023);b=[2024,2026]
def select(cols):return [i for i in sorted(names) if all(k in q and all(q[k][j]!=None for j in cols)for k in itertools.product(b,[i],yrs))]
panel=select([0,1,2]);land=select([3]);assert (len(panel),len(land))==(116,197)
def val(i,y,j,v):return q[v,i,y][j]
tr=[];peaks=[];ls=[];ct=collections.Counter()
for i in panel:
 for y in yrs:
  o,p,n=[val(i,y,2,t)for t in (2024,2025,2026)]
  if o*n>=0:continue
  assert p!=None
  when='2025' if o*p<0 else '2026'if p*n<0 else 'zero'
  ct[when]+=1
  x,z=[val(i,y,0,t)for t in b];assert min(x,z)>0
  tr.append([i,y,o,p,n,x,z,int(min(abs(o)/x,abs(n)/z)>D('.05')),n-o,when])
 for width in [1,3]:
  for j in [0,1]:
   u,v=[{y:sum(val(i,x,j,t) for x in range(y-width//2,y+width//2+1))for y in range(1990+width//2,2023-width//2)}for t in b]
   a,c=[min(y for y in t if t[y]==max(t.values()))for t in (u,v)]
   strong=int(min(u[a]/u[c],v[c]/v[a])>=D('1.05'))
   peaks.append([i,names[i],width,['territorial','consumption'][j],a,c,c-a,strong])
for i in land:
 u,v=[sum(val(i,y,3,t)for y in yrs)for t in b]
 ls.append([i,names[i],u,v,v-u,int(u*v<0),int(u*v<0 and min(abs(u),abs(v))>100)])
assert len(tr)==312 and len({r[0]for r in tr})==62 and sum(r[7] for r in tr)==109
assert ct=={'2025':303,'2026':8,'zero':1}
assert sum(t[5]for t in ls)==9 and sum(t[6]for t in ls)==2
assert all(any(r[0]=='GRC' and r[1]==y and r[2]<0<r[4] for r in tr)for y in range(2010,2023))
for width,j,h,strict in [(1,'territorial',8,0),(1,'consumption',17,9),(3,'territorial',3,0),(3,'consumption',14,7)]:
 a=[r for r in peaks if r[2]==width and r[3]==j and abs(r[6])>=5]
 assert len(a)==h and sum(r[-1]for r in a)==strict
write('revisions','code year old mid new base24 base26 large5 change when',tr)
write('peak_years','code area window_years measure peak_2024 peak_2026 shift higher_by_5pct',peaks)
write('land','code area sum24 sum26 change flips both_above_100',ls)
print('Verified 312 trade reversals, 464 peak comparisons and 197 land-use totals.')
# Swap one reported component at a time, preserving the old value of the other.
classified=[]
for i,y,o,p,n,x,z,h,_,_ in tr:
 c0,c1=[val(i,y,1,s)for s in b]
 one,two=c1-x,c0-z
 tag={(True,False):'consumption_only',(False,True):'territorial_only',(True,True):'both_sufficient',(False,False):'joint_only'}[one*n>0,two*n>0]
 classified.append([i,y,c0,x,c1,z,o,n,one,two,tag,h,int(min(abs(one),abs(two))<=D('.002'))])
write('components','code year consumption24 territory24 consumption26 territory26 trade24 trade26 change_consumption_only change_territory_only category large5 near_zero',classified)
print('component substitution',collections.Counter(r[10]for r in classified),collections.Counter(r[10]for r in classified if r[11]),sum(r[-1]for r in classified),sum(r[-1]for r in classified if r[11]))
