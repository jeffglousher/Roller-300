"""Offline USD planning costs. All inputs auditable, no supplier upload or order."""
import csv, json, re, sys, hashlib
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(here.parent/'board'))
from price import rates as baseline
def cash(x):return float(D(str(x)).quantize(D('.01'),rounding=ROUND_HALF_UP))
def read(f):
    with f.open(encoding='utf8') as file:return list(csv.DictReader(file))
def save(f,rows):
    with (here/f).open('w',encoding='utf8',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
# Oct/Dec project references are estimates, US retail rows are low-volume observations.
rates={m:(p,None,moq,'earlier E04 '+note,url) for m,(_,p,moq,note,url) in baseline.items()}
dk='https://www.digikey.com/en/products/detail/'
ti='texas-instruments/'
def quote(m,p,t,slug):rates[m]=(p,t,1,'US retail reference',dk+slug)
def est(m,p,minimum=1,link=''):rates[m]=(p,None,minimum,'allowance',link)
quote('INA250A1PWR',3.64,2.742,ti+'INA250A1PWR/5870026')
quote('INA250A2PWR',3.64,2.742,ti+'INA250A2PWR/6571972')
quote('TPS54394PWPR',3.54,2.662,ti+'TPS54394PWPR/3478076')
quote('TPS56628DDAR',2.45,1.812,ti+'TPS56628DDAR/4505997')
quote('STUSB4531QTR',2.74,2.043,'stmicroelectronics/STUSB4531QTR/28009818')
quote('TPS2549RTER',1.82,1.334,ti+'TPS2549RTER/6244880')
quote('TPS259474LRPWR',1.95,1.434,ti+'TPS259474LRPWR/14124057')
quote('MAX803LEXR+T',5.54,4.231,'analog-devices-inc-maxim-integrated/MAX803LEXR-T/1520151')
quote('ADM803LAKSZ-REEL7',1.20,.869,'analog-devices-inc/ADM803LAKSZ-REEL7/995123')
quote('PMEG3030CERX',.46,.284,'nexperia-usa-inc/PMEG3030CERX/21528613')
quote('74HCT74PW,118',.28,.193,'nexperia-usa-inc/74HCT74PW-118/1231023')
quote('LM339BIPWR',.27,.184,ti+'LM339BIPWR/21298817')
quote('USB4105-GF-A',.8,.676,'gct/USB4105-GF-A/11198441')
quote('BM04B-SRSS-TB',.53,.449,'jst-sales-america-inc/BM04B-SRSS-TB/926696')
rates['TMUX2821DSGR']=(1.087,None,1,'TI 1-99','https://www.ti.com/product/TMUX2821/part-details/TMUX2821DSGR')
est('74AHCT1G17GVH',.15,1,dk+'nexperia-usa-inc/74AHCT1G17GVH/5035649')
est('SN74AHCT1G08DBVR',.18,1,dk+ti+'SN74AHCT1G08DBVR/276757')
for m in ('PESD24VL1BA','PESD24VL1BA,115'):est(m,.16,1,dk+'nexperia-usa-inc/PESD24VL1BA-115/1157430')
est('SF-1206F700-2',.42)
est('MMBT3904-7-F',.09)
for m in ('CL10B103KB8NNNC','CL10B333KB8NNNC','GRM1885C1H121JA01D','GRM1555C1H331JA01D'):est(m,.04,10)
est('GRM21BR71E475KA73L',.18)
est('GRM21BR71H105KA12L',.22)
est('GRM32ER71A476KE15L',.60)
def estimate(rev,n):
    root=here.parent/('rev-'+rev.lower())
    bom=read(root/'bom.csv')
    meta=json.loads((root/'audit.json').read_bytes())
    for name in ['bom.csv','Power.kicad_pcb','pins.csv']:
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==meta['source'][name]
    board=(root/'Power.kicad_pcb').read_text(encoding='utf8')
    # Plated shields count separately. Split L lands and EP segments count as one joint per physical pin.
    holes=len(re.findall(r'\(pad "[^"]+" thru_hole ',board))
    assert holes==27
    # Pin pairs with a common shield number are one logical J2.SH and J3.5.
    # Exclude two test lands. Count two extra mounting pads on each of J1/J9.
    smt=meta['pins']-2-(holes-4)+4
    items=[]
    for x in bom:
        m=x['MPN']
        if m not in rates:
            if m.startswith('RC0'):est(m,.01,20)
            elif m.startswith('RT0603'):est(m,.07,5)
            else:raise ValueError(m)
        price,ten,moq,why,url=rates[m]
        count=int(x['Qty'])*n
        buy=max(moq,count)
        rate=ten if buy>=10 and ten else price
        items.append(dict(revision=rev,boards=n,part=m,refs=x['Designators'],fitted=count,buy=buy,
                          assumed_minimum=moq,each=rate,usd=cash(rate*buy),basis=why,source=url))
    assert sum(row['fitted'] for row in items)==n*meta['population']
    kit=cash(sum(i['usd'] for i in items))
    # JLC Standard one-sided. Budget feeders for every MPN. Both control IC EP parts
    # plus U2, U5, U6, U11, U12 as hidden-joint inspections. Five bare PCBs minimum.
    q=7*n
    costs=dict(parts=kit,procurement=cash(.2*kit),four_layer=20,setup=25.56,stencil=8.21,
               feeders=cash(1.53*len(bom)),fixtures=16.42,smt=cash(n*max(.48,smt*.0016)),
               hand=cash(3.58+.0164*holes*n),inspection=cash(q*(1.64 if q<=10 else .82)),
               review_pack=cash(.45+.50+.00003*48.16*5),shipping=25)
    total=cash(sum(costs.values()))
    # Contract programming and bench checkout allowance, independent from SMT price.
    program=50+n*10
    # Favourable and adverse sourcing / bare board / freight / fixture cases.
    low=cash(total-costs['fixtures']-costs['procurement']+.10*kit-8-7)
    high=cash(total-costs['procurement']+.50*kit+15+15+20)
    standard=dict(revision=rev,assembled=n,bare_qty=5,SKUs=len(bom),fitted=meta['population'],
                  smt_joints=smt,secondary_joints=holes,**costs,assembled_shipped=total,
                  per_board=cash(total/n),assembly_low=low,assembly_high=high,
                  programming_and_test=program,configured=cash(total+program),
                  configured_each=cash((total+program)/n),configured_low=cash(low+25+5*n),
                  configured_high=cash(high+100+20*n))
    return items,standard
lines=[];totals=[]
for rev in ('F','G'):
    for n in [2,5]:
        line,total=estimate(rev,n)
        lines+=line;totals.append(total)
save('parts.csv',lines)
save('totals.csv',totals)
# Combine like quantities and keep the hub's historical prices separate.
hub=here.parent.parent/'hub-r09'
carriers={int(row['boards']):D(row['batch']) for row in read(hub/'costs.csv')
          if row['mode']=='standard_current'}
pair=next(row for row in read(hub/'pair.csv') if row['Case']=='standard_current')
assert carriers[2]==D(pair['Two fully soldered PCBAs USD'])
combined=[]
for x in totals:
    if x['revision']!='G':continue
    n=x['assembled']
    pcba=carriers[n]+D(str(x['assembled_shipped']))
    tested=pcba+D(str(x['programming_and_test']))
    row=dict(sets=n,power_shipped=x['assembled_shipped'],hub_R09_standard=carriers[n],
             both_assembled=pcba,power_program_and_test=x['programming_and_test'],
             both_with_allowance=tested,other_hub_parts='',prints='',one_owned_camera='',second_camera='',two_cameras='')
    if n==2:
        parts=D(pair['Other parts for two hubs USD'])
        printed=D(pair['Home filament USD'])
        camera=D(pair['Optional second TOPDON USD'])
        base=tested+parts+printed
        assert base==D(pair['Pair with one owned TOPDON USD'])+D(str(x['configured']))
        row.update(other_hub_parts=parts,prints=printed,one_owned_camera=base,
                   second_camera=camera,two_cameras=base+camera)
    combined.append(row)
save('sets.csv',combined)
print([(x['revision'],x['assembled'],x['assembled_shipped'],x['configured']) for x in totals])
