"""Slice a smooth bearing coupon using the same profile and examine wall centerlines."""
from bearing_review import *
from trace9 import inspect_paths
import os, subprocess
import slices
import tempfile
from xml.etree import ElementTree as ET

def run(folder,studies):
    dest=D/folder
    dest.mkdir()
    src=load(K/'revised/plates.json')
    d=receipt(__file__)|dict(plates={},inputs=[ref(D/'bearing_review.py'),ref(K9/'trace9.py'),ref(C/'slices.py'),ref(K/'kit.py')],
           engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    assert all(d[k]==src[k] for k in ('runtime','engine','exe'))
    slices.C=D
    original=slices.make_project
    def rename(orig,k,n,keep):
        make=original(orig,k,n,None)
        def tagged(*args,**kwargs):
            file,conf,refs,bounds=make(*args,**kwargs)
            project=file.with_name('smooth.3mf')
            product,code=('Bambu TPU for AMS','GFU02') if k=='liner' else ('Bambu PETG HF','GFG02')
            assert conf['filament_settings_id']==[product+' @BBL X2D 0.4 nozzle']
            conf['filament_ids']=[code]
            with zipfile.ZipFile(file)as z,zipfile.ZipFile(project,'w',zipfile.ZIP_DEFLATED)as out:
                for name in z.namelist():
                    body=z.read(name)
                    if name=='Metadata/project_settings.config':body=json.dumps(conf).encode()
                    elif name.endswith(('.model','.config')):body=body.replace(b'Roller-300 M5 ',b'Roller-300 Smooth ')
                    out.writestr(name,body)
            assert not keep.exists()
            keep.write_bytes(project.read_bytes())
            return (project,conf,refs,bounds)
        return tagged
    slices.make_project=rename
    for part in studies:
        loc=D/part/'build.json'
        b=load(loc)
        assert b['status']=='replayed'
        d['inputs'].append(ref(loc))
        for k,v in b['parts'].items():
            assert k=='gauge'
            print('slicing',k,flush=True)
            p=slice_one(k,v,4,dest/(k+'.3mf'))
            validate_profile(p,v)
            d['plates'][k]=p
            print(k,p['estimate_g'],p['estimate_s'],{n:len(e)for n,e in p['flags'].items()},flush=True)
            save(dest/'plates.json',d)
    finish(d)
    d['status']='sliced'
    save(dest/'plates.json',d)

def trace(dest):
    assert not dest.exists()
    src=load(D/'print/plates.json')
    exe=slicer.INSTALL/'bambu-studio.exe'
    assert digest(exe)==src['exe'] and digest(slicer.INSTALL/'BambuStudio.dll')==src['engine']
    d=receipt(__file__)|dict(inputs=[ref(D/'print/plates.json'),ref(D/'bearing_review.py'),ref(K9/'trace9.py')],parts={})
    for name,base in [('gauge',86)]:
        row=src['plates'][name]
        read(row['project'])
        project=ROOT/row['project']['path']
        with tempfile.TemporaryDirectory(dir=D)as t:
            output=Path(t)/'slice.3mf'
            subprocess.run([str(exe),'--debug','2','--arrange','0','--slice','0','--export-3mf',
                str(output),str(project)],cwd=t,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT,
                env=dict(os.environ,TEMP=t,TMP=t),timeout=140,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
            geo=slicer.verify_sliced_geometry(project,output)
            assert geo['passed']
            with zipfile.ZipFile(output)as z:
                data=z.read('Metadata/plate_1.gcode')
                paths=slicer.inspect_gcode(data)
                assert not paths['support_xy_moves']
                rows=inspect_paths(data,base)
                result=dict(sections=len(rows),rays_per_layer=24,spread=max(max(q)-min(q)for q in rows.values()),
                            minimum=min(min(q)for q in rows.values()),maximum=max(max(q)for q in rows.values()))
                assert result['sections']==111 and result['spread']<.10,result
                print(name,result,flush=True)
                d['parts'][name]=dict(rows=rows,result=result,project=row['project'],geometry=geo,
                                toolpaths=paths,path_sha256=sha(data))
    finish(d)
    d['status']='paths checked'
    save(dest,d)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['slice']:run('print',['coupon'])
    elif sys.argv[1:]==['trace']:trace(D/'trace.json')
    else:raise ValueError('Use slice or trace')
