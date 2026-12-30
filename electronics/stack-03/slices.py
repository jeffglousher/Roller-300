"""Estimate material with a private Limo process and offline X2D slices. Keep no print files."""
from pathlib import Path
import sys, json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import NativeCadClient, read, replay, find_base64, compact_native_stl
OUT=Path(__file__).resolve().parent
w=json.loads((OUT/'assembly.json').read_bytes())
sys.path.insert(0,str(ROOT/'design/roller-k11'))
import print11 as p
slicer=p.slicer
import tempfile,zipfile
cs=ROOT/'design/roller-k14/plates/verified.json'
ver=json.loads(cs.read_bytes())
assert p.ams.digest(p.ams.EXE)==ver['exe'] and p.ams.digest(p.ams.EXE.parent/'BambuStudio.dll')==ver['engine']
read(w['model'])
stls={}
with NativeCadClient(timeout_seconds=140) as c:
    for n in ('Arm 1','Arm -1'):
        import base64
        c.call('cad_new_project',{})
        src=w['geometry'][n]['file']
        c.call('solid_import_step',dict(file_name=Path(src['path']).name,data_base64=base64.b64encode(read(src)).decode()))
        i,=[v['id'] for v in c.call('cad_compare_solids',{})['bodies'] if v['triangle_count']]
        _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=[i],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        stls[n]=compact_native_stl(raw)[0]
support='--supports' in sys.argv
out={'model':w['model'],'engine':ver['engine'],'profile':{},'grams':{},'peak_files':0}
for n,pose in [(name,face) for name in stls for face in ('inboard down','outboard down','assembly Z up','assembly Z down')]:
    with tempfile.TemporaryDirectory(prefix="Roller-electronics-mass-",dir=OUT) as d:
        td=Path(d)
        stl=td/'housing.stl'
        stl.write_bytes(stls[n])
        src,opts,_,_=slicer.create_project(stl,td,'S03',pose,False)
        tilted=td/'measure.3mf'
        with zipfile.ZipFile(src) as a,zipfile.ZipFile(tilted,'x',zipfile.ZIP_DEFLATED) as b:
            for f in a.namelist():
                data=a.read(f)
                if f=='Metadata/project_settings.config':
                    cfg=json.loads(data)
                    if support:
                        cfg['enable_support']='1'
                        cfg['support_type']='normal(auto)'
                        cfg['different_settings_to_system'][0]+=';enable_support;support_type'
                    cfg['brim_type']='no_brim'
                    cfg['different_settings_to_system'][0]+=';brim_type'
                    data=json.dumps(cfg).encode()
                    out['profile']={x:cfg[x] for x in ('filament_settings_id','filament_density','wall_loops','layer_height','sparse_infill_density','brim_type','enable_support','support_type')}
                b.writestr(f,data)
        assert out['profile']
        result=p.ams.slice(tilted,td,td/'temp.gcode.3mf')
        pl=result['sliced_plates'][0]
        assert result['return_code']==0 and len(pl['objects'])==1
        m=sum(x['main_used_g'] for x in pl['filaments'])
        out['grams'][n+' '+pose]=dict(grams=round(m,4),pose=pose,warnings=pl.get('warning_message'),filaments=pl['filaments'],seconds=pl.get('prediction'))
        print(n,pose,round(m,3),str(pl.get('warning_message'))[:140],flush=True)
        out['peak_files']=max(out['peak_files'],sum(p.stat().st_size for p in td.rglob('*') if p.is_file()))
        assert out['peak_files']<8*1024*1024
    assert not td.exists()
read(w['model'])
(OUT/('supported.json' if support else 'slices.json')).write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')


