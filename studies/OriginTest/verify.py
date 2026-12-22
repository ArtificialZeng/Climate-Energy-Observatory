"""Regression and independence checks, standard library only."""
from pathlib import Path
from freeze import read,sha
import tempfile,shutil,subprocess,sys
def main():
 assert sha('protocol71.txt')==Path('protocol71.sha').read_text().split()[0]
 with tempfile.TemporaryDirectory() as d:
  for name in ['freeze.py','scoring.py','zenodo.csv','vintage_sources.csv','energy_ratios.csv']:shutil.copy(name,d)
  subprocess.run([sys.executable,'-c','import scoring;scoring.estimate()'],cwd=d,check=True)
  assert sha('estimates.csv')==sha(Path(d,'estimates.csv'))
 m={r['method']:r for r in read('accuracy.csv')if r['subset']=='common'}
 assert min(m,key=lambda v:float(m[v]['mae']))=='A'
 assert [int(m[k]['t10'])for k in ['zero','A','B','C','D']]==[51,49,49,71,71]
 x=list(read('cases.csv'));assert len(x)==120 and sum(t['status']=='TP'for t in x)==66
 assert [t['iso']for t in x if t['status']=='FP']==['AZE','MOZ','SAU']
 assert [t['iso']for t in x if t['status']=='FN']==['TGO']
 a=[r for r in read('direction.csv')if r['actual_switch']=='1']
 assert [(t['year'],t['iso'])for t in a]==[(str(y),i)for y in (2023,2024)for i in (['ARG','JAM','MYS']+(['OMN']if y==2024 else []))]
 assert sum(t['estimated_switch']!=t['actual_switch']for t in read('direction.csv'))==0
 for rule,total in [('A',(7,0,0)),('B',(7,0,0)),('C',(5,2,2)),('D',(5,2,2)),('constant_2023',(7,0,0)),('national_only',(5,0,2))]:
  rows=[r for r in read('variants.csv')if r['rule']==rule]
  assert tuple(sum(int(r[k])for r in rows)for k in ('tp','fp','fn'))==total
 print('Estimates identical without cells.csv. Label, error and sign controls checked.')
if __name__=='__main__':main()
