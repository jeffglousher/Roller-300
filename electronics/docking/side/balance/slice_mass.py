"""Estimate material with a private Limo process and offline X2D slices. Keep no print files."""
from pathlib import Path
import sys, json
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import NativeCadClient, read, replay, find_base64, compact_native_stl
w=json.loads((ROOT/'electronics/hub-r09/harness/check.json').read_bytes())
sys.path.insert(0,str(ROOT/'design/roller-k11'))
import print11 as p
slicer=p.slicer
import tempfile,zipfile
cs=ROOT/'design/roller-k14/plates/verified.json'
ver=json.loads(cs.read_bytes())
assert p.ams.digest(p.ams.EXE)==ver['exe'] and p.ams.digest(p.ams.EXE.parent/'BambuStudio.dll')==ver['engine']
faces={'Cover':'assembly Z up','Sole':'assembly Z down','Face':'face down','Back':'rear down','Guide 1':'assembly Z down','Guide -1':'assembly Z down'}
slicer.create_project.__globals__['MATRICES'].update({'face down':[0,0,-1,0,1,0,1,0,0],'rear down':[0,0,1,0,1,0,-1,0,0]})
read(w['model'])
stls={}
with NativeCadClient(timeout_seconds=200) as c:
    replay(c,ROOT/w['model']['path'])
    for n in faces:
        _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=[w['ids'][n]],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        stls[n]=compact_native_stl(raw)[0]
out={'model':w['model'],'engine':ver['engine'],'profile':{},'grams':{},'peak_files':0}
for n,pose in faces.items():
    with tempfile.TemporaryDirectory(prefix="Roller-electronics-mass-",dir=ROOT/"electronics/docking/side") as d:
        td=Path(d)
        stl=td/'housing.stl'
        stl.write_bytes(stls[n])
        src,opts,_,_=slicer.create_project(stl,td,'R09',pose,False)
        tilted=td/'measure.3mf'
        with zipfile.ZipFile(src) as a,zipfile.ZipFile(tilted,'x',zipfile.ZIP_DEFLATED) as b:
            for f in a.namelist():
                data=a.read(f)
                if f=='Metadata/project_settings.config':
                    cfg=json.loads(data)
                    cfg['brim_type']='no_brim'
                    cfg['different_settings_to_system'][0]+=';brim_type'
                    data=json.dumps(cfg).encode()
                    out['profile']={x:cfg[x] for x in ('filament_settings_id','filament_density','wall_loops','layer_height','sparse_infill_density','brim_type','enable_support')}
                b.writestr(f,data)
        assert out['profile']
        result=p.ams.slice(tilted,td,td/'temp.gcode.3mf')
        pl=result['sliced_plates'][0]
        assert result['return_code']==0 and len(pl['objects'])==1
        m=sum(x['main_used_g'] for x in pl['filaments'])
        out['grams'][n]=dict(grams=round(m,4),pose=pose,warnings=pl.get('warning_message'))
        print(n,round(m,3),str(pl.get('warning_message'))[:140],flush=True)
        out['peak_files']=max(out['peak_files'],sum(p.stat().st_size for p in td.rglob('*') if p.is_file()))
        assert out['peak_files']<40*1024*1024
    assert not td.exists()
read(w['model'])
print(json.dumps(out))
