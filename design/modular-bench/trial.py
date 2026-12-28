"""P1 single-drive bench. The only substitute is M4 wheel material inside R20.5."""
from pathlib import Path
import sys
BENCH=Path(__file__).resolve().parent
sys.path.insert(0,str(BENCH.parent/'modular-preload'))
from accepted import *
from final_check import Group

def make(a,export,r):
    r['inputs'] += [ref(OUT/k) for k in ('wheel_d.py','square.py','base.py','register.json')]
    body=turn(a,'Wheel center only',[(10.8,143.7),(20.5,143.7),(20.5,124),
        (17.5,124),(17.5,89),(4,89),(4,138),(6.3,138),(9.3,139.55),(10.8,141.5)])
    plug=square(a,'Original 18 AF drive',8,1,78,89.3)
    a.bore(plug,'Tie clearance',8,77.8,89.4)
    a.combine(body,plug)
    export('stub',body,'outboard down')

def part():
    d=load(BENCH/'stub/build.json')
    assert d['status']=='replayed' and d['sources']==sources()
    return d['parts']['stub']

def case_files():
    selected=files()
    keys='spine servo bridge donor cushion_contact receiver liner_contact bearing1 inner outer bearing2 carrier cap axle capbolt ear hold'
    return {k:selected[k] for k in keys.split()}|dict(stub=part()['step'])

def start(script):
    return dict(script=ref(Path(script)),runtime=runtime_receipt(),release=False,
                inputs=[ref(p) for p in (BENCH/'trial.py',BENCH/'stub/build.json',
                    OUT/'final_check.py',OUT/'register.json',OUT/'M4/desktop.json',OUT/'bindings.json')],
                files=case_files(),source=sources(),status='running')

def preserve(r):
    assert r['source']==sources() and r['files']==case_files()
    assert r['runtime']==runtime_receipt()==load(OUT/'M4/desktop.json')['runtime']
    for v in [*r['files'].values(),*r['inputs'],r['script']]:read(v)
    r['preserved']=True

def slice_stub():
    dest=BENCH/'stub/plate.json'
    assert not dest.exists() and __debug__
    d=load(WORK/'dense.json')
    v=part()
    r=start(__file__)
    r.update(engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    assert (r['engine'],r['exe'])==(d['engine'],d['exe'])
    with tempfile.TemporaryDirectory(dir=BENCH,prefix='private-') as tmp:
        slicer.WORK=Path(tmp)
        p=slice_at_count('stub',read(v['stl']),v['pose'],90,Path(tmp))
        p.pop('preview')
        r['plate']=p
        print(p['estimate_g'],p['estimate_s'],p['extrusion_endpoints'],flush=True)
        save(dest,r)
        assert p['process']==d['M3']['wheel']['process'] and p['profile_bindings']==d['M3']['wheel']['profile_bindings']
        assert p['status']=='zero-support slice' and p['enable_support']=='0' and not p['warnings']
        assert p['geometry']['passed'] and not p['toolpaths']['support_xy_moves']
    preserve(r)
    r['status']='sliced'
    save(dest,r)

if __name__=='__main__':
    assert sys.argv[1]=='stub' and __debug__
    author(BENCH/'stub',make)
    slice_stub()
