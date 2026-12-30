"""Offline PCBWay purchasing plan, USD. No uploads, no customer credentials."""
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from collections import Counter
import csv, json, hashlib
here=Path(__file__).resolve().parent
assert __debug__
def rows(p):
    with (here/p).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def write(name,lines):
    with (here/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,lines[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(lines)
def money(x):return D(x).quantize(D('.01'),rounding=ROUND_HALF_UP)
def load(f):return json.loads((here/f).read_bytes())
def h(f):return hashlib.sha256(f.read_bytes()).hexdigest()
names=['CyberBrick','Spider','R09','G']
def fits(n,places,types,pth):
    # The rule's main text says under 600. None of these cases lies on the boundary.
    return 1<=n<=20 and places<=200 and types<=100 and n*places<600 and n*pth<=100
def dimensions(meta):
    if 'faces' in meta:return (meta['faces']['F.Cu'],meta['faces']['B.Cu'],meta['types'],sum(meta['pth_by_ref'].values()))
    return (meta['top_fitted'],0,meta['types'],sum(meta['through_joints'].values()))
def buckets(capacity):
    assert len(capacity)==3 and set(capacity)<={1,2}
    return [m for m,n in zip(['Jan','Feb','Mar'],capacity) for _ in range(n)][:4]+['Apr']*max(0,4-sum(capacity))

small=load('controller-check.json')
roller=load('../native.json')
for d in roller.values():
    for src,digest in d['sha256'].items():
        assert h(here.parent.parent/d['directory']/src)==digest
inputs=rows('controller-counts.csv')
rates={r['mpn']:r for r in rows('controller-rates.csv')}
assert len(rates)==len(inputs)==49 and {r['mpn'] for r in inputs}==set(rates)
bom={b:Counter() for b in names}
basket=[]
for r in inputs:
    m=r['mpn']
    for i,key in enumerate(['cyber','spider']):
        qty=2*int(r[key])
        if not qty:continue
        lot=int(rates[m]['lot'])
        buy=((qty+lot-1)//lot)*lot
        bom[names[i]][m]=qty
        basket.append(dict(board=names[i],mpn=m,fitted=qty,priced=buy,
             usd=money(D(rates[m]['usd_reference'])*buy),basis=rates[m]['basis']))
write('controller-pricing.csv',sorted(basket,key=lambda r:-r['usd']))
rollers=rows('../buy-list.csv')
for r in rollers:
    bom[r['board']][r['mpn']]+=int(r['fitted_two'])
orders=[]
for i,b in enumerate(names):
    meta=small['R9-P3'].get(b) or roller[b]
    assert meta['layers']==4
    if i<2:assert meta['manifest_match'] and dimensions(meta)==dimensions(small['R9-P4'][b])
    top,bottom,types,pth=dimensions(meta)
    n=2
    placements=top+bottom
    assert placements*n==sum(bom[b].values()) and types==len(bom[b])
    assert fits(n,placements,types,pth)
    maxn=max(k for k in range(1,21) if fits(k,placements,types,pth))
    orders.append(dict(order=i+1,board=b,units=n,thickness_mm=meta['thickness_mm'],top_each=top,
                       bottom_each=bottom,types=types,placements=n*placements,pth_each=pth,
                       pth_batch=pth*n,max_numeric=maxn,assembly_usd=29,
                       three_month=['Jan','Feb','Mar A','Mar B'][i],
                       two_month=['Jan A','Jan B','Feb A','Feb B'][i],
                       one_per_month=['Jan','Feb','Mar','Apr'][i],status='HOLD'))
assert [r['max_numeric'] for r in orders]==[5,2,2,3]
assert [r['pth_batch'] for r in orders]==[8,68,94,54]
assert sum(r['assembly_usd'] for r in orders)==116
assert buckets([1,1,2])==['Jan','Feb','Mar','Mar']
assert buckets([1,1,1])==['Jan','Feb','Mar','Apr'] and buckets([2,2,2])==['Jan','Jan','Feb','Feb']
write('jobs.csv',orders)
shared=[]
for m in sorted(set().union(*bom.values())):
    qty=[bom[n][m] for n in names]
    if sum(x>0 for x in qty)<2:continue
    shared.append(dict(mpn=m,**dict(zip(names,qty)),across_all_jobs=sum(qty),
                       check='Match brand, suffix, lot and remaining usable count before credit'))
assert sum(x['CyberBrick']>0 and x['Spider']>0 for x in shared)==39
assert sum(x['R09']>0 and x['G']>0 for x in shared)==5
write('shared.csv',shared)
# Optional credit screen. Reuse only surplus from the first lot, no pooling by default.
credit=[]
for r in shared:
    m=r['mpn']
    if not r['CyberBrick'] or not r['Spider']:continue
    lot=int(rates[m]['lot'])
    def packs(n):return (n+lot-1)//lot
    avoid=(packs(r['CyberBrick'])+packs(r['Spider'])-packs(r['CyberBrick']+r['Spider']))*lot
    if avoid:credit.append(dict(mpn=m,avoidable_buy_qty=avoid,maximum_lot_credit=money(avoid*D(rates[m]['usd_reference']))))
write('lot-credit.csv',credit)
print('Shared across two or more jobs',len(shared),'theoretical small-board lot savings',sum(r['maximum_lot_credit']for r in credit))
parts={b:sum(r['usd'] for r in basket if r['board']==b) if b in names[:2] else
         sum(D(r['target']) for r in rollers if r['board']==b) for b in names}
assert parts['G']+parts['R09']==D('119.83')
fees=['parts','reserve','blanks','assembly','inspection','freight','program_checkout']
costs=[]
def cost(case,b,margin,blanks,inspect,freight,setup):
    row=dict(scenario=case,board=b,parts=parts[b],reserve=money(parts[b]*D(margin)),
             blanks=money(blanks),assembly=money(29),inspection=money(inspect),
             freight=money(freight),program_checkout=money(setup))
    row['total']=sum(row[k] for k in fees)
    costs.append(row)
for b in names[:2]:
    cost('Planning',b,'.15',48,15,25,0)
prior={r['board']:r for r in rows('../batch.csv') if r['case']=='Two eligible separate promotions'}
for b in names[2:]:
    r=prior[b]
    cost('Planning',b,'.20' if b=='G' else '.10',48,r['inspection'],25,70 if b=='G' else 0)
    assert costs[-1]['total']==D(r['total'])
# Paired freight charged once to G for bookkeeping. Separate PCBWay promotion each time.
for case in ['Shared freight','Lean quote','Per-robot target']:
    for b in names[2:]:
        conservative=case=='Shared freight'
        cap=case=='Per-robot target'
        blank=(D('21.58') if b=='G' else D('21.57')) if cap else D(48)
        cost(case,b,'.20' if conservative and b=='G' else '.10',blank,
             prior[b]['inspection'],25 if b=='G' else 0,(70 if conservative else 24) if b=='G' else 0)
write('costs.csv',costs)
summary=[]
for i,case in enumerate(['Planning','Shared freight','Lean quote','Per-robot target']):
    subset=[r for r in costs if r['scenario']==case and r['board'] in names[2:]]
    assert len(subset)==2
    total=sum(r['total']for r in subset)
    summary.append(dict(case=case,**{k:sum(r[k]for r in subset) for k in fees},roller=total,per_robot=money(total/2)))
assert [r['roller']for r in summary]==[D('432.08'),D('407.08'),D('352.85'),D('300.00')]
assert all(r['assembly']==58 for r in summary)
write('roller.csv',summary)
print('parts',parts)
print('Planning totals',[(r['board'],str(r['total'])) for r in costs[:4]],sum(r['total']for r in costs[:4]))
print('Benchmark share per small-controller pair',[(b,sum(r['usd'] for r in basket if r['board']==b and r['basis']!='allowance')) for b in names[:2]])

