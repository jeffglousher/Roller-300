"""Keep issued plates in one archive with unambiguous K3 names. No geometry edits."""
from inventory import *
import io

CONFIG='Metadata/project_settings.config'

def groups():
    d=issue()
    parts=d['printed']|d['gauges']
    return {v['archive_member']:v for folder,keys in FOLDERS for v in (parts[k] for k in keys.split())}

def validate_filament(config,v):
    name,code,kind,density=FILAMENTS[v['material']]
    assert (name,code)==(v['filament'],v['filament_id'])
    assert config['printer_settings_id']=='Bambu Lab X2D 0.4 nozzle'
    assert config['filament_settings_id']==[name+' @BBL X2D 0.4 nozzle']
    assert config['filament_ids']==[code] and config['filament_type']==[kind]
    assert config['filament_vendor']==['Bambu Lab'] and config['filament_density']==[density]
    assert config['filament_diameter']==['1.75']

def relabel(name,body,v):
    if name==CONFIG:
        # The source template carries Generic PETG's ID even on TPU plates.
        # Permit this single field to change. Reject any different profile.
        src=json.loads(body)
        if src['filament_ids']==['GFG99']:
            assert body.count(b'"GFG99"')==1
            body=body.replace(b'"GFG99"',json.dumps(v['filament_id']).encode())
        validate_filament(json.loads(body),v)
        return body
    if not name.endswith(('.config','.model')):return body
    return body.replace(b'Roller-300 M5 ',b'Roller-300 K3 ').replace(b'Roller-300 K1 ',b'Roller-300 K3 ')

def pack(dest):
    with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED)as out:
        for f,v in groups().items():
            buf=io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(read(v['project'])))as src,zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED)as dst:
                for k in src.namelist():dst.writestr(k,relabel(k,src.read(k),v))
            out.writestr(f,buf.getvalue())

def check(dest):
    with zipfile.ZipFile(dest)as package:
        rows=groups()
        assert package.namelist()==list(rows) and len(rows)==17
        for f,v in rows.items():
            with zipfile.ZipFile(io.BytesIO(package.read(f)))as plate,zipfile.ZipFile(io.BytesIO(read(v['project'])))as src:
                assert plate.namelist()==src.namelist()
                for k in src.namelist():
                    assert not k.endswith('.gcode')
                    assert relabel(k,src.read(k),v)==plate.read(k)
                assert b'Roller-300 K3 ' in plate.read('3D/3dmodel.model')
                expected=json.loads(src.read(CONFIG))
                expected['filament_ids']=[v['filament_id']]
                assert expected==json.loads(plate.read(CONFIG))
                validate_filament(expected,v)
        print(len(package.namelist()),'K3 projects, verified labels, meshes, profiles and filament IDs')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    dest=ARCHIVE
    if sys.argv[1:]==['--write']:pack(dest)
    check(dest)
