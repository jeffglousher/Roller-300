"""Pin-only substitution. Reuse the other 20 K5 archive members byte for byte."""
from base6 import *
from zipfile import ZipFile,ZIP_DEFLATED
from decimal import Decimal
from package_kit import validate_filament,CONFIG
import io

PACK=D/'Roller-K6-projects.zip'
PREV=K5/'Roller-K5-projects.zip'
PIN='01-cross-lock/split-pin.3mf'

def issue():
    r=load(K5/'register.json')
    p=load(D/'flat/slice.json')
    key=r['printed']['key']
    v=pin6()
    key.update(archive_member=PIN,installed=v['step'],step=v['step'],stl=v['stl'],
               project=p['project'],slice=ref(D/'flat/slice.json'),pose=v['pose'],
               grams=str(Decimal(str(p['estimate_g']))),seconds=p['estimate_s'],revision='K6')
    r.update(model=ref(D/'review/Roller-300-K6.limo'),prior=ref(K5/'register.json'),
             archive=PACK.name,prior_archive=ref(PREV),trial_key='Discard any damaged pin. Fit a fresh one for the drive.')
    installed=selected6()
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
    trial=[rows[k]for k in ('key','nut','thread-stud')]
    r['totals']['01-cross-lock']=str(sum(Decimal(v['grams'])for v in trial))
    r['lock_trial_seconds']=sum(v['seconds']for v in trial)
    return r

def pack(r,write=False):
    rows=r['printed']|r['gauges']
    with ZipFile(PREV)as old,ZipFile(PACK,'x' if write else 'r',ZIP_DEFLATED)as z:
        assert set(old.namelist())=={v['archive_member'] for k,v in rows.items() if k!='key'}|{'01-cross-lock/key.3mf'}
        for k,v in rows.items():
            member=v['archive_member']
            raw=read(v['project']) if k=='key' else old.read(member)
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
