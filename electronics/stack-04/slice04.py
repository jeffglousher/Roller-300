"""Estimate material with a private Limo process and offline X2D slices. Keep no print files."""
from pathlib import Path
import sys, json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import NativeCadClient, read, replay, find_base64, compact_native_stl, ref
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
    for n in ('S04','K22'):
        import base64
        c.call('cad_new_project',{})
        src=w['slot']['file'] if n=='S04' else w['inputs']['carrier']
        c.call('solid_import_step',dict(file_name=Path(src['path']).name,data_base64=base64.b64encode(read(src)).decode()))
        i,=[v['id'] for v in c.call('cad_compare_solids',{})['bodies'] if v['triangle_count']]
        _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=[i],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        stls[n]=compact_native_stl(raw)[0]
profile=ROOT/'design/roller-k22/plate/K22-carrier.3mf'
with zipfile.ZipFile(profile) as z:
    settings=z.read('Metadata/project_settings.config')
out={'model':w['model'],'engine':ver['engine'],'template':ref(profile),'script':ref(OUT/'slice04.py'),'profile':{},'grams':{},'peak_files':0}
for n,pose in [(name,face) for name in stls for face in ('assembly Z down',)]:
    with tempfile.TemporaryDirectory(prefix="Roller-electronics-mass-",dir=OUT) as d:
        td=Path(d)
        stl=td/'housing.stl'
        stl.write_bytes(stls[n])
        src,opts,_,_=slicer.create_project(stl,td,n,pose,False)
        tilted=td/'measure.3mf'
        with zipfile.ZipFile(src) as a,zipfile.ZipFile(tilted,'x',zipfile.ZIP_DEFLATED) as b:
            for f in a.namelist():
                data=a.read(f)
                if f=='3D/3dmodel.model':
                    import xml.etree.ElementTree as ET
                    # The legacy pose label indicates which face is DOWN. Check the actual transform.
                    m=ET.fromstring(data).find('.//{*}build/{*}item').get('transform')
                    tf=[float(x) for x in m.split()]
                    assert all(abs(u-v)<.001 for u,v in zip(tf,[1,0,0,0,1,0,0,0,1,181,128,-30],strict=True)),tf
                    out['bed_transform']=tf
                if f=='Metadata/project_settings.config':
                    data=settings
                    cfg=json.loads(data)
                    out['profile']={x:cfg[x] for x in ('filament_settings_id','filament_density','wall_loops','layer_height','sparse_infill_density','brim_type','brim_width','enable_support','support_type')}
                b.writestr(f,data)
        assert out['profile'] and out['bed_transform']
        result=p.ams.slice(tilted,td,td/'temp.gcode.3mf')
        pl=result['sliced_plates'][0]
        assert result['return_code']==0 and len(pl['objects'])==1
        m=sum(x['main_used_g'] for x in pl['filaments'])
        out['grams'][n+' '+pose]=dict(grams=round(m,4),pose=pose,warnings=pl.get('warning_message'),filaments=pl['filaments'],seconds=pl['total_predication'])
        print(n,pose,round(m,3),pl['total_predication'],str(pl.get('warning_message'))[:140],flush=True)
        out['peak_files']=max(out['peak_files'],sum(p.stat().st_size for p in td.rglob('*') if p.is_file()))
        assert out['peak_files']<8*1024*1024
    assert not td.exists()
read(w['model'])
(OUT/'slices.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')




