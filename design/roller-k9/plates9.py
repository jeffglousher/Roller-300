"""Issue only K9 projects with a matched filament preset, one part per plate."""
from base9 import *
import slices
import tempfile
from xml.etree import ElementTree as ET

def run(folder,studies):
    dest=D/folder
    dest.mkdir()
    src=load(K/'revised/plates.json')
    d=receipt(__file__)|dict(plates={},inputs=[ref(D/'base9.py'),ref(C/'slices.py'),ref(K/'kit.py')],
           engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    assert all(d[k]==src[k] for k in ('runtime','engine','exe'))
    slices.C=D
    original=slices.make_project
    def rename(orig,k,n,keep):
        make=original(orig,k,n,None)
        def tagged(*args,**kwargs):
            file,conf,refs,bounds=make(*args,**kwargs)
            project=file.with_name('k9.3mf')
            product,code=('Bambu TPU for AMS','GFU02') if k=='liner' else ('Bambu PETG HF','GFG02')
            assert conf['filament_settings_id']==[product+' @BBL X2D 0.4 nozzle']
            conf['filament_ids']=[code]
            with zipfile.ZipFile(file)as z,zipfile.ZipFile(project,'w',zipfile.ZIP_DEFLATED)as out:
                for name in z.namelist():
                    body=z.read(name)
                    if name=='Metadata/project_settings.config':body=json.dumps(conf).encode()
                    elif name.endswith(('.model','.config')):body=body.replace(b'Roller-300 M5 ',b'Roller-300 K9 ')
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
            assert k in ('receiver','gauge')
            print('slicing',k,flush=True)
            p=slice_one(k,v,4,dest/(k+'.3mf'))
            validate_profile(p,v)
            d['plates'][k]=p
            print(k,p['estimate_g'],p['estimate_s'],{n:len(e)for n,e in p['flags'].items()},flush=True)
            save(dest/'plates.json',d)
    finish(d)
    d['status']='sliced'
    save(dest/'plates.json',d)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
