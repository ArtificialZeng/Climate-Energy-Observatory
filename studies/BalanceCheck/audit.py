"""Offline reconstruction. No outside packages. All emissions outputs in MtCO2."""
from freeze import read,emit
from decimal import Decimal as D
from collections import defaultdict
C=D('3.664');eps=D('.002')
def q(v):return f'{v:.6f}'
def key(t):return (int(t['edition']),t['iso'],int(t['year']))
raw={key(t):t for t in read('cells.csv')}
ow={key(t):t for t in read('snapshots.csv')if t['edition']!='catalog'}
cat={(t['iso'],int(t['year'])):t for t in read('snapshots.csv')if t['edition']=='catalog'}
names={t['iso']:t['name']for t in ow.values()}
zen={key(t):D(t['total'])for t in read('zenodo.csv')if t['iso']and t['total']}
series={};out=[];cases=[];external=[];full=defaultdict(list)
for k,t in sorted(raw.items()):
 e,i,y=k
 if not all(t[m] for m in ['territory','consumption','transfers']):continue
 T,P,X=[C*D(t[m])for m in ('territory','consumption','transfers')]
 A=P-T;B=-X;R=A-B;opp=int(A*B<0)
 series[k]=(A,B,R);full[e,y].append(k)
 row=[e,i,names.get(i,i),y,*map(q,(T,P,X,A,B,R)),opp,t['territory_at'],t['consumption_at'],t['transfers_at']]
 out.append(row)
 if e==2026 and y>=2022:
  z=zen[k];oc=D(cat[i,y]['trade']);op=D(ow[k]['trade'])
  assert max(abs(T-z),abs(oc-A),abs(op-A))<=eps
  external.append([i,y,*map(q,(T,z,P+X,A,B,op,oc))])
  if opp:cases.append(row+[op,oc])
head='edition iso economy year territorial consumption transfer_raw subtraction negated_transfer gap opposite territorial_at consumption_at transfer_at'
emit('balance.csv',head,out)
emit('opposite.csv',head+' owid_pinned owid_catalog',cases)
emit('against_sources.csv','iso year territorial zenodo implied_territorial subtraction negated_transfer owid_pinned owid_catalog',external)
assert len(cases)==7 and len(external)==360
def stats(keys):
 r=[series[k]for k in keys];s=[abs(d)for a,b,d in r]
 return [len(s),*[sum(x>u for x in s)for u in [eps,D('.1'),D('1')]],sum(a*b<0 for a,b,_ in r),sum(a*b<0 and min(abs(a),abs(b))>1 for a,b,_ in r),q(sum(s)),q(max(s)),q(sum(x[-1]for x in r))]
met='n over_002 over_01 over_1 opposite opposite_both_over_1 sum_abs max_abs signed_sum'
yearly=[[e,y,*stats(ks)] for (e,y),ks in sorted(full.items())]
emit('yearly.csv','edition year '+met,yearly)
fixed=[i for i in set(t[1]for t in series)if all((e,i,y)in series for e in range(2023,2027)for y in range(1990,2022))]
tot=[]
for e in range(2023,2027):
 end=max(y for j,y in full if j==e)
 for label,keys in [('all',[k for k in series if k[0]==e]),('fixed_1990_2021',[(e,i,y)for i in fixed for y in range(1990,2022)]),('latest',full[e,end])]:
  tot.append([e,label,end if label!='fixed_1990_2021'else 2021,*stats(keys)])
  print(*tot[-1])
emit('editions.csv','edition panel end '+met,tot)
print('last years',yearly[-4:])
assert [t[4:8]for t in yearly[-2:]]==[[57,25,3,2],[57,26,4,2]]
years=range(1990,2023)
sample=[i for i in sorted(names)if all(all(ow.get((e,i,y),{}).get(f)for f in ['consumption','territorial','trade'])for e in [2024,2026]for y in years)]
rev=lambda a,b:int(a*b<0)
overlap=[]
for i in sample:
 for y in years:
  keys=[(e,i,y) for e in [2024,2026]];p=[D(ow[k]['trade'])for k in keys];a,b,_=zip(*(series[k]for k in keys))
  assert rev(*p)==rev(*a)==rev(*b)
  overlap.append([i,y,*p,*map(q,a+b),rev(*p)])
emit('overlap.csv','iso year owid24 owid26 subtraction24 subtraction26 negated24 negated26 flip',overlap)
assert len(overlap)==3828 and sum(t[-1] for t in overlap)==312
land=[];counts=[];panels={};mods=['blue','oscar','luce'];ed=[2024,2025,2026]
panel=[i for i in sorted(names)if all(ow.get((e,i,y),{}).get('land')for e in ed for y in years)]
assert len(panel)==197
for e in ed:
 errors=[]
 for i in panel:
  for y in years:
   k=e,i,y;values=[C*D(raw[k][f])for f in mods];m=sum(values)/3
   published=D(ow[k]['land']);errors.append(abs(published-(m if e==2026 else values[0])))
   panels[k]=[published,values[0],m,*values[1:]]
 print('land',e,len(errors),max(errors));assert max(errors)<D('.001')
for start in [1990,2000,2010,2013]:
 records=[]
 for i in panel:
  a,b=[[sum(v)for v in zip(*(panels[e,i,y]for y in range(start,2023)))]for e in (2024,2026)]
  p,u,v=[rev(m,n) for m,n in zip(a,b)][:3]
  records.append([start,i,names[i],*map(q,a+b),p,u,v,int(p and not (u or v))])
 land.extend(records)
 counts.append([start,2022,len(records),*[sum(t[j]for t in records) for j in [-4,-3,-2,-1]],' '.join(t[1]for t in records if t[-1])])
 print('window',*counts[-1])
emit('land.csv','start iso economy published24 blue24 mean24 oscar24 luce24 published26 blue26 mean26 oscar26 luce26 published_flip blue_flip mean_flip neither_fixed',land)
emit('windows.csv','start end n published blue mean neither_fixed economies',counts)
assert counts[0][3:7]==[9,2,2,7]
# Totals of matched national rows. These never stand for a world total.
sums=[];omit=[]
consistent=set.intersection(*({k[1] for k in full[2026,y]}for y in range(1990,2025)))
assert len(consistent)==119
for year in range(1990,2025):
 keys=full[2026,year]
 a,b=map(sum,zip(*(series[k][:2]for k in keys)))
 c,d=map(sum,zip(*(series[k][:2]for k in keys if k[1]in consistent)))
 w=[]
 for k in keys:
  u,v,_=series[k]
  w.append(rev(a-u,b-v))
  omit.append([year,k[1],q(a-u),q(b-v),w[-1]])
 sums.append([year,len(keys),q(a),q(b),q(a-b),rev(a,b),q(c),q(d),rev(c,d),sum(w)])
assert [t[0] for t in sums if t[5]]==[2023,2024]
assert [t[-1]for t in sums[-2:]]==[100,98]
emit('subtotals.csv','year n subtraction negated_transfer gap opposite fixed119_a fixed119_b fixed119_opposite opposite_after_omission',sums)
emit('omissions.csv','year omit subtraction negated_transfer opposite',omit)
print('Subtotals',sums[-2:])
