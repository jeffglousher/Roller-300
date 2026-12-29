"""Pack the offline review without duplicating a job inside the slicer."""
from arrange import *
import hashlib
def bundle():
    assert __debug__
    a=load(D/'plates/verification.json')
    for ref_file in a['inputs']+[p for v in a['plates'].values()for p in v['files']]:read(ref_file)
    files=['README.md','plate-map.html','plates/top.png','plates/verification.json','controls.json']
    for k in JOBS:files.extend('plates/'+k+ext for ext in ('.3mf','.gcode.3mf','.png','.json'))
    files.append('rings/rings.limo')
    dest=D/'Roller-K10-X2D-AMS.zip'
    if not dest.exists():
        with ZipFile(dest,'x',ZIP_DEFLATED)as z:
            for f in files:z.write(D/f,f)
    with ZipFile(dest)as z:
        assert z.namelist()==files and z.testzip() is None
        for f in files:assert z.read(f)==(D/f).read_bytes()
    size=sum(p.stat().st_size for p in D.rglob('*')if p.is_file())
    assert size<64*1024**2
    print(ref(dest),size)
if __name__=='__main__':bundle()
