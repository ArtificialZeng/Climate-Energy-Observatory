"""Choose one or two fuel terms without consuming any 2024 values.  Retrospective study."""
from freeze import read,emit
from decimal import Decimal as D,getcontext
from itertools import combinations
getcontext().prec=38
fuels=['Coal','Oil','Gas'];eps=D('0.00001')
def gaps(year):
 out={}
 for t in read('cells.csv'):
  if t['edition']!='2026' or int(t['year'])!=year:continue
  if all(t[f]for f in ('territory','consumption','transfers')):
   out[t['iso']]=(D(t['consumption'])+D(t['transfers'])-D(t['territory']))*D('3.664')
 assert len(out)==120
 return out
def frame():
 d22=gaps(2022);d23=gaps(2023)
 v={(t['iso'],int(t['year']),f):D(t[f])for t in read('zenodo.csv')if t['year'] in ('2022','2023')and t['edition']=='2026'for f in fuels if t[f]and D(t[f])>0}
 rates={(t['iso'],t['fuel']):(t['area'],D(t['g23']))for t in read('energy_ratios.csv')if t['g23']}
 for i in sorted(d23):
  if abs(d23[i])<=D('.002'):continue
  m={}
  for f in fuels:
   if (i,f)not in rates or not all((i,y,f)in v for y in (2022,2023)):continue
   k,g=rates[i,f];p,q=v[i,2022,f],v[i,2023,f]
   m[f]=(p,q,k,g,p*g-q)
  yield i,d22[i],d23[i],m
def choose(d,h,m):
 solo=[];pairs=[]
 for f,(p,q,k,g,b)in m.items():
  if p+d<=0:continue
  solo.append((abs(b+d*g-h),[f],[d]))
 for f,l in combinations(m,2):
  p,q,k,g,b=m[f];t,u,z,w,r=m[l]
  if g==w:continue
  x=(h-b-r-d*w)/(g-w);y=d-x
  if min(p+x,t+y)<=0:continue
  pairs.append((abs(x)+abs(y),[f,l],[x,y]))
 if not solo and not pairs:return [],[]
 return min(solo if solo and (min(solo)[0]<=eps or not pairs)else pairs)[1:]
def main():
 out=[]
 for i,d,h,m in frame():
  fs,ds=choose(d,h,m)
  if not fs:out.append([i,d,h,0,'','','','','','','','','']);continue
  v=[]
  for f,x in zip(fs,ds):
   p,q,k,g,b=m[f];v.append((f,k,x,b+g*x))
  u=sum(a[-1]for a in v)
  out.append([i,d,h,len(v),*[x for row in v for x in row],*(['']*4 if len(v)==1 else []),abs(u-h)])
 assert len(out)==67
 emit('selection.csv','iso gap22 gap23 terms fuel1 area1 offset22_1 offset23_1 fuel2 area2 offset22_2 offset23_2 training_error',out)
if __name__=='__main__':main()
