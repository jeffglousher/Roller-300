"""Keep issued plates in one archive with unambiguous K3 names. No geometry edits."""
from inventory import *
import io

def groups():
    d=issue()
    def item(k):
        return d['printed'][k] if k in d['printed']else d['gauges'][k]
    used=set()
    for folder,keys in [('01-first-fit','nut-slot strap-end'),
            ('02-drive','donor-servo-adapter receiver cushion liner short-inner short-outer'),
            ('03-keepers','servo-keeper keeper-in keeper-out'),
            ('04-trial-only','frame-coupon wheel-center'),
            ('05-full-only','frame wheel tread rim-ring')]:
        for k in keys.split():
            assert k not in used
            used.add(k)
            yield folder+'/'+k+'.3mf',item(k)
    assert used==set(d['printed'])|set(d['gauges'])

def relabel(name,body):
    if not name.endswith(('.config','.model')):return body
    return body.replace(b'Roller-300 M5 ',b'Roller-300 K3 ').replace(b'Roller-300 K1 ',b'Roller-300 K3 ')

def pack(dest):
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED)as out:
        for f,v in groups():
            buf=io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(read(v['project'])))as src,zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED)as dst:
                for k in src.namelist():dst.writestr(k,relabel(k,src.read(k)))
            out.writestr(f,buf.getvalue())

def check(dest):
    with zipfile.ZipFile(dest)as package:
        assert package.namelist()==[k for k,_ in groups()]
        for f,v in groups():
            with zipfile.ZipFile(io.BytesIO(package.read(f)))as plate,zipfile.ZipFile(io.BytesIO(read(v['project'])))as src:
                assert plate.namelist()==src.namelist()
                for k in src.namelist():
                    assert not k.endswith('.gcode')
                    assert relabel(k,src.read(k))==plate.read(k)
                assert b'Roller-300 K3 ' in plate.read('3D/3dmodel.model')
                assert src.read('Metadata/project_settings.config')==plate.read('Metadata/project_settings.config')
        print(len(package.namelist()),'K3 projects, only title and part labels updated')
if __name__=='__main__':
    dest=K/'Roller-K3-projects.zip'
    if sys.argv[1:]==['--write']:pack(dest)
    check(dest)
