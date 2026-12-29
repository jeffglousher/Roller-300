"""Compile a self-contained plate pack. Retain original projects and receipts verbatim."""
import io
from decimal import Decimal
from parts4 import *
from package_kit import validate_filament,CONFIG,FILAMENTS,ARCHIVE
from zipfile import ZipFile, ZIP_DEFLATED

PACK=D/'Roller-K4-projects.zip'
FOLDERS={
 '01-key':'web-sample flange-sample key',
 '02-thread':'thread-stud thread-ring',
 '03-mount-check':'nut-slot strap-end',
 '04-drive':'donor-servo-adapter cushion receiver liner short-inner short-outer nut',
 '05-keepers':'servo-keeper keeper-in keeper-out',
 '06-trial-only':'wheel-center frame-coupon',
 '07-full-only':'frame wheel rim-ring tread',
 '08-service-tool':'pilot'}
PRODUCTION={'key','nut','liner','receiver','wheel','wheel-center'}
def issue():
    baseline=load(K/'register.json')
    hardware=baseline['hardware']
    del hardware['axle']
    parts4=parts()|load(D/'gauges/build.json')['parts']|load(D/'pilot/build.json')['parts']
    sets={}
    for folder in ('print','gauge-print','pilot-print'):
        report=D/folder/'plates.json'
        d=load(report)
        assert d['status']=='sliced' and d['preserved']
        for k,v in d['plates'].items():sets[k]=(v,ref(report))
    r=dict(release=False,powered=False,model=ref(D/'release-study/Roller-300-K4.limo'),prior=ref(K/'register.json'),
           archive=PACK.name,thread=T,hardware=hardware,printed={},gauges={},totals={},
           excluded=baseline['uses']['outside_totals'],trial_key='Print a new key after destructive tests')
    all3=baseline['printed']|baseline['gauges']
    for folder,names in FOLDERS.items():
        for name in names.split():
            prev=all3.get(name,{})
            gauge=name not in baseline['printed'] and name not in PRODUCTION
            row=dict(archive_member=folder+'/'+name+'.3mf')
            if not gauge:
                role=prev.get('role',name)
                row.update(role=role,trial=prev.get('trial',1),vehicle=prev.get('vehicle',2),installed=selected4()[role])
            if name in sets:
                p,report=sets[name]
                v=parts4[name]
                validate_profile(p,v)
                row.update(step=v['step'],stl=v['stl'],project=p['project'],slice=report,pose=v['pose'],
                           grams=str(Decimal(str(p['estimate_g']))),seconds=p['estimate_s'],revision='K4')
                assert row['pose']==p['orientation']
            else:
                assert name not in PRODUCTION
                row.update({k:prev[k] for k in ('step','stl','grams','seconds','pose','slice')})
                row.update(revision='K3',source_member=prev['archive_member'])
            row['material']='TPU' if name in ('liner','tread','cushion') else 'PETG'
            row['filament'],row['filament_id']=FILAMENTS[row['material']][:2]
            for k in ('step','stl','installed','slice','project'):
                if k in row:read(row[k])
            r['gauges' if gauge else 'printed'][name]=row
    assert set(r['printed'])==set(baseline['printed'])|{'key','nut'}
    assert len(r['gauges'])==7
    for mode in ('trial','vehicle'):
        a=r['printed'].values()
        amts={m:sum(Decimal(v['grams'])*v[mode] for v in a if v['material']==m)for m in ('PETG','TPU')}
        r['totals'][mode]=dict(grams=str(sum(amts.values())),**{k:str(v) for k,v in amts.items()},
                              seconds=sum(v['seconds']*v[mode] for v in a),pieces=sum(v[mode]for v in a))
    for folder in list(FOLDERS)[:3]:
        r['totals'][folder]=str(sum(Decimal((r['printed']|r['gauges'])[k]['grams']) for k in FOLDERS[folder].split()))
    return r

def pack(r,write=False):
    parts=r['printed']|r['gauges']
    with ZipFile(ARCHIVE)as baseline,ZipFile(PACK,'x' if write else 'r',ZIP_DEFLATED)as out:
        seen=[]
        for names in FOLDERS.values():
            for k in names.split():
                v=parts[k]
                f=v['archive_member']
                raw=read(v['project']) if v['revision']=='K4' else baseline.read(v['source_member'])
                if write:out.writestr(f,raw)
                else:assert out.read(f)==raw
                with ZipFile(io.BytesIO(raw))as p:
                    assert not any(n.endswith('.gcode')for n in p.namelist())
                    conf=json.loads(p.read(CONFIG))
                    validate_filament(conf,v)
                    assert conf['enable_support']=='0' and conf['wall_loops']=='4'
                    assert conf['sparse_infill_density']=='15%' and conf['sparse_infill_pattern']=='gyroid'
                seen.append(f)
        assert out.namelist()==seen and len(set(seen))==24
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    r=issue()
    if sys.argv[1:]==['--write']:
        assert not (D/'register.json').exists()
        pack(r,True)
        save(D/'register.json',r)
    pack(r)
    assert load(D/'register.json')==r
    print(r['totals'])
