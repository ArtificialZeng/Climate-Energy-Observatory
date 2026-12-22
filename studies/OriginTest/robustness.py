"""Post hoc checks for specificity, concentration and sign changes."""
from scoring import *
def main():
 q={(int(r['edition']),int(r['year']),r['iso']):r for r in read('vintage_sources.csv')}
 p={(int(r['year']),r['iso'],f):D(r[f])for r in read('zenodo.csv')if r['edition']=='2026'for f in fuels if r[f]}
 ratios={(r['iso'],r['fuel']):r for r in read('energy_ratios.csv')}
 book=load();flags=labels()[2025,2022]
 sel=list(read('cases.csv'))
 risks={(int(t['year']),t['iso']):(-D(t['transfers'])*D('3.664'),(D(t['consumption'])-D(t['territory']))*D('3.664')) for t in read('cells.csv')if t['edition']=='2026'and t['transfers']and t['consumption']and t['territory']}
 rows=[];sets=[];trims=[];bylabel=[];breaks=[]
 for year in [2023,2024]:
  g=book[2026,year]
  def classify(i,f,k):
   h=q[2025,2022,i][f]
   return {'A':h=='UN energy','broad':h in ('UN energy','CDIAC2025'),'CDIAC':h=='CDIAC2025','next':'UN energy'in q[2025,2023,i][f],'all':True,'zero':False}[k]
  for k in ('zero','A','broad','CDIAC','next','all'):
   err=[];truth=[];called=[];missing=[];panel=[]
   for r in sel:
    i=r['iso'];b,a=risks[year,i];assert a-b==g[i]
    fs=[f for f in fuels if classify(i,f,k)];x=D(0);miss=False
    for f in fs:
     rate=ratios[i,f]
     u,v=p.get((2022,i,f)),p.get((2023,i,f))
     if u==0 and v==0:continue
     if u==None or v==None or not (rate['g23'] and rate['g24']):miss=True;break
     x+=(u*D(rate['g23'])-v)*(D(rate['g24'])if year==2024 else 1)
    if miss:missing.append(i);continue
    if year==2024 and k=='A':assert x==D(r[k])
    if a*b<0:truth.append(i)
    if (b+x)*b<0:called.append(i)
    err.append(abs(x-g[i]));panel.append(i)
    if k=='A':
     rows.append([year,i,b,a,b+x,int(a*b<0),int((b+x)*b<0),abs(x-g[i])])
   sets.append([year,k,len(err),len(missing),sum(err)/len(err),sum(abs(g[i])for i in panel)/len(panel),'+'.join(truth),'+'.join(called),'+'.join(missing)])
  ranked=sorted((r for r in rows if r[0]==year),key=lambda t:-abs(g[t[1]]))
  for n in (0,1,3,5,10):
   sub=ranked[n:];es=sum(t[-1]for t in sub);b=sum(abs(g[t[1]])for t in sub)
   trims.append([year,n,len(sub),es/len(sub),b/len(sub),1-es/b])
  for th in ('.00001','.0001','.001','.002','.005','.01','.1','1','10'):
   splits=Counter((bool(flags[i]),abs(v)>D(th))for i,v in g.items())
   breaks.append([year,th,*[splits[u]for u in ((1,1),(1,0),(0,1),(0,0))]])
  for label in ['UN energy','CDIAC2025','broad','NGHGI','Energy Institute and UN energy']:
   def flag(i):
    return any(q[2025,2023 if label.startswith('Energy')else 2022,i][f] in (['UN energy','CDIAC2025']if label=='broad'else [label])for f in fuels)
   splits=Counter((flag(i),abs(v)>cut)for i,v in g.items())
   bylabel.append([year,label,*[splits[u]for u in ((1,1),(1,0),(0,1),(0,0))]])
 emit('direction.csv','year iso transfer_net subtraction reconstructed_subtraction actual_switch estimated_switch absolute_error',rows)
 emit('sensitivity.csv','year terms n omitted mae base_mae actual estimated missing',sets)
 emit('trim.csv','year drop n mae base_mae reduction',trims)
 emit('labels_test.csv','year label tp fp fn tn',bylabel)
 emit('threshold.csv','year threshold tp fp fn tn',breaks)
if __name__=='__main__':main()
