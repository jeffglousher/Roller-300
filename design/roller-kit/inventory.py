"""Compile K3 from selected projects. Never issue alternative K1/K2 parts."""
from decimal import Decimal
from verify_kit import *

ARCHIVE=K/'Roller-K3-projects.zip'
FLEXIBLE={'cushion','liner','tread'}
FILAMENTS={'TPU':('Bambu TPU for AMS','GFU02','TPU-AMS','1.26'),
           'PETG':('Bambu PETG HF','GFG02','PETG','1.28')}
FOLDERS=[('01-first-fit','nut-slot strap-end'),
         ('02-drive','donor-servo-adapter receiver cushion liner short-inner short-outer'),
         ('03-keepers','servo-keeper keeper-in keeper-out'),
         ('04-trial-only','frame-coupon wheel-center'),
         ('05-full-only','frame wheel tread rim-ring')]

def issue():
    baseline=load(C/'register.json')
    b=load(K/'K3/views.json')
    assert b['status']=='replayed' and b['files']==installed('relief','rim-b')
    read(b['model'])
    result=dict(release=False,powered=False,status='disconnected fit only',model=b['model'],
            prior=ref(C/'register.json'),printed={},gauges={},hardware={},totals={})
    selected=result['printed']
    for k in ('donor-servo-adapter','short-inner','short-outer','receiver','cushion','liner'):
        selected[k]=baseline['printed'][k]
    for geom,plates,keys in [
          ('mounts','plates','keeper-in keeper-out servo-keeper'),
          ('relief','revised','frame frame-coupon'),('rim-b','rolling-b','wheel rim-ring tread wheel-center'),
          ('station','check-fit','nut-slot strap-end')]:
        folder=K/plates
        batch=load(folder/'plates.json')
        src=load(K/geom/'build.json')
        assert src['status']=='replayed' and batch['status']=='sliced' and batch['preserved']
        assert src['runtime']==batch['runtime']==b['runtime']
        for k in keys.split():
            v=src['parts'][k]
            p=batch['plates'][k]
            validate_profile(p,v)
            assert p['orientation']==('Z down 45 deg'if k=='frame'else v['pose'])
            row=dict(step=v['step'],stl=v['stl'],project=p['project'],pose=p['orientation'],
                    slice=ref(folder/'plates.json'),grams=str(Decimal(str(p['estimate_g']))),seconds=p['estimate_s'],
                    material='TPU'if k=='tread'else 'PETG',flags={n:len(u) for n,u in p['flags'].items()})
            if geom=='station':
                result['gauges'][k]=row
                continue
            old=baseline['printed'][k]
            selected[k]=dict(row,role=old['role'],trial=old['trial'],vehicle=old['vehicle'],
                    installed=b['files'][old['role']])
    assert set(selected)==set(baseline['printed'])
    for k,v in selected.items():
        assert b['files'][v['role']]==v['installed']
        if k=='tread':assert b['files'][k]==v['step']
        for key in ('project','step','stl','installed','slice'):read(v[key])
    result['archive']=ARCHIVE.relative_to(ROOT).as_posix()
    parts=selected|result['gauges']
    for folder,keys in FOLDERS:
        for k in keys.split():
            v=parts.pop(k)
            assert v['material']==('TPU' if k in FLEXIBLE else 'PETG')
            v['filament'],v['filament_id']=FILAMENTS[v['material']][:2]
            v['archive_member']=folder+'/'+k+'.3mf'
    assert not parts
    for mode in ('trial','vehicle'):
        totals={m:sum(Decimal(v['grams'])*v[mode] for v in selected.values() if v['material']==m)for m in ('PETG','TPU')}
        result['totals'][mode]=dict(grams=str(sum(totals.values())),**{k:str(v)for k,v in totals.items()},
             seconds=sum(v['seconds']*v[mode] for v in selected.values()),pieces=sum(v[mode] for v in selected.values()))
    result['totals']['first_gauge_g']=str(sum(Decimal(v['grams'])for v in result['gauges'].values()))
    h=result['hardware']
    for k in ('bearing','servo','axle'):h[k]=baseline['hardware'][k]
    for key,n,q,t,v in [
        ('screw','M4 x 20 socket cap',20,6,20),('nut','M4 plain hex, nominal AF7 x 3.2',90,6,20),
        ('washer','M4 flat, nominal OD9 x 0.8, mounts only',90,6,12)]:
        assert t<=v<=q
        h[key]=dict(description=n,label_count=q,trial=t,vehicle=v,remaining_if_full_kit=q-v)
    result['uses']={'per_drive':dict(servo_strap=2,bearing_keepers=4,wheel_ring_only=4),
                    'consumption':'Trial fasteners transfer. Ring heads seat directly. No split washers.',
                    'assumed_threads':'M4 x 0.7 and M6 x 1.0, verify on receipt',
                    'outside_totals':baseline['outside_totals']}
    return result

if __name__=='__main__':
    assert __debug__
    r=issue()
    dest=K/'register.json'
    if sys.argv[1:]==['--write']:
        assert not dest.exists()
        save(dest,r)
    else:assert load(dest)==r
    print(r['totals'])
