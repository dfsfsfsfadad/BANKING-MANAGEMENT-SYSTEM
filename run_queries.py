from pathlib import Path
import sqlite3,csv
ROOT=Path(__file__).resolve().parent
con=sqlite3.connect(':memory:')
con.execute('PRAGMA foreign_keys=ON')
for f in ('01_create_tables.sql','02_insert_data.sql','03_constraints.sql'):
 con.executescript((ROOT/'database'/f).read_text(encoding='utf-8'))
con.commit()
out=ROOT/'results'/'query_results';out.mkdir(parents=True,exist_ok=True)
for file in sorted((ROOT/'queries').glob('*.sql')):
 buf='';i=0
 for line in file.read_text(encoding='utf-8').splitlines(True):
  buf+=line
  if sqlite3.complete_statement(buf):
   sql=buf.strip();buf=''
   if not sql or all(x.strip().startswith('--') for x in sql.splitlines()):continue
   cur=con.execute(sql)
   if cur.description:
    i+=1
    with (out/f'{file.stem}_{i:02}.csv').open('w',newline='',encoding='utf-8-sig') as f:
     w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(cur.fetchall())

 con.rollback()
 print('OK',file.name)
print('Done.')
