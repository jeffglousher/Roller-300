"""Use the exact Bambu X2D profiles from M3. TPU uses the tread preset."""
from base import *

def run(folder):
    parts=partset(folder)
    out=OUT/folder/'plates.json'
    assert not out.exists() and __debug__
    d=load(WORK/'dense.json')
    r=record(__file__)|dict(engine=digest(slicer.INSTALL/'BambuStudio.dll'),
      exe=digest(slicer.INSTALL/'bambu-studio.exe'),plates={},done=False,build=ref(OUT/folder/'build.json'))
    assert (r['engine'],r['exe'])==(d['engine'],d['exe'])
    for k,v in parts.items():
        if 'stl' not in v:continue
        with tempfile.TemporaryDirectory(dir=OUT,prefix='private-')as t:
            slicer.WORK=Path(t)
            role='tread' if k in ('cushion','liner','tread') else k
            template=d['M3']['tread' if role=='tread' else 'wheel']
            row=slice_at_count(role,read(v['stl']),v['pose'],90,Path(t))
            row.pop('preview')
            row.pop('extrusion_endpoints')
            r['plates'][k]=row
            save(out,r)
            assert row['profile_bindings']==template['profile_bindings'] and row['process']==template['process']
            assert row['enable_support']=='0' and row['status']=='zero-support slice'
            assert not row['warnings'] and row['geometry']['passed'] and row['toolpaths']['support_xy_moves']==0
            print(k,row['estimate_g'],str(row['toolpaths']['flagged_layers'])[:160],flush=True)
    r['done']=True
    save(out,r)

if __name__=='__main__':run(sys.argv[1])
