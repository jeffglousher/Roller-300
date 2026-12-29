"""K9 replaces the K7 receiver and adds a setup-only journal gauge."""
from base9 import *
from zipfile import ZipFile,ZIP_DEFLATED
from decimal import Decimal
from package_kit import validate_filament,CONFIG
import io

PACK=D/'Roller-K9-projects.zip'
PREV=K7/'Roller-K7-projects.zip'
REVISED=('receiver','gauge')
def issue():
    r=load(K7/'register.json')
    r['gauges']['gauge']=dict(archive_member='02-bearing-fit/gauge.3mf',material='PETG',
                             filament='Bambu PETG HF',filament_id='GFG02')
    r.update(model=ref(D/'review/Roller-300-K9.limo'),prior=ref(K7/'register.json'),
             archive=PACK.name,prior_archive=ref(PREV),fit=design(),
             bearing_check='Gauge only or reuse the inner and outer spacers for the stack trial.')
    installed=selected9()
    all_rows=r['printed']|r['gauges']
    parts=load(D/'shaft/build.json')['parts']
    report=D/'print/plates.json'
    for k in REVISED:
        v=parts[k]
        row=all_rows[k]
        p=load(report)['plates'][k]
        validate_profile(p,v)
        if 'installed'in row:row['installed']=installed[row['role']]
        row.update(step=v['step'],stl=v['stl'],project=p['project'],slice=ref(report),pose=v['pose'],
                   grams=str(Decimal(str(p['estimate_g']))),seconds=p['estimate_s'],revision='K9')
    for mode in ('trial','vehicle'):
        rows=r['printed'].values()
        totals={m:sum(Decimal(v['grams'])*v[mode]for v in rows if v['material']==m)for m in ('PETG','TPU')}
        r['totals'][mode]=dict(grams=str(sum(totals.values())),**{k:str(v)for k,v in totals.items()},
            seconds=sum(v['seconds']*v[mode]for v in rows),pieces=sum(v[mode]for v in rows))
    rows=r['printed']|r['gauges']
    for role,v in rows.items():
        for k in ('step','stl','project','installed','slice'):
            if k in v:read(v[k])
        if 'installed'in v:assert v['installed']==installed[v['role']]
    r['totals']['02-bearing-fit']=rows['gauge']['grams']
    r['totals']['gauge_and_spacers']=str(sum(Decimal(rows[k]['grams'])for k in ('gauge','short-inner','short-outer')))
    return r

def pack(r,write=False):
    rows=r['printed']|r['gauges']
    with ZipFile(PREV)as old,ZipFile(PACK,'x' if write else 'r',ZIP_DEFLATED)as z:
        assert len(old.namelist())==20 and len(set(old.namelist()))==20
        for k,v in rows.items():
            member=v['archive_member']
            raw=read(v['project']) if k in REVISED else old.read(member)
            if 'project'in v:assert read(v['project'])==raw
            if write:z.writestr(member,raw)
            else:assert z.read(member)==raw
            with ZipFile(io.BytesIO(raw))as p:
                assert not any(i.endswith('.gcode')for i in p.namelist())
                conf=json.loads(p.read(CONFIG))
                validate_filament(conf,v)
                assert conf['enable_support']=='0' and conf['wall_loops']=='4'
                assert conf['sparse_infill_density']=='15%' and conf['sparse_infill_pattern']=='gyroid'
                if k=='key':assert conf['brim_type']=='no_brim' and conf['brim_width']=='0'
        assert len(z.namelist())==len(set(z.namelist()))==len(rows)==21

if __name__=='__main__':
    assert __debug__
    report=issue()
    if sys.argv[1:]==['--write']:
        assert not (D/'register.json').exists()
        pack(report,True)
        save(D/'register.json',report)
    assert load(D/'register.json')==report
    pack(report)
    print(report['totals'],report['lock_trial_seconds'])
