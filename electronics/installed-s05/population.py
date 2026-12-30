"""Generate R10 review-only part and position tables, retaining R09's separate J1 body centre."""
from carrier import *
def write(name,rows):
    with (R/name).open('w',newline='',encoding='utf8')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def run():
    assert __debug__
    meta=json.loads((R/'comparison.json').read_bytes())
    for name,h in meta['inputs'].items():assert sha(D.parent/name)==h
    old={r['Designator']:r for r in csvin(H/'factory-cpl.csv')}
    top={r['Ref']:r for r in csvin(R/'top-review.csv')}
    bom=csvin(H/'factory-bom.csv')
    assert set(top)-set(old)==ADD and len(top)==56
    for n in set(old)-{'J1'}:
        for col,name in [('PosX','Mid X'),('PosY','Mid Y'),('Rot','Rotation')]:
            assert float(top[n][col])==float(old[n][name].removesuffix('mm')),(n,col)
    assert old['J1']['Mid X']=='132.5mm' and old['J1']['Mid Y']=='-73.5mm'
    for n in sorted(ADD):
        row=top[n]
        old[n]={'Designator':n,'Mid X':row['PosX']+'mm','Mid Y':row['PosY']+'mm','Layer':'Top','Rotation':row['Rot']}
    for v in bom:
        if v['Comment']=='RC0603FR-071KL':v['Designator']+=',R18,R19'
    bom.append({'Comment':'BM03B-SRSS-TB','Designator':'J5,J6','Footprint':top['J5']['Package']})
    byref={n:b for b in bom for n in b['Designator'].split(',')}
    assert set(byref)==set(old)==set(top)
    assert all(r['Footprint']==top[n]['Package'] for n,r in byref.items())
    write('review-bom.csv',sorted(bom,key=lambda v:v['Comment']))
    write('review-cpl.csv',[old[n] for n in sorted(old)])
    pins=csvin(H/'pins.csv')
    for row in pins:
        if row['reference']=='J1' and row['pin'] in ('16','18'):
            row['net']='RPM_L' if row['pin']=='18' else 'RPM_R'
    write('pins.csv',pins)
    print(len(bom),'lines',len(byref),'fitted incl J1')
if __name__=='__main__':run()
