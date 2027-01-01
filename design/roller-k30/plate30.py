"""Offline Bambu project. One seam-down frame plus two K30 lids, variable clamp layers."""
import tempfile
import json
from zipfile import ZipFile, ZIP_DEFLATED
from housing30 import k, D, K28, parts, Path
from profile28 import PROFILE

def height_profile():
    # Resolve the 10.5 mm step from the split to the motor pad.
    return '\n'.join(f'object_id={i}|0;0.2;20.39;0.2;20.4;0.1;20.79;0.1;20.8;0.2;{h};0.2'
                     for i,h in enumerate((41,34.2,34.2),1)).encode()


P=D/'plates'
NAME='K30-Seam-Down'
PROJECT=P/(NAME+'.3mf')
JOB=P/(NAME+'.gcode.3mf')
RECORD=P/'slice.json'
LAYOUT=[('frame','frame',128,128,45),('lid-L','lid',68.35,68.35,135),
        ('lid-R','lid',187.65,187.65,315)]
pack=k.pack


def build():
    assert __debug__ and pack.engine()==k.load(K28/'slicing.json')['engine']
    P.mkdir()
    pack.NAME=NAME
    pack.LAYOUT=LAYOUT
    pack.D=D
    stock=parts()
    for key in ('frame','lid'):
        pack.STOCK[key]=stock[key]
    with tempfile.TemporaryDirectory(dir=D) as t:
        folder=Path(t)
        stage=folder/'draft.3mf'
        pack.compose(stage,folder)
        with ZipFile(stage) as a, ZipFile(PROJECT,'x',ZIP_DEFLATED) as b:
            for n in a.namelist():
                raw=a.read(n)
                if n in (pack.XML,pack.META):
                    raw=raw.replace(b'K25 ',b'K30 ').replace(b'K11 assembly',NAME.encode())
                    raw=raw.replace(b'K11 ',b'K30 ').replace(b' DS10 review HOLD',b' K30 fit')
                if n==pack.CONF:
                    settings=json.loads(raw)
                    settings['infill_direction']='22.5'
                    settings['different_settings_to_system'][0]+=';infill_direction'
                    raw=json.dumps(settings).encode()
                if n==pack.META:
                    raw=raw.replace(b'key="brim_type" value="outer_only"',b'key="brim_type" value="no_brim"')
                b.writestr(n,raw)
            b.writestr(PROFILE,height_profile())
        report=pack.slice_project(PROJECT,folder,JOB)
        k.save(RECORD,report)
        assert report['return_code']==0
        plate,=report['sliced_plates']
        print(plate['warning_message'],plate['filaments'][0]['total_used_g'],plate['total_predication'])
    with ZipFile(JOB) as z:
        (P/'top.png').write_bytes(z.read('Metadata/top_1.png'))


if __name__=='__main__':
    build()
