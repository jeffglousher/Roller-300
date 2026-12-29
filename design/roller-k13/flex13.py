"""Controlled offline X2D slicer comparison. Keep the free geometry fixed."""
from k13 import *
import print11, re, hashlib
from collections import Counter
from print11 import ams, ZipFile, ZIP_DEFLATED, CONF, tempfile
CONTROL={'cushion':K11/'plates/02-Input-TPU.gcode.3mf',
         'liner':K10.parent/'roller-k10-ams/plates/02-K10-TPU.gcode.3mf'}

def profile(walls,density):
    return dict(wall_loops=str(walls),top_shell_layers='3',bottom_shell_layers='3',
        top_shell_thickness='0.6',minimum_sparse_infill_area='0',
        sparse_infill_pattern='gyroid',sparse_infill_density=str(density)+'%')

def modify(src,dst,change):
    with ZipFile(src)as a,ZipFile(dst,'x',ZIP_DEFLATED)as b:
        for n in a.namelist():
            raw=a.read(n)
            if n==CONF:
                c=json.loads(raw)
                assert change.keys()<=c.keys()
                c.update(change)
                c['different_settings_to_system'][0]+=';'+';'.join(sorted(change))
                raw=json.dumps(c).encode()
            b.writestr(n,raw)

def extrusion(artifact,change):
    with ZipFile(artifact)as z:
        data=z.read('Metadata/plate_1.gcode')
        assert hashlib.md5(data).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        c=json.loads(z.read(CONF))
        for k,v in change.items():assert c[k]==v,(k,c[k],v)
    assert re.search(rb'^M83\b',data,re.M) and not re.search(rb'^M82\b',data,re.M)
    counter=Counter()
    sparse=[]
    for i,block in enumerate(data.decode().split('; CHANGE_LAYER\n')[1:],1):
        role=None
        for l in block.splitlines():
            if l.startswith('; FEATURE: '):role=l[11:].strip()
            if role in (None,'Brim','Custom'):continue
            m=re.search(r'^G[123]\s.*?\b[XY][-\d.]+.*?\bE([.\d]+)\b',l)
            if m and float(m[1])>0:
                counter[role]+=float(m[1])
                if role=='Sparse infill' and i not in sparse:sparse.append(i)
    assert counter['Outer wall'] and not any('support' in key.lower() for key in counter)
    return dict(sha256=sha(data),layers=i,xy_extrusion_mm={k:round(v,5)for k,v in counter.items()},
       model_E_mm=round(sum(counter.values()),5),sparse_layers=sparse)

def test():
    assert __debug__
    manifest=load(K11/'plates/verified.json')
    assert ams.digest(ams.EXE)==manifest['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==manifest['engine']
    r=dict(engine=manifest['engine'],exe=manifest['exe'],script=ref(Path(__file__)),tests={})
    name=D/'tpu-study.json'
    assert not name.exists()
    for key,p in CONTROL.items():
        group=r['tests'][key]=dict(control=ref(p),base=extrusion(p,{}),variants=[])
        print(key,group['base'],flush=True)
        for walls,density in [(2,15),(2,25),(1,15),(1,25)]:
            with tempfile.TemporaryDirectory(dir=D) as t:
                folder=Path(t)
                f=folder/'test.3mf'
                o=folder/'sample.gcode.3mf'
                change=profile(walls,density)
                src=Path(str(p).replace('.gcode.3mf','.3mf'))
                group['project']=ref(src)
                modify(src,f,change)
                receipt=ams.slice(f,folder,o)
                assert receipt['return_code']==0 and not receipt['sliced_plates'][0]['warning_message']
                test=extrusion(o,change)
                test.update(settings=change,reduction_pct=round(100*(1-test['model_E_mm']/group['base']['model_E_mm']),2))
                group['variants'].append(test)
                print(key,walls,density,test['xy_extrusion_mm'],len(test['sparse_layers']),test['reduction_pct'],flush=True)
                save(name,r)
if __name__=='__main__':test()
