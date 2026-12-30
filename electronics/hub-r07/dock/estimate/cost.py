"""Cross-check the KiCad readback, estimate outstanding purchases and price one double-sided assembly."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
import csv, hashlib, json

root = Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text(encoding='utf-8-sig')
def money(x):
    return D(x).quantize(D('0.01'), rounding=ROUND_HALF_UP)
def records(name, nums):
    with (root/name).open(encoding='utf-8-sig', newline='') as f:
        return [{k: (D(v) if k in nums else v) for k,v in row.items()} for row in csv.DictReader(f)]

geo = json.loads(read('geometry.json'))
for key,fn in [('board','../Dock.kicad_pcb'),('bom','../../core-base-bom.csv'),('top','top.png'),('bottom','bottom.png')]:
    assert hashlib.sha256((root/fn).read_bytes()).hexdigest()==geo[key],fn
parts = records('parts.csv',['qty','usd','usd_at_10','smt_joints_per_part','manual_joints_per_part','new_smt_feeds'])
modules = records('module.csv',['qty_per_hub','confirmed_for_pair','usd'])
fees = json.loads(read('fees.json'),parse_float=D)
r = fees['rates']
fitted = {k:v for k,v in geo['footprints'].items() if not v['dnp'] and not k.startswith('H')}
seen = set()
for p in parts:
    if p['group']!='Core': continue
    refs=p['reference'].split()
    assert len(refs)==p['qty']
    for k in refs:
        assert k not in seen and fitted[k]['joints']==p['smt_joints_per_part']+p['manual_joints_per_part'],k
        seen.add(k)
assert seen==set(fitted)
groups={}
for group in ['Core','USB','Lighting','All']:
    ps=[p for p in parts if p['group']==group or group=='All']
    groups[group] = {k:sum(p['qty']*p[k] for p in ps) for k in ['usd','usd_at_10','smt_joints_per_part','manual_joints_per_part']}
    groups[group].update(qty=sum(p['qty'] for p in ps),feeds=sum(p['new_smt_feeds'] for p in ps))
b=groups['All']
assert b['feeds']==fees['assumptions']['base']['feeds']
def buy(twocams):
    return sum(v['usd'] * max(0, (1 if 'TOPDON' in v['item'] and not twocams else 2)*v['qty_per_hub']-v['confirmed_for_pair']) for v in modules)
def price(n,scenario):
    a=fees['assumptions'][scenario]
    row={'boards':a['boards5' if n<=5 else 'boards10'],'setup':r['setup'],'stencil':r['stencil'],'fixtures':r['fixture_pair'],
         'feeders':money(a['feeds']*r['feed']), 'hand_order':r['hand_order'],'packing':money(r['pack']+r['pack_cm2']*D('81.7')),
         'smt':money(b['smt_joints_per_part']*r['smt']*n),'manual':money(b['manual_joints_per_part']*r['manual']*n),
         'inspection':money(2*n*r['xray_first10' if 2*n<=10 else 'xray_11_to_50']),
         'parts':money(b['usd_at_10' if n>=10 else 'usd']*n*a['parts_factor']), 'other':a['other'],'shipping':a['freight']}
    total=sum(row.values())
    return dict(lines=row,total=total,unit=money(total/n),before_shipping=total-row['shipping'])
lots={n:{k:price(n,k) for k in fees['assumptions']} for n in [2,5,10]}
result=dict(groups=groups,lots=lots,extra_shared=buy(False),extra_both=buy(True),shared=buy(False)+lots[2]['base']['total'],both=buy(True)+lots[2]['base']['total'])
assert buy(True)-buy(False)==modules[2]['usd']
(root/'totals.json').write_text(json.dumps(result,default=float,indent=2)+'\n',encoding='utf8')
print(groups)
for n,l in lots.items():print(n,[(k,v['total'],v['unit']) for k,v in l.items()])
print(lots[2]['base'],buy(False),buy(True),result['shared'],result['both'])
