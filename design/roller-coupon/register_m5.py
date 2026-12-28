"""Compile the release-blocked production and trial registers from the checked plates."""
from decimal import Decimal
from m5 import *
from slices import parts

def accepted():
    items=parts()
    del items['bearing-keeper']
    for k,v in load(C/'caps/build.json')['parts'].items():
        if k.startswith('keeper-'):items[k]=v
    return items

def quantities(k):
    return dict(trial=int(k not in ('frame','wheel','tread','rim-ring')),
        vehicle=1 if k=='frame' else 0 if k in ('frame-coupon','wheel-center')else 2)

def validate_profile(p,v):
    assert p['source_sha256']==v['stl']['sha256']
    assert p['status']=='zero-support slice' and p['geometry']['passed'] and p['returncode']==0
    assert not p['warnings'] and not p['toolpaths']['support_xy_moves']
    assert p['applied']==dict(wall_loops='4',sparse_infill_density='15%',sparse_infill_pattern='gyroid',
            enable_support='0',top_shell_layers='5',bottom_shell_layers='3',layer_height='0.2',brim_width='3',brim_type='outer_only')
    assert p['process']['printer_settings_id']=='Bambu Lab X2D 0.4 nozzle'
    if 'project'in p:
        import io
        with zipfile.ZipFile(io.BytesIO(read(p['project']))) as z:
            settings=json.loads(z.read('Metadata/project_settings.config'))
            assert all(settings[k]==value for k,value in p['applied'].items())
            assert not any(k.endswith('.gcode')for k in z.namelist())

def grams(p):return Decimal(str(p['estimate_g']))

def build():
    accepted_parts=accepted()
    files_used=selected()
    reg=dict(status='fit review only',release=False,powered=False,model=ref(C/'M5/Roller-300-M5.limo'),printed={},hardware={},totals={})
    d=load(C/'p1-matched.json')
    old=load(BENCH/'register.json')
    assert set(d['plates'])==set(old['printed'])
    for k,v in old['printed'].items():validate_profile(d['plates'][k],v)
    reg['baseline_g']=dict(P1_original=old['totals']['grams'],P1_same_profile=str(sum(map(grams,d['plates'].values()))))
    for name in ('samples','drive','retainers'):
        path=C/name/'plates.json'
        batch=load(path)
        assert batch['status']=='sliced' and batch['preserved'] and all(batch[k]==d[k] for k in ('engine','exe','runtime'))
        for k,p in batch['plates'].items():
            if k=='bearing-keeper':continue
            v=accepted_parts[k]
            validate_profile(p,v)
            read(v['step'])
            read(v['stl'])
            assert p['orientation']==('Z down 45 deg' if k=='frame' else v['pose'])
            key={'short-inner':'inner','short-outer':'outer','donor-servo-adapter':'donor',
                 'cushion':'cushion_contact','liner':'liner_contact','tread':'tread_contact'}.get(k,k)
            material='TPU' if k in ('cushion','liner','tread')else 'PETG'
            assert material in p['process']['filament_settings_id'][0]
            assert v.get('installed_step',v['step'])==files_used[key]
            reg['printed'][k]=dict(material=material,**quantities(k),grams=str(grams(p)),seconds=p['estimate_s'],
                role=key,step=v['step'],stl=v['stl'],installed=files_used[key],project=p['project'],
                pose=p['orientation'],slice=ref(path),flags={s:len(t) for s,t in p['flags'].items()})
    rows=reg['printed']
    assert set(rows)==set(accepted_parts)
    for mode in ('trial','vehicle'):
        sums={m:sum((Decimal(r['grams'])*r[mode] for r in rows.values() if r['material']==m),Decimal(0))for m in ('PETG','TPU')}
        reg['totals'][mode]=dict(pieces=sum(r[mode]for r in rows.values()),seconds=sum(r['seconds']*r[mode]for r in rows.values()),
                                  grams=str(sum(sums.values())),**{m:str(n) for m,n in sums.items()})
    base=load(OUT/'register.json')['hardware_sets']
    for k in ('servo','bearing','axle','trim'):
        v=base[k]
        reg['hardware'][k]=dict(trial=0 if k=='trim' else v['one_drive'],vehicle=v['both_drives'],description=v['description'])
    for k,n,desc in [('M4',2,'M4 x 100 socket cap, two OD9 x 0.8 washers, AF7 locknut'),
                     ('M5',4,'M5 x 90 socket cap, two OD10 x 1 washers, AF8 locknut')]:
        reg['hardware'][k]=dict(trial=n,vehicle=2*n,description=desc,reference=files_used[k])
    reg['outside_totals']=['as-measured servo packers and clamp stops','removable guide and setup gauges',
          'external anchor, protective guard and bench instruments','wiring, electronics and covers','scrap and extra receiving prints']
    return reg
if __name__=='__main__':
    b=build()
    print(b['totals'],b['baseline_g'])
    path=C/'register.json'
    if sys.argv[1:]==['--write']:
        assert __debug__ and not path.exists()
        save(path,b)
    else:assert not sys.argv[1:] and load(path)==b
