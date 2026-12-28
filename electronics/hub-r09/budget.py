"""All fitted components and soldering included. Budget cases share one R09 board."""
from design import *
from decimal import Decimal as D, ROUND_HALF_UP
def cents(x):return D(str(x)).quantize(D('.01'),rounding=ROUND_HALF_UP)
def rows(file):
    with open(file,encoding="utf-8-sig") as f:return list(csv.DictReader(f))
data=json.loads((here/'checks.json').read_bytes())
assert data['front']==data['populated']==52 and data['through']==47 and data['smt']==180
r08=here.parent/'hub-r08'
bom=rows(here/'bom.csv')
prior=rows(r08/'pricing.csv')
assert {r['Part']:int(r['Quantity']) for r in prior}=={r['Manufacturer part number']:int(r['Qty'])for r in bom}
total=sum(D(row['Subtotal USD']) for row in prior)
assert total==D('24.10')
shutil.copyfile(r08/'pricing.csv',here/'pricing.csv')
direct={
    "USB4145-03-0170-C": "https://jlcpcb.com/partdetail/5839804-USB4145_03_0170C/C5181332",
    "TPS2553DBVR-1": "https://jlcpcb.com/partdetail/TexasInstruments-TPS2553DBVR1/C111738",
    "HDC2080DMBR": "https://jlcpcb.com/partdetail/TexasInstruments-HDC2080DMBR/C918141",
    "BM06B-GHS-TBT": "https://jlcpcb.com/partdetail/JST-BM06B_GHSTBT/C20089153",
    "BM04B-SRSS-TB": "https://jlcpcb.com/partdetail/C160390",
    "INA219AIDCNR": "https://jlcpcb.com/partdetail/TexasInstruments-INA219AIDCNR/C87469",
    "PESD5V0F1BL,315": "https://jlcpcb.com/partdetail/Nexperia-PESD5V0F1BL315/C45961",
    "AP2112K-3.3TRG1": "https://jlcpcb.com/partdetail/C51118"
}
distribution={'105133-0001':'C782257','TPS25810RVCR':'C473913','TCA9543APWR':'C2653307','RC0603FR-0743K2L':'C137720','CL21B225KOFNFNE':'C346222'}
basic={r['Design MPN']:r for r in rows(r08/'feeders.csv')}
plan=[['Refs','Required MPN','Qty','Evidence','Catalog ID','Catalog option','Factory review','Source']]
for entry in bom:
    refs,mpn,qty=[entry[k] for k in ('Designator','Manufacturer part number','Qty')]
    if mpn in direct:
        src=direct[mpn]
        info=['Assembly catalog',src.split('/')[-1],mpn,'Confirm exact suffix, stock and rotation',src]
    elif mpn in basic:
        r=basic[mpn]
        info=['Basic exact' if r['Action']=='Exact' else 'Basic alternate on hold',r['JLC code'],r['Catalog MPN'],r['Review before order'],r['Catalog']]
    elif mpn in distribution:
        code=distribution[mpn]
        info=['Distribution only',code,mpn,'Check assembly availability and exact MPN','https://www.lcsc.com/product-detail/'+code+'.html']
    elif refs=='J1':
        info=['Assembly alternate on hold','C5124634','BOOMELE 2.54-2*20P','Confirm square pin fit, 8.5 mm body, tail size, 1 mm drill, retention and contact finish. Keep Harwin pending approval.','https://jlcpcb.com/partdetail/5720686-2_54_220P/C5124634']
    else:
        urls={'D1 D2':'https://www.kingbrightusa.com/images/catalog/SPEC/APA3010VWF-A.pdf',
              'C13':'https://www.digikey.com/en/products/detail/kemet/T520V227M010ATE045/5452655'}
        info=['Factory sourcing required','','','Exact part. Do not omit, substitute or ship separately.',urls.get(refs,next(t['Basis'] for t in prior if t['Part']==mpn))]
    plan.append([refs,mpn,qty,*info])
assert len(plan)==26 and sum(int(r[2])for r in plan[1:])==52
writecsv('sourcing.csv',plan)
def est(n,mode):
    # Charge J1 as one extra load even for insertion. Carry the full
    # secondary solder labor allowance on all 47 pins in every case.
    econ=mode.startswith('economic')
    alt=mode=='economic_alt'
    count=data['types']-(len(basic) if alt else 2) if econ else data['types']
    a={'blank PCBs':20 if n<=5 else 32,'setup':8.18 if econ else 25.56,'stencil':1.53 if econ else 8.21,
       'fixtures':0 if econ else 16.42,'feeders':cents(count*(3.07 if econ else 1.53)),
       'SMT':cents(n*data['smt']*.0016),'secondary solder':cents(3.58+data['through']*n*.0164),
       'inspection':cents(2*n*(1.64 if n<=5 else .82)),'review':.45,'packing':0 if econ else cents(.50+.00003*81.7*n),
       'parts':cents(total*n*D('1.10')),'shipping':25}
    t=sum(cents(v) for v in a.values())
    return dict(mode=mode,boards=n,charged_types=count,**a,batch=t,unit=cents(t/n))
cases=[est(n,m) for n in (2,5,10) for m in ('economic_alt','economic_current','standard_current')]
writecsv('costs.csv',[list(cases[0])]+[list(r.values()) for r in cases])
for r in cases:print(r['mode'],r['boards'],r['batch'],r['unit'])
# Reuse recorded hardware. Home printing consumes filament and final assembly is owner work.
allowances=table('dock/estimate/module.csv')
extras={x['item']:cents((2*int(x['qty_per_hub'])-int(x['confirmed_for_pair']))*D(x['usd'])) for x in allowances}
assert len(extras)==len(allowances) and sum(extras.values())==D('448.38')
filament=extras.pop('PETG housing and printed rails')
second_camera=extras.pop('TOPDON TC002C Duo')
# Price the fitted routes in cables.md. Assume no confirmed spare leads.
# Use the top of the MRC0206 length range as a ceiling, not a 150 mm quote.
extras['GH6 lead']=2*D('6.50')
extras['STEMMA QT lead']=2*D('2.51')
parts=sum(extras.values())
assert (parts,filament,second_camera)==(D('223.60'),D('10.00'),D('229.00'))
pair=[['Case','Two fully soldered PCBAs USD','Other parts for two hubs USD','Home filament USD',
       'Pair with one owned TOPDON USD','Optional second TOPDON USD','Pair with two TOPDONs USD','Excluded']]
for r in cases:
    if r['boards']!=2:continue
    subtotal=r['batch']+parts+filament
    pair.append([r['mode'],r['batch'],parts,filament,subtotal,second_camera,subtotal+second_camera,
                 'Extra bridge hardware, testing, tax, further freight, vehicle power, drive and cutoff'])
writecsv('pair.csv',pair)
for n in (2,5,10):
    assert est(n,'economic_current')['batch']-est(n,'economic_alt')['batch']==D('15.35')
