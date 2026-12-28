"""Compare the two installed prints at the same high perimeter cap on every plate."""
from plastic import *

def run(path):
    assert __debug__ and not path.exists()
    original=load(WORK/'five.json')
    old,src,reg=[json.loads(read(i)) for i in original['inputs']]
    build=load(WORK/'test-c/build.json')
    r=stamp()|dict(script=ref(Path(__file__)),inputs=[ref(WORK/f) for f in ('five.json','test-c/build.json','test-c/plastic.json')],
        engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'),DS10={},M3={},done=False)
    assert r['engine']==old['slicer_engine_sha256'] and r['exe']==old['slicer_exe_sha256']
    def dense(name,raw,pose):
        with tempfile.TemporaryDirectory(dir=WORK,prefix='private-')as t:
            slicer.WORK=Path(t)
            v=slice_at_count(name,raw,pose,90,Path(t))
            v.pop('preview')
            v.pop('extrusion_endpoints')
            return v
    def record(k,d,row,raw,pose):
        assert row['orientation']==pose and row['source_sha256']==sha(raw)
        assert row['process']['wall_loops']=='90' and row['toolpaths']['support_xy_moves']==0
        assert row['status']=='zero-support slice' and row['geometry']['passed'] and not row['warnings']
        template=original['current']['tread' if k=='tread' else 'wheel']
        assert row['process']==template['process']|dict(wall_loops='90') and row['profile_bindings']==template['profile_bindings']
        r[d][k]=row
        print(d,k,row['estimate_g'],list(row['toolpaths']['flagged_layers']),flush=True)
        save(path,r)
    for item in src['rows']:
        k=item['role']
        v=original['baseline'][k]
        raw=payload(item['source'])
        assert sha(raw)==v['sha256']
        record(k,'DS10',dense(k,raw,v['pose']),raw,v['pose'])
    for k,v in reg.items():
        source=build['parts'].get(k,v)
        raw=read(source['stl'])
        pose=source['pose']
        if k=='spine':row=load(WORK/'test-c/plastic.json')['plates']['spine90']
        elif v['walls']==90:row=load(HERE/v['plate'])['plates'][k]
        else:row=dense(k,raw,pose)
        record(k,'M3',row,raw,pose)
    r['done']=True
    save(path,r)

if __name__=='__main__':run(WORK/sys.argv[1])
