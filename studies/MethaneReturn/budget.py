"""Expected flagged follow-up source-days, with a uniform allocation of the remaining slots at the cutoff."""
import csv
for r in csv.DictReader(open('budget_inputs.csv')):
 a,n,t,p,q,lo,hi=[int(r[x])for x in ['above','unfilled','tie_pool','above_days','tied_days','min_days','max_days']]
 assert a+n==50 and t>=n
 estimate=p+n*q/t
 assert lo<=estimate<=hi
 if r['baseline']=='2025':
  assert round(estimate,1)=={'frequency':637.0,'random':61.5,'recency':564.9}[r['criterion']]
 print(r['baseline'],r['criterion'],round(estimate,2),lo,hi)
