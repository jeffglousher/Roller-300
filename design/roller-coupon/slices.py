"""One part per project. Keep editable placements, never export machine code."""
from coupon import *
import re
from unittest.mock import patch
from xml.etree import ElementTree as ET

def parts():
    allparts=load(OUT/'register.json')['printed']
    models={k:v for k,v in allparts.items() if k not in ('carrier','spine','bridge','inboard-bearing-cap')}
    for folder in ('integral','half'):
        models.update(load(C/folder/'build.json')['parts'])
    models['wheel-center']=cuts()['wheel-center']
    return models

def make_project(orig,k,n,keep):
    def project(stl,folder,role,orientation,support):
        assert not support
        file,conf,refs,bounds=orig(stl,folder,role,orientation,False)
        conf['wall_loops']=str(n)
        name='Roller-300 M5 '+k+' fit review'
        out=folder/'input.3mf'
        with zipfile.ZipFile(file)as src, zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)as dst:
            for item in src.namelist():
                data=src.read(item)
                if item=='Metadata/project_settings.config':
                    data=json.dumps(conf).encode()
                elif item.endswith(('.model','.config')):
                    data=data.replace((role+' DS10 review HOLD').encode(),name.encode())
                dst.writestr(item,data)
        if keep:
            assert not keep.exists()
            keep.write_bytes(out.read_bytes())
        return out,conf,refs,bounds
    return project

def slice_one(k,v,n,dest):
    original=slicer.create_project
    pose=v['pose']
    matrices=original.__globals__['MATRICES']
    if k=='frame':
        h=math.sqrt(.5)
        matrices['Z down 45 deg']=[h,h,0,-h,h,0,0,0,1]
        pose='Z down 45 deg'
    role='tread'if k in ('cushion','liner','tread')else k
    with tempfile.TemporaryDirectory(dir=C,prefix='private-')as t:
        slicer.WORK=Path(t)
        with patch.object(slicer,'create_project',make_project(original,k,n,dest)):
            p=slicer.slice_one(role,read(v['stl']),pose,Path(t))
        assert p['status']=='zero-support slice',str(p)[-750:]
        p.pop('preview')
        with zipfile.ZipFile(Path(t)/'sliced.3mf')as z:
            applied=json.loads(z.read('Metadata/project_settings.config'))
            p['applied']={k:applied[k]for k in ('wall_loops','sparse_infill_density','sparse_infill_pattern',
                'enable_support','top_shell_layers','bottom_shell_layers','layer_height','brim_width','brim_type')}
            assert applied['sparse_infill_density']=='15%' and applied['sparse_infill_pattern']=='gyroid'
            assert applied['wall_loops']==str(n) and applied['enable_support']=='0'
            gcode=z.read('Metadata/plate_1.gcode')
            p['path_sha256']=sha(gcode)
            p['flags']=zones(gcode)
        assert not p['toolpaths']['support_xy_moves'] and not p['warnings'] and p['geometry']['passed']
        if dest:p['project']=ref(dest)
        return p

def zones(data):
    # Report layer interval and XY range for the actual deposition paths.
    group={}
    layer=0
    kind=''
    x=y=0
    for line in data.splitlines():
        if line==b'; CHANGE_LAYER':layer+=1
        if line.startswith(b'; FEATURE: '):kind=line[11:].decode().strip()
        if not layer or not line.startswith((b'G1 ',b'G0 ',b'G2 ',b'G3 ')):continue
        d={j:float(n)for j,n in re.findall(rb' ([XYE])(-?[\d.]+)',line)}
        x,y=d.get(b'X',x),d.get(b'Y',y)
        if not (d.get(b'E',0)>0 and (b'X'in d or b'Y'in d)):continue
        if kind not in ('Bridge','Internal bridge','Floating vertical shell','Overhang wall'):continue
        row=group.setdefault(kind,{}).setdefault(layer,[0,256,256,0,0])
        row[0]+=1
        row[1:]=[min(row[1],x),min(row[2],y),max(row[3],x),max(row[4],y)]
    return group

def run(folder,keys,n):
    assert __debug__ and not folder.exists()
    folder.mkdir()
    dest=folder/'plates.json'
    selected=parts()
    d=receipt(__file__)|dict(plates={},engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    try:
        for k in keys:
            v=selected[k]
            p=slice_one(k,v,n,folder/(k+'.3mf'))
            d['plates'][k]=p
            print(k,p['estimate_g'],p['estimate_s'],{x:len(y) for x,y in p['flags'].items()},flush=True)
            save(dest,d)
        finish(d)
        d['status']='sliced'
    except BaseException as e:
        d.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,d)
if __name__=='__main__':run(C/sys.argv[1],sys.argv[3:],int(sys.argv[2]))
