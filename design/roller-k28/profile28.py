"""Keep K28 rail steps on a layer boundary without slowing down the whole bed."""
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED
from audit28 import *

PROFILE='Metadata/layer_heights_profile.txt'
TARGET='K28-Fit'
SOURCE=P/'K28-Holder.3mf'
PROJECT=P/(TARGET+'.3mf')
JOB=P/(TARGET+'.gcode.3mf')
RECORD=P/'Fit.json'


def height_profile():
    # Bambu Studio indexes objects by build order here, starting at 1.
    return '\n'.join(f'object_id={i}|0;0.2;20.39;0.2;20.4;0.1;20.79;0.1;20.8;0.2;{height};0.2'
                     for i,height in enumerate((51.2,31,31),1)).encode()


def build():
    assert __debug__ and pack.engine()==k.load(D/'slicing.json')['engine']
    assert not any(f.exists() for f in (PROJECT,JOB,RECORD))
    k.read(k.load(D/'slicing.json')['PETG']['files'][0])
    with ZipFile(SOURCE)as a,ZipFile(PROJECT,'x',ZIP_DEFLATED)as b:
        assert PROFILE not in a.namelist()
        for n in a.namelist():
            raw=a.read(n)
            if n in (pack.XML,pack.META):
                raw=raw.replace(b'K28-Holder',TARGET.encode())
            b.writestr(n,raw)
        b.writestr(PROFILE,height_profile())
    with tempfile.TemporaryDirectory(dir=D)as t:
        report=pack.slice_project(PROJECT,Path(t),JOB)
        k.save(RECORD,report)
        assert report['return_code']==0
        plate,=report['sliced_plates']
        print(plate['warning_message'],plate['filaments'][0]['total_used_g'],plate['total_predication'])


if __name__=='__main__':
    build()
