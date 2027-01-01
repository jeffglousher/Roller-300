"""K34. Three editable objects. Use the K30 seam-down process on the cropped lower."""
from coupon34 import *
import audit30 as u
from plate30 import LAYOUT,PROFILE,pack,height_profile
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
import re
import hashlib
import tempfile

A=D/'plate'
PROJECT=A/'K34-Housings.3mf'


def stock():
    rec=k.load(P/'build.json')
    assert rec['sources']==sources() and rec['replayed']
    return dict(frame=rec['frame'],lid=h.parts()['lid'])


def build():
    A.mkdir()
    pack.NAME='K34 Housings only'
    pack.D=D
    pack.LAYOUT=LAYOUT
    pack.STOCK.update(stock())
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        draft=Path(tmp)/'draft.3mf'
        pack.compose(draft,Path(tmp))
        with ZipFile(draft)as z,ZipFile(PROJECT,'x',ZIP_DEFLATED)as out:
            for n in z.namelist():
                raw=z.read(n)
                if n in (pack.XML,pack.META):
                    raw=raw.replace(b'K25 ',b'K34 ').replace(b' DS10 review HOLD',b' K34 fit')
                    raw=raw.replace(b'key="brim_type" value="outer_only"',b'key="brim_type" value="no_brim"')
                    raw=raw.replace(b'key="brim_width" value="2"',b'key="brim_width" value="0"')
                if n==pack.CONF:
                    cfg=json.loads(raw)
                    cfg['infill_direction']='22.5'
                    cfg['different_settings_to_system'][0]+=';infill_direction'
                    raw=json.dumps(cfg).encode()
                out.writestr(n,raw)
            out.writestr(PROFILE,height_profile())


def run():
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    assert not (A/'slice.json').exists()
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        job=Path(tmp)/'preview.gcode.3mf'
        rec=pack.slice_project(PROJECT,Path(tmp),job)
        k.save(A/'slice.json',rec)
        assert not rec['return_code']
        plate,=rec['sliced_plates']
        with ZipFile(job)as z:
            (A/'top.png').write_bytes(z.read('Metadata/top_1.png'))
            print(plate['filaments'][0]['total_used_g'],plate['total_predication'],plate['warning_message'],
                  json.loads(z.read('Metadata/plate_1.json'))['bbox_all'],flush=True)
            meta=ET.fromstring(z.read('Metadata/slice_info.config')).find('plate')
            print([(o.get('name'),o.get('skipped'))for o in meta.findall('object')],flush=True)
            from audit34 import inspect_job
            inspect_job(job,rec)


if __name__=='__main__':
    build()
    run()
