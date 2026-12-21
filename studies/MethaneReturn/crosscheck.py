"""Independent SQL check. Supply UNEP MARS CSV zip as the sole argument."""
import sqlite3,zipfile,io,csv,sys
db=sqlite3.connect(':memory:')
z=zipfile.ZipFile(sys.argv[1])
def read(s):return csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_'+s+'.csv')))
db.executescript('create table p(k,d,b,t,a);create table s(k primary key,f,c);')
db.executemany('insert into p values(?,?,?,?,?)',((r['source_id'],r['plume_date_utc'],r['notified'],r['satellite'],r['insert_date']) for r in read('plumes')))
db.executemany('insert into s values(?,?,?)',((r['source_id'],r['feedback'],r['country']) for r in read('sources')))
db.executescript("""
create view flags as select k,date(d) day,t,a from p where b='True' and k<>'';
create view cohorts as
select k,
count(distinct case when day between '2025-01-01' and '2025-12-31' then day end) x,
count(distinct case when day between '2026-01-01' and '2026-10-31' then day end) y,
count(distinct case when day between '2026-01-01' and '2026-10-31' then t end) sensors,
julianday(max(day))-julianday(min(day)) span from flags group by k;
""")
def verify(q,target):
 result=db.execute(q).fetchall()
 if result!=target:sys.exit(f'Unexpected totals: {result}')
 print(result)
verify('select count(*),sum(x>0),sum(y),sum(span>=365),sum(span>=365 and f="No") from cohorts join s using(k)',[(2397,975,3558,294,209)])
verify("""select case when x>=10 then 3 when x>=2 then 2 else 1 end grp,
count(*),sum(y>0),sum(y),sum(y>0 and f='No') from cohorts join s using(k)
where x>0 group by grp order by grp desc""",[(3,50,40,708,22),(2,283,141,654,96),(1,642,99,167,86)])
verify('select count(distinct c),sum(sensors>=2) from cohorts join s using(k) where x>=10',[(12,37)])
verify('select sum(y>0),count(*),sum(y) from cohorts join s using(k) where x>=10 and c<>"Turkmenistan"',[(21,28,203)])
verify("select sum(y>0),count(*) from cohorts where k in (select k from flags where day like '2025-%' and a<'2026-01-01' group by k having count(distinct day)>=10)",[(37,46)])
