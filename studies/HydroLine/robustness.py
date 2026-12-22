from hydro import *
def study():
 old=data('old');latest=data('new')
 ms=mths[-12:];rows=[];ident=[];scenario=[]
 for ver,x in [('old',old),('new',latest)]:
  for scope in ['World','World minus China','World minus US','World minus both','Constant panel']:
   names={'World':[],'World minus China':['China'],'World minus US':['United States'],'World minus both':['China','United States']}.get(scope)
   if scope=='Constant panel':names=[i for i,p in x.items()if i!='World' and all({A,H,S,W,T}<=p.get(t,{}).keys() for t in mths)]
   def get(t,c):
    v=sum(x[i][t][c]for i in names)
    return F((v if scope=='Constant panel' else x['World'][t][c]-v),days[t])
   for i in range(12,95):
    t=mths[i-12:i];s=[get(m,S)for m in t];w=[get(m,W)for m in t];a=[v+r for v,r in zip(s,w)]
    low=min(a);peak=max(get(m,H)for m in mths[:i]);best=bestpair(s,w)
    rows.append([ver,scope,len(names),t[-1],val(low),val(best),val(peak),val(low-peak),val(best-low),int(low==best),int(low>peak)])
  for name in ['Spain','Brazil']:
   for y in [2019,2025]:
    for t in mths:
     if int(t[:4])!=y:continue
     v=x[name][t];ident.append([ver,name,t,v[A],v['Fossil'],v[A]-v['Fossil']])
 # Replace only reported country changes in common rows. Keep World residual and new additions as published.
 for market in ['Spain','China','Netherlands','Chile','all matched']:
  for metric in ['total','daily']:
   def hypothetical(t,c):
    delta=sum(p[t][c]-old[i][t][c]for i,p in latest.items()if i!='World'and (i==market or market=='all matched')and c in p.get(t,{})and c in old.get(i,{}).get(t,{}))
    return F(latest['World'][t][c]-delta,days[t] if metric=='daily' else 1)
   z={t:hypothetical(t,A)for t in ms};h={t:hypothetical(t,H)for t in mths}
   lo=min(z,key=z.get);hi=max(h,key=h.get)
   scenario.append([market,metric,lo,hi,val(z[lo]),val(h[hi]),val(z[lo]-h[hi]),sum(v>h[hi]for v in z.values())])
 save('counter','market metric low high floor peak gap clear',scenario)
 save('geography','release scope n end floor best hydro gap shortfall optimal passes',rows)
 save('crossovers','release market month wind_solar fossil gap',ident)
if __name__=='__main__':study()
