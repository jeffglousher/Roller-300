"""Reprice the same R08 artwork with different assembly services. USD allowances, no order."""
from design import *
from decimal import Decimal as D,ROUND_HALF_UP
def cents(d):return D(str(d)).quantize(D('.01'),rounding=ROUND_HALF_UP)
data=json.loads((here/'checks.json').read_text())
old={k:(D(row['usd']),row['source']) for row in table('dock/estimate/parts.csv') for k in row['reference'].split()}
prices={'C10':('.05','C5'),'C11':('.16','allowance'),'C13':('3.20','allowance'),
        'D1':('.50','allowance'),'D3':('.14','https://www.digikey.com/en/products/detail/kingbright/APTR3216QWF-D/27569176'),
        'D10':('.28','allowance'),'J8':('1.50','allowance'),'Q1':('.18','allowance'),
        'R20':('.03','allowance'),'R21':('.02','allowance'),'R10':('.02','R5'),'R12':('.02','allowance'),'U8':('1.35','allowance')}
with open(here/'bom.csv') as f:bom=list(csv.DictReader(f))
total=D('0')
cost=[['Refs','Part','Quantity','Each USD','Subtotal USD','Basis']]
for r in bom:
    ref=r['Designator'].split()[0]
    rate,source=prices[ref] if ref in prices else old[ref]
    if not source.startswith('http'):source='estimate'
    amt=D(rate)*int(r['Qty'])
    total+=amt
    cost.append([r['Designator'],r['Manufacturer part number'],r['Qty'],rate,amt,source])
writecsv('pricing.csv',cost)
print('Per board',total)
# Feeder planning only. Never change the engineering BOM from a catalog match.
basic={
    'AO3400A':('AO3400A','Alpha_OmegaSemicon-AO3400A/C20917','Check pin 1 and reel orientation'),
    'CL21A106KAYNNNE':('CL21A106KAYNNNE','C15850','Check effective capacitance under 5 V bias'),
    'RC0603FR-07220RL':('0603WAF2200T5E','0603WAF2200T5E/C22962','220 ohm'),
    'RC0603FR-071KL':('0603WAF1001T5E','C21190','1k'),
    'RC0603FR-0710KL':('0603WAF1002T5E','0603WAF1002T5E/C25804','10k'),
    'RC0603FR-07100KL':('0603WAF1003T5E','C25803','100k. Preserve USB REF tolerance through temperature'),
    'CL10B104KO8NNNC':('CC0603KRX7R9BB104','C14663','100 nF 0603 X7R 50 V 10%. Check thickness and capacitance under bias'),
}
options=[['Refs','Qty','Design MPN','Catalog MPN','JLC code','Tier','Action','Review before order','Catalog']]
for row in bom:
    if row['Position']!='top':continue
    mpn=row['Manufacturer part number']
    if mpn not in basic:continue
    alt,slug,note=basic[mpn]
    if mpn.startswith('RC0603'):
        note+=' / 0603 1% 100 mW 100 ppm/K. Confirm derating and qualification'
    options.append([row['Designator'],row['Qty'],mpn,alt,slug.split('/')[-1],'Basic',
                    'Exact' if mpn==alt else 'Alternate on hold',note,'https://jlcpcb.com/partdetail/'+slug])
assert len(options)==8 and sum(int(r[1]) for r in options[1:])==26
writecsv('feeders.csv',options)
charged=data['feeders']-len(basic)
exact_only=data['feeders']-sum(r[6]=='Exact' for r in options[1:])
assert (charged,exact_only)==(17,22)
def estimate(n,process,extended=charged):
    economy=process=='top_only'
    full=process=='both_faces'
    parts=cents((total-(D('4.34') if economy else 0))*n*D('1.10'))
    hand=7 if economy else 47
    a={'bare boards':20 if n<=5 else 32,'setup':8.18 if economy else (51.12 if full else 25.56),
       'stencil':1.53 if economy else (16.42 if full else 8.21),'fixtures':0 if economy else 16.42,
       'feeds':cents(extended*3.07 if economy else data['feeders']*1.53),
       'SMT':cents(n*data['smt']*.0016),'hand':cents(3.58+hand*n*.0164),'inspection':cents(2*n*(1.64 if n<=5 else .82)),
       'packing':0 if economy else .50,'parts':parts,'loose sockets':cents(n*4.34 if economy else 0),'shipping':25}
    t=sum(cents(v) for v in a.values())
    return {'process':process,'boards':n,**a,'batch':t,'unit':cents(t/n)}
cases=[estimate(q,mode) for mode in ['top_only','one_reflow_plus_insert','both_faces'] for q in (2,5,10)]
writecsv('costs.csv',[list(cases[0])]+[list(r.values()) for r in cases])
for r in cases:print(r['process'],r['boards'],r['batch'],r['unit'])
writecsv('sensitivity.csv',[list(cases[0])+['charged types']]+[list(estimate(n,'top_only',k).values())+[k] for n in (2,5,10) for k in (16,charged,exact_only,24)])
for k in (16,charged,exact_only,24):print('extended',k,estimate(2,'top_only',k)['batch'])
