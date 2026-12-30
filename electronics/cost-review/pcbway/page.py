"""Make an offline quote worksheet from the checked batches."""
import csv, json
from decimal import Decimal
from pathlib import Path
here=Path(__file__).resolve().parent
def read(name):
    with (here/name).open(encoding='utf8') as f:return list(csv.DictReader(f))
jobs=read('jobs.csv')
costs=read('costs.csv')
labels=['CyberBrick','Spider','Roller · carrier','Roller · power']
columns=['parts','reserve','blanks','assembly','inspection','freight','program_checkout']
cases=['Planning','Shared freight','Lean quote','Per-robot target']
def cents(n):return int(Decimal(n)*100)
table=[]
for i,case in enumerate(cases):
    rows=[r for r in costs if r['scenario']==case]
    if i:rows=costs[:2]+rows
    assert [r['board'] for r in rows]==[j['board'] for j in jobs]
    values=[[cents(r[c]) for c in columns] for r in rows]
    assert all(sum(v)==cents(r['total']) for r,v in zip(rows,values))
    assert sum(map(sum,values))==[90331,87831,82408,77123][i]
    table.append(values)
data=dict(jobs=jobs,values=table,names=labels)
template=(here/'template.html').read_text(encoding='utf8')
assert template.count('/*DATA*/')==1
(here/'plan.html').write_text(template.replace('/*DATA*/',json.dumps(data,separators=(',',':'))),encoding='utf8')
