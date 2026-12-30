"""Offline price screen for two of each board. Requires only Python's standard library."""
import csv, hashlib, json
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP

here = Path(__file__).resolve().parent
hub = here.parent/'hub-r09'
power = here.parent/'power'
audit = power/'review-f'
assert __debug__
def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp))
def save(file, table):
    with (here/file).open("w", encoding="utf8", newline="") as fp:
        writer=csv.DictWriter(fp, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
def money(n):
    return D(n).quantize(D('.01'), rounding=ROUND_HALF_UP)
def option(part,qty):
    choices=[]
    for q in quotes:
        if q["match"]!=part:continue
        lot=int(q["multiple"])
        n=((max(qty,int(q["minimum"]))+lot-1)//lot)*lot
        if q["stock_snapshot"]!='unconfirmed' and int(q["stock_snapshot"])<n:continue
        choices.append((money(n*D(q['usd_first_tier'])),n,q))
    return min(choices,default=None,key=lambda r:r[0])

native=json.loads((here/'native.json').read_bytes())
quotes=rows(here/'prices.csv')
oldg={r['part']:r for r in rows(audit/'parts.csv') if r['revision']=='G' and r['boards']=='2'}
oldh={r['Part']:r for r in rows(hub/'pricing.csv')}
lines=[]
counts=[]
materials={}
old={}
for name,meta in native.items():
    folder=here.parent/meta['directory']
    assert not meta['release']
    for src,digest in meta["sha256"].items():
        assert hashlib.sha256((folder/src).read_bytes()).hexdigest()==digest,"stale inputs, rerun native.py"
    bom=rows(folder/'bom.csv')
    assert len(bom)==meta["types"]
    joints=sum(meta['through_joints'].values())
    count=meta["top_fitted"]
    assert count==sum(int(r['Qty']) for r in bom)
    for n in [1,2,3,5]:
        ok=n<=20 and count<=200 and count*n<600 and len(bom)<=100 and joints*n<=100
        counts.append(dict(board=name,assembled=n,placements_each=count,types=len(bom),
          placements_batch=count*n,pth_batch=joints*n,passes_numeric_screen=ok))
        if n==2:assert ok
    seen=set()
    for item in bom:
        part=item.get('MPN') or item['Manufacturer part number']
        refs=item.get('Designators') or item['Designator']
        assert not seen.intersection(refs.split())
        seen.update(refs.split())
        qty=int(item['Qty'])*2
        assert qty==2*len(refs.split())
        if name=='G':
            prior=oldg[part]
            before=D(prior['usd'])
            assert int(prior['fitted'])==qty and set(prior['refs'].split())==set(refs.split())
            source=prior['source'] or prior['basis']
            buy=int(prior['buy'])
        else:
            prior=oldh[part]
            assert int(prior['Quantity'])*2==qty and set(prior['Refs'].split())==set(refs.split())
            before=2*D(prior['Subtotal USD'])
            source=prior['Basis']
            buy=qty
        alt=option(part,qty)
        flag="earlier basis"
        now=before
        if alt and alt[0]<before:
            now,buy,q=alt
            source=q['url']
            flag="small lot reference" if q["stock_snapshot"]!='unconfirmed' else "TI reference, confirm availability"
        elif any(x['match']==part and x['stock_snapshot']=='0' and x['code'] in source for x in quotes):
            flag="original source shows zero, keep allowance only"
        lines.append(dict(board=name,refs=refs,mpn=part,fitted_two=qty,priced_qty=buy,old=before,
                         target=now,saving=before-now,status=flag,basis=source))
    assert len(seen)==count
    old[name]=sum(x['old'] for x in lines if x['board']==name)
    materials[name]=sum(x['target'] for x in lines if x['board']==name)
assert old=={'G':D('93.51'),'R09':D('48.20')}
assert len(lines)==85 and sum(x['fitted_two'] for x in lines)==376
save('buy-list.csv',sorted(lines,key=lambda r:-r['saving']))
save('volume.csv',counts)
g=next(r for r in rows(audit/'totals.csv') if r['revision']=='G' and r['assembled']=='2')
h=next(r for r in rows(hub/'costs.csv') if r['mode']=='standard_current' and r['boards']=='2')
plans=[]
def batch(case,board,assembly,bare,ship,program,kit,buffer,inspect):
    parts=kit[board]
    data=dict(case=case,board=board,count=2,parts=parts,sourcing=money(parts*D(buffer)),
              bare=money(bare),assembly=money(assembly),inspection=money(inspect),freight=money(ship),
              programming_checkout=money(program))
    data['total']=sum(data[k] for k in ('parts','sourcing','bare','assembly','inspection','freight','programming_checkout'))
    plans.append(data)
def pair(case,method,kit,program=70):
    for b in ['G','R09']:
        p=b=='G'
        margin='.20' if p else '.10'
        insp=g['inspection'] if p else h['inspection']
        if method=='previous':
            fees=sum(D(g[k]) for k in ['setup','stencil','feeders','fixtures','smt','hand','review_pack']) if p else sum(D(h[k]) for k in ['setup','stencil','feeders','fixtures','SMT','secondary solder','review','packing'])
            bare=20
        elif method=='staggered':
            fees,bare=29,48
        elif method=='split':
            # Only power uses PCBasic first-prototype incentive. $48 is a bare-board proxy on both.
            fees,bare=(0 if p else 29),48
        elif method=='goal':
            # Procurement ceilings only. No indicated vendor terms.
            fees,bare=(0 if p else 29),(20 if p else 48)
            margin='.10'
        else:raise ValueError(method)
        batch(case,b,fees,bare,15 if method=='goal' else 25,program if p else 0,kit,margin,insp)
pair('Original','previous',old)
pair('Same process, new parts pricing','previous',materials)
pair('Two eligible separate promotions','staggered',materials)
pair('One first-order waiver and one promotion','split',materials)
pair('Lower checkout sensitivity only','split',materials,24)
pair('Negotiation targets only','goal',materials,24)
assert plans[0]['total']==D(g['configured']) and plans[1]['total']==D(h['batch'])
save('batch.csv',plans)
totals=[]
for a,b in zip(plans[::2],plans[1::2]):
    assert a['case']==b['case']
    t=a['total']+b['total']
    totals.append(dict(case=a['case'],power_pair=a['total'],carrier_pair=b['total'],
      delivered_before_program=t-a['programming_checkout'],program_checkout=a['programming_checkout'],
      pair_total=t,per_robot=money(t/2),saved=D('587.09')-t))
assert totals[0]['pair_total']==D('587.09')
save('totals.csv',totals)
print('Parts for two units each',materials, 'exact MPN repricing',sum(x['saving']>0 for x in lines))
print('Possible wheel sockets and series resistors, parts only',option('BM03B-SRSS-TB',4)[0]+4*D('.02'))
for r in totals:print(r['case'],r['pair_total'],r['saved'])

# Price checks for changes remain isolated from the original production lists.
def change(board,refs,part,qty,old_cost,gate):
    new,buy,q=option(part,qty)
    return dict(board=board,refs=refs,candidate=part,quantity_for_pair=qty,
        buy=buy,usd=new,parts_delta=new-money(old_cost),decision=gate,source=q['url'])
def prior(mpn):
    row,=[item for item in lines if item['mpn']==mpn]
    return row['target']
extras=[
    change('G','C11 C12 C13 C14 C20 C21','CL32B226KOJNNNE',12,prior('GRM32ER71C226KE18L'),'Qualify before ordering. Original part availability alert.'),
    change('G','L1 L2','CSAB0730-4R7M',4,prior('XAL7030-472MEC'),'Hold. Different lands and 40 mOhm max.'),
    change('G','L3','CSAB0730-3R3M',2,prior('XAL7030-332MEC'),'Reject for this cost pass. Less saturation margin.'),
    change('R09','J1','2.54-2*20P',2,prior('M20-7832046'),'Hold pending mechanical and electrical qualification.'),
    change('R09','J5 J6','BM03B-SRSS-TB',4,0,'Quote before build. Currently unpopulated.')]
extras.append(dict(board='R09',refs='R18 R19',candidate='RC0603FR-071KL',quantity_for_pair=4,buy=4,usd=money('.08'),
                  parts_delta=money('.08'),decision='Quote with J5 J6 using existing R09 1k feed.',source='../hub-r09/pricing.csv'))
assert len(set(record['mpn'] for record in lines))==80
assert sum(x['parts_delta'] for x in extras[1:4])==D('-17.52')
assert sum(x['parts_delta'] for x in extras[4:])==D('1.92')
assert extras[0]['parts_delta']==D('-0.31')
save('options.csv',extras)

