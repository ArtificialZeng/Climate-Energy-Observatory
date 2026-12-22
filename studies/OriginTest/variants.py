"""Paired controls. Do not optimize the sign threshold or refit any country."""
from scoring import *
def main():
 r=list(read('direction.csv'))
 flags=labels()[2025,2022]
 p={(int(t['edition']),int(t['year']),t['iso'],f):D(t[f])for t in read('zenodo.csv')for f in fuels if t[f]}
 w={(t['iso'],t['fuel']):t for t in read('energy_ratios.csv')}
 table=[]
 for rule in ['A','B','C','D','flat_energy','prior_energy','constant_2023','national_only','no_adjustment']:
  for year in [2023,2024]:
   fail=[];false=[];correct=[];raw=[];reverse=[];ms=0
   for t in r:
    if int(t['year'])!=year:continue
    i=t['iso'];a,b=D(t['subtraction']),D(t['transfer_net']);s=D(0)
    for f in flags[i]:
     z=w[i,f];x,y=D(z['g23']),D(z['g24'])
     if rule=='no_adjustment'or (rule=='national_only'and z['area']!=i):continue
     if rule=='flat_energy':x=y=D(1)
     if rule=='prior_energy':x,y=D(z['g22']),x
     u=p[2025 if rule in ('C','D')else 2026,2022,i,f];v=p[2026,2023,i,f]
     if year==2023 or rule=='constant_2023':s+=u*x-v
     elif rule in ('B','C'):s+=u*x*y-p[2026,2024,i,f]
     else:s+=(u*x-v)*y
    seen=a*b<0;estimate=b*(b+s)<0
    if seen and estimate:correct.append(i)
    elif seen:fail.append(i)
    elif estimate:false.append(i)
    if a*(a-s)<0:reverse.append(i)
    raw.append(abs(s-a+b))
   table.append([rule,year,len(raw),sum(raw)/len(raw),len(correct),len(false),len(fail),'+'.join(correct),'+'.join(false),'+'.join(fail),'+'.join(reverse)])
 emit('variants.csv','rule year n mae tp fp fn matched extra missed reverse_flags',table)
if __name__=='__main__':main()
