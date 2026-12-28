"""Run only offline slices for the modified solids, store editable X2D projects."""
from kit import *
import slices
import tempfile

def run(folder,studies):
    dest=K/folder
    dest.mkdir()
    src=load(C/'samples/plates.json')
    d=receipt(__file__)|dict(plates={},inputs=[ref(C/'slices.py'),ref(K/'kit.py')],
           engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    assert all(d[k]==src[k] for k in ('runtime','engine','exe'))
    slices.C=K
    original=slices.make_project
    def rename(orig,k,n,keep):
        make=original(orig,k,n,None)
        def tagged(*args,**kwargs):
            file,*rest=make(*args,**kwargs)
            project=file.with_name('kit.3mf')
            with zipfile.ZipFile(file)as z,zipfile.ZipFile(project,'w',zipfile.ZIP_DEFLATED)as out:
                for name in z.namelist():
                    body=z.read(name)
                    if name.endswith(('.model','.config')):body=body.replace(b'Roller-300 M5 ',b'Roller-300 K1 ')
                    out.writestr(name,body)
            assert not keep.exists()
            keep.write_bytes(project.read_bytes())
            return (project,*rest)
        return tagged
    slices.make_project=rename
    for part in studies:
        loc=K/part/'build.json'
        b=load(loc)
        assert b['status']=='replayed'
        d['inputs'].append(ref(loc))
        for k,v in b['parts'].items():
            if 'stl'not in v:continue
            p=slice_one(k,v,4,dest/(k+'.3mf'))
            validate_profile(p,v)
            d['plates'][k]=p
            print(k,p['estimate_g'],p['estimate_s'],{n:len(e)for n,e in p['flags'].items()},flush=True)
            save(dest/'plates.json',d)
    finish(d)
    d['status']='sliced'
    save(dest/'plates.json',d)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
