"""Coupon pack is the first print. Component archive is for individual replacement or later work."""
from plates10 import *
from decimal import Decimal
from package_kit import validate_filament
import io
PREV=K7/'Roller-K7-projects.zip'
SET=D/'Roller-K10-coupons.zip'
LIB=D/'Roller-K10-individual.zip'
CHOICE={'01-release':'01-PETG-release.3mf','02-stack':'02-PETG-stack.3mf','liner':'03-TPU-for-AMS-liner.3mf'}
def issue():
    r=load(K7/'register.json')
    del r['printed']['short-outer']
    del r['lock_trial_seconds']
    r.update(model=ref(D/'review/Roller-300-K10.limo'),prior=ref(K7/'register.json'),prior_archive=ref(PREV),
             archive=LIB.name,trial_key='Install a fresh K10 key. The press fork is a reusable tool.',
             coupon_pack=SET.name,fit=params(),coupon_model=ref(D/'bench/K10-coupons.limo'))
    src=source()
    report=PR/'plates.json'
    p=load(report)['plates']
    for k in ('coupon','tool'):
        r['gauges'][k]=dict(material='PETG',filament='Bambu PETG HF',filament_id='GFG02')
    rows=r['printed']|r['gauges']
    for k,v in src.items():
        row=rows[k]
        if 'installed'in row:row['installed']=selected10()[row['role']]
        row.update(step=v['step'],stl=v['stl'],project=p[k]['project'],slice=ref(report),pose=v['pose'],
                   grams=str(Decimal(str(p[k]['estimate_g']))),seconds=p[k]['estimate_s'],revision='K10')
        row['archive_member']=('02-alternatives' if k=='stub'else '04-drive' if k=='receiver'else '01-coupon-parts')+'/'+k+'.3mf'
        row.pop('source_member',None)
    r['totals']={}
    for mode in ('trial','vehicle'):
        installed=r['printed'].values()
        totals={m:sum(Decimal(v['grams'])*v[mode]for v in installed if v['material']==m)for m in ('PETG','TPU')}
        r['totals'][mode]=dict(grams=str(sum(totals.values())),**{k:str(v)for k,v in totals.items()},
            seconds=sum(v['seconds']*v[mode]for v in installed),pieces=sum(v[mode]for v in installed))
    r['coupons']={k:dict(member=member,project=p[k]['project'],grams=str(p[k]['estimate_g']),
                      seconds=p[k]['estimate_s'],pieces=[j[0]for j in LAYOUTS[k]] if k in LAYOUTS else [k])
                  for k,member in CHOICE.items()}
    r['totals']['coupons']=dict(grams=str(sum(Decimal(v['grams'])for v in r['coupons'].values())),
                        seconds=sum(v['seconds']for v in r['coupons'].values()),pieces=7)
    for v in rows.values():
        for k in ('step','stl','project','installed','slice'):
            if k in v:read(v[k])
        if 'installed'in v:assert v['installed']==selected10()[v['role']]
    return r

def pack(r,write=False):
    rows=r['printed']|r['gauges']
    def files(path,values):
        with ZipFile(path,'x'if write else 'r',ZIP_DEFLATED)as z:
            for member,(raw,v) in values.items():
                if write:z.writestr(member,raw)
                else:assert z.read(member)==raw
                with ZipFile(io.BytesIO(raw))as p:
                    assert not any(i.endswith('.gcode')for i in p.namelist())
                    cfg=json.loads(p.read(CONF))
                    validate_filament(cfg,v)
                    assert cfg['enable_support']=='0' and cfg['wall_loops']=='4' and cfg['layer_height']=='0.2'
                    assert cfg['sparse_infill_density']=='15%' and cfg['sparse_infill_pattern']=='gyroid'
            assert sorted(z.namelist())==sorted(values)
    with ZipFile(PREV)as old:
        files(LIB,{v['archive_member']:(read(v['project'])if k in source() else old.read(v['archive_member']),v)
                   for k,v in rows.items()})
    files(SET,{v['member']:(read(v['project']),rows[v['pieces'][0]]) for v in r['coupons'].values()})

if __name__=='__main__':
    assert __debug__
    r=issue()
    if sys.argv[1:]==['--write']:
        assert not (D/'register.json').exists()
        pack(r,True)
        save(D/'register.json',r)
    assert r==load(D/'register.json')
    pack(r)
    print(r['totals'])
