"""K7 pack. Keep inherited projects. Remove obsolete setup mandrel and K6 coupon."""
from base7 import *
from zipfile import ZipFile,ZIP_DEFLATED
from decimal import Decimal
from package_kit import validate_filament,CONFIG
import io

PACK=D/'Roller-K7-projects.zip'
PREV=K6/'Roller-K6-projects.zip'
REVISED=('stub','wheel-center','nut','liner','key','receiver','wheel')
def issue():
    r=load(K6/'register.json')
    del r['gauges']['pilot']
    r['gauges']['stub']=r['gauges'].pop('thread-stud')
    r['excluded']=['setup gauges'if 'removable guide' in k else k for k in r['excluded']]
    r.update(model=ref(D/'review/Roller-300-K7.limo'),prior=ref(K6/'register.json'),thread=T,
             archive=PACK.name,prior_archive=ref(PREV),trial_key='Fresh K7 pin for drive. No mandrel needed.')
    installed=selected7()
    all_rows=r['printed']|r['gauges']
    parts=parts7()
    for k in REVISED:
        v=parts[k]
        row=all_rows[k]
        report=D/('flat/slice.json' if k=='key' else 'print/plates.json')
        p=load(report)if k=='key' else load(report)['plates'][k]
        if k!='key':validate_profile(p,v)
        if 'installed'in row:row['installed']=installed[row['role']]
        if k in REVISED[:5]:row['archive_member']='01-hub-fit/'+('split-pin' if k=='key' else k)+'.3mf'
        row.update(step=v['step'],stl=v['stl'],project=p['project'],slice=ref(report),pose=v['pose'],
                   grams=str(Decimal(str(p['estimate_g']))),seconds=p['estimate_s'],revision='K7')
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
    trial=[rows[k]for k in REVISED[:5]]
    del r['totals']['01-cross-lock']
    r['totals']['01-hub-fit']=str(sum(Decimal(v['grams'])for v in trial))
    r['lock_trial_seconds']=sum(v['seconds']for v in trial)
    return r

def pack(r,write=False):
    rows=r['printed']|r['gauges']
    with ZipFile(PREV)as old,ZipFile(PACK,'x' if write else 'r',ZIP_DEFLATED)as z:
        assert len(old.namelist())==21 and len(set(old.namelist()))==21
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
        assert len(z.namelist())==len(set(z.namelist()))==len(rows)==20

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
