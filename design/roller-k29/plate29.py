"""Offline Bambu project. One K28 frame plus two K29 lids, variable clamp layers."""
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from lid29 import k, D, K28, parts, Path
from profile28 import PROFILE, height_profile

P=D/'plates'
NAME='K29-Matched'
PROJECT=P/(NAME+'.3mf')
JOB=P/(NAME+'.gcode.3mf')
RECORD=P/'slice.json'
LAYOUT=[('frame','frame',128,128,45),('lid-L','lid',68.7,68.7,135),
        ('lid-R','lid',187.3,187.3,315)]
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
                    raw=raw.replace(b'K25 ',b'K29 ').replace(b'K11 assembly',NAME.encode())
                    raw=raw.replace(b'K11 ',b'K29 ').replace(b' DS10 review HOLD',b' K29 fit')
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
