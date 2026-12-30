"""USD planning model for a fully soldered E04. No live quote or order.
Use public quantity breaks where available. Separate stock and procurement risk.
"""
from decimal import Decimal as D,ROUND_HALF_UP
def cash(v):
    return D(str(v)).quantize(D('.01'),rounding=ROUND_HALF_UP)
def lc(code):return 'https://www.lcsc.com/product-detail/'+code+'.html'
def dk(path):return 'https://www.digikey.com/en/products/detail/'+path
ti='texas-instruments/'
def coil(u):return 'https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7030/xal7030-'+u+'/'
rates={
# Maker, planning dollars per part, public pack minimum for pricing if known, basis, link.
'CL10B104KB8NNNC':('Samsung',.02,20,'allowance',''),
'CL10B105KO8NNNC':('Samsung',.035,10,'allowance',''),
'GRM32DR71E106KA12L':('Murata',.38,1,'allowance',lc('C77100')),
'GRM32ER71C226KE18L':('Murata',.1747,1,'LCSC 1+',lc('C711059')),
'GRM1885C1H680JA01D':('Murata',.04,10,'allowance',''),
'046701.5NRHF':('Littelfuse',.063,5,'LCSC 5+',lc('C187608')),
'046703.5NRHF':('Littelfuse',1.81,1,'same series allowance, confirm exact stock',dk('littelfuse-inc/046703-5NRHF/2023652')),
'0467003.NRHF':('Littelfuse',.05,10,'LCSC 10+',lc('C99558')),
'BM06B-GHS-TBT':('JST',.47,1,'DigiKey 1+',dk('jst-sales-america-inc/BM06B-GHS-TBT/807804')),
'XT30UPB-M':('AMASS',.2661,5,'LCSC 5+',lc('C428721')),
'USB1130-15-A':('GCT',1.0346,1,'LCSC 1+',lc('C5815149')),
'39-28-1023':('Molex',1.0,1,'allowance','https://www.molex.com/en-us/products/part-detail/39281023'),
'61300311121':('Wurth Elektronik',.13,1,'DigiKey 1+',dk('wurth-electronics-inc/61300311121/732-5316-ND/4846825')),
'XAL7030-472MEC':('Coilcraft',2.99,1,'manufacturer single, verify sourcing',coil('472')),
'XAL7030-332MEC':('Coilcraft',2.99,1,'manufacturer single, verify sourcing',coil('332')),
'AO4407A':('Alpha & Omega Semiconductor',1.24,1,'DigiKey 1+',dk('alpha-omega-semiconductor-inc/AO4407A/1855794')),
'INA250A1PWR':('Texas Instruments',3.64,1,'DigiKey 1+',dk(ti+'INA250A1PWR/5870026')),
'TMUX2821DSGR':('Texas Instruments',3.34,1,'low volume allowance','https://www.entegreci.com/en/urun/tmux2821dsgr/'),
'TPS54394PWPR':('Texas Instruments',2.2944,1,'LCSC 1+',lc('C477920')),
'TPS56628DDAR':('Texas Instruments',1.0737,1,'LCSC 1+',lc('C485522')),
}
for r in ('RC0603FR-075K1L','RC0603FR-072K2L','RT0603BRD0719K6L','RT0603BRD073K32L',
          'RT0603BRD0719K1L','RT0603BRD0720KL'):
    rates[r]=('Yageo',.01 if r.startswith('RC') else .07,20 if r.startswith('RC') else 5,'allowance','')

def calculate(group,parts,write,smd,tht):
    assert set(group)==set(rates),set(group)^set(rates)
    def buy(n):
        return sum(D(str(rates[m][1]))*max(n*len(refs),rates[m][2] if n>1 else 1) for m,refs in group.items())
    bom=[['Designators','Quantity','Manufacturer','MPN','Footprint','Unit USD','Fit USD','Minimum modeled buy','Price basis','Source']]
    for m,refs in group.items():
        make,rate,minimum,kind,src=rates[m]
        footprints={parts[r].findtext('footprint') for r in refs}
        assert len(footprints)==1
        bom.append([' '.join(refs),len(refs),make,m,footprints.pop(),rate,D(str(rate))*len(refs),minimum,kind,src])
    write('bom.csv',bom)
    assert sum(row[6] for row in bom[1:])==buy(1)
    cost=[['Assembled','Fabricated','Parts incl modeled minimums','Sourcing reserve','Bare boards','Setup and stencil',
           'Feeder reserve','Fixture reserve','SMT','THT incl labor','Hidden pad inspection','Packing and review',
           'Before freight','Freight','Total USD','Per PCBA USD','Favorable USD','Stress USD']]
    result={'fitted_parts':float(cash(buy(1)))}
    for n in (2,5):
        # Conservative standard assembly. Single side. Count each unique MPN once even for THT.
        raw=cash(buy(n))
        nre=cash(25.56+8.21)
        feeds=cash(len(group)*1.53)
        fixtures=cash(2*8.21)
        smt=cash(n*max(.48,.0016*smd))
        hand=cash(3.58+.0164*tht*n)
        xray=cash(n*3*(1.64 if n*3<=10 else .82))
        packing=cash(.45+.50+.00003*48.16*5)
        reserve=cash(raw*D('.20'))
        before=raw+reserve+20+nre+feeds+fixtures+smt+hand+xray+packing
        total=before+25
        # Favorable: no fixtures, lower fabrication/freight, 10% kitting reserve.
        low=cash(before-reserve-fixtures-20+12+18+raw*D('.10'))
        # Stress: alternate channel prices for all three coils and six 22 uF MLCCs.
        delta=n*(2*(3.8038-2.99)+(9.2286-2.99)+6*(1.49-.1747))
        high=cash(before-raw-reserve-20+35+40+(raw+D(str(delta)))*D('1.25'))
        cost.append([n,5,raw,reserve,20,nre,feeds,fixtures,smt,hand,xray,packing,before,25,total,cash(total/n),low,high])
        result[n]={'order':float(total),'each':float(cash(total/n)),'range':[float(low),float(high)]}
    write('cost.csv',cost)
    return result
