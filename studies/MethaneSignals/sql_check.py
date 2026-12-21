"""Independent recount in SQLite. Run without arguments for the grouped extract or pass a frozen UNEP ZIP."""
import sqlite3,zipfile,io,csv,sys,hashlib
from pathlib import Path
db=sqlite3.connect(':memory:')
def create(name,cols,rows):
    db.execute(f"CREATE TABLE {name} ({','.join(cols)})")
    db.executemany(f"INSERT INTO {name} VALUES({','.join('?'for k in cols)})",([r[k]for k in cols]for r in rows))
with open('groups.csv')as fp:
    group=csv.DictReader(fp)
    create('g',group.fieldnames,group)
with open('cells.csv')as fp:
    for r in csv.DictReader(fp):
        counts=dict(db.execute('SELECT frequency,sum(sources) FROM g WHERE feedback=? AND status=? GROUP BY frequency',(r['feedback'],r['status'])))
        assert sum(counts.values())==int(r['total'])
        for k in set(r)-{'feedback','status','total'}:assert counts.get(k,0)==int(r[k])
if len(sys.argv)>1:
    raw=Path(sys.argv[1]).read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a'
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        def load(name):
            return csv.DictReader(io.TextIOWrapper(z.open('unep_methanedata_detected_'+name+'.csv'),encoding='utf-8-sig'))
        create('s','source_id country source_type sector notified feedback emission_status persistency persistency_category'.split(),load('sources'))
        create('p','source_id plume_date_utc notified'.split(),load('plumes'))
    db.executescript("""
    CREATE TEMP VIEW raw AS
    WITH obs AS (SELECT source_id, min(CASE WHEN notified='True' THEN plume_date_utc END) a,
      max(plume_date_utc) b FROM p GROUP BY source_id)
    SELECT printf('C%02d',dense_rank() over (order by country)) country_group,
       printf('T%02d',dense_rank() over (order by source_type)) source_type_group,
       substr(a,1,4)||'Q'||((cast(substr(a,6,2) as int)+2)/3) first_flag_quarter,
       substr(b,1,4)||'Q'||((cast(substr(b,6,2) as int)+2)/3) last_plume_quarter,
       cast((substr(b,1,10)<'2026-05-21') as text) quiet_7mo, feedback,
       coalesce(nullif(emission_status,''),'Blank') status,
       case when persistency='' then 'Undetermined' when cast(persistency as real)=0 then 'absent'
            else persistency_category end frequency
    FROM s join obs using(source_id)
    WHERE sector='Oil and Gas' and s.notified='Yes' and feedback!='Not Applicable' and a is not null;
    CREATE TEMP VIEW counts AS SELECT *,cast(count(*)as text) FROM raw GROUP BY 1,2,3,4,5,6,7,8;
    """)
    for a,b in [('counts','g'),('g','counts')]:
        assert db.execute('SELECT * FROM '+a+' EXCEPT SELECT * FROM '+b).fetchall()==[]
    print('Direct SQLite reconstruction matches every grouped count.')
samples={'tracked':'1','zero_frequency':"frequency='absent'",'zero_two':"frequency='absent' AND status IN ('Potentially ceased','In review')"}
with open('matched.csv')as fp:
    rows=list(csv.DictReader(fp))
for r in rows:
    keys=r['strata'].split(' + ')
    assert set(keys)<={'country_group','first_flag_quarter','last_plume_quarter','source_type_group'}
    q="""
    WITH t AS (SELECT
      sum((feedback='Yes')*sources) a,sum((feedback='No')*sources) b,
      sum((feedback='Yes' and status='Potentially ceased')*sources) y,
      sum((feedback='No' and status='Potentially ceased')*sources) n
      FROM g WHERE """+samples[r['sample']]+' GROUP BY '+','.join(keys)+""")
    SELECT count(*),sum(a),sum(b), 100.0*sum(1.0*(b*y-a*n)/(a+b))/sum(1.0*a*b/(a+b))
    FROM t WHERE min(a,b)>=?"""
    c,y,n,diff=db.execute(q,(int(r['min_each']),)).fetchone()
    assert [c,y,n]==[int(r[x])for x in ('cells','yes_total','no_total')]
    assert abs(diff-float(r['gap_pp']))<0.000006
assert len(rows)==72 and __debug__
print('Verified all 10 cross-tab rows and all 72 common-support contrasts.')
