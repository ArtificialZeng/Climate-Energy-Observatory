from hydro import *
def main():
 prior=data('old');new=data('new')
 out=[];constant=[];detail=[]
 for t in mths:
  for k in [A,W,S,H,T,'Fossil']:
   def sample(db):return {i:v[t][k]for i,v in db.items()if i!='World' and k in v.get(t,{})}
   old=sample(prior);recent=sample(new)
   dm=new['World'][t][k]-prior['World'][t][k]
   paired={i:recent[i]-old[i]for i in sorted(set(old)&set(recent)) if recent[i]!=old[i]}
   for i,d in paired.items():detail.append([t,k,i,old[i],recent[i],d])
   d=sum(paired.values())
   out.append([t,k,dm,len(old),len(recent),len(paired),d,paired.get('Spain',0),dm-d,dm-sum(recent.values())+sum(old.values())])
   if (t,k)in [('2026-02',A),('2024-07',H),('2025-12',A),('2024-07',A)]:print(t,k,dm,len(paired),d,sorted(paired.items(),key=lambda i:-abs(i[1]))[:8])
 print('most frequent changes')
 from collections import Counter
 print(Counter(i[2]for i in detail).most_common(6))
 save('revisions','date series world_change old_n new_n changed_n same_market_change spain world_minus_same world_minus_listed',out)
 save('changed','date series market old_gwh new_gwh change',detail)
if __name__=='__main__':main()
