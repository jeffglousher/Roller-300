"""Provide a Preview-only Bambu package without changing the verified G-code."""
from pathlib import Path
import hashlib, json, re
from zipfile import ZipFile, ZIP_DEFLATED
D=Path(__file__).resolve().parent
def preview(src,dst,expected):
    with ZipFile(src)as z:
        g='Metadata/plate_1.gcode'
        raw=z.read(g)
        assert hashlib.sha256(raw).hexdigest()==expected
        assert hashlib.md5(raw).hexdigest().upper()==z.read(g+'.md5').decode()
        if not dst.exists():
            with ZipFile(dst,'x',ZIP_DEFLATED)as o:
                for p in z.namelist():
                    if p.startswith(('3D/_rels/','3D/Objects/')) or p=='Metadata/cut_information.xml':continue
                    v=z.read(p)
                    if p=='3D/3dmodel.model':
                        v=re.sub(rb'(<resources>).*?(</resources>)',rb'\1\2',v,flags=re.S)
                        v=re.sub(rb'(<build [^>]*>).*?(</build>)',rb'\1\2',v,flags=re.S)
                    if p=='Metadata/model_settings.config':
                        v=re.sub(rb'<(object|model_instance)\b[^>]*>.*?</\1>',b'',v,flags=re.S)
                        v=re.sub(rb'<assemble>.*?</assemble>',b'<assemble/>',v,flags=re.S)
                    o.writestr(p,v)
        with ZipFile(dst)as copy:
            assert copy.testzip() is None and copy.read(g)==raw and copy.read(g+'.md5')==z.read(g+'.md5')
            for p in ('Metadata/project_settings.config','Metadata/slice_info.config','Metadata/plate_1.json'):
                assert z.read(p)==copy.read(p)
            print(dst.name,expected)
if __name__=='__main__':
    flex=D.parent/'roller-k24/flex'
    preview(flex/'K24-flex.gcode.3mf',D/'Roller-TPU-4.gcode.3mf',json.loads((flex/'verified.json').read_bytes())['job']['gcode_sha256'])
