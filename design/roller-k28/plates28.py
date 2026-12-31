"""Offline X2D fit plates. No device or printer control."""
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
from parts28 import k, parts, D, sys, json
import flex24
import plates26

P=D/'plates'
pack=k.pack
RIGID=[v for v in plates26.DRIVE if v[1] in ('frame','lid')]
FLEX=flex24.PLAN
JOBS={'PETG':'K28-Holder','TPU':'K28-Inserts'}


def compose(key, folder, dest):
    stock=parts()
    maker=pack.print11
    stage=folder/'draft.3mf'
    if key=='PETG':
        pack.NAME=dest.stem
        pack.LAYOUT=RIGID
        pack.D=D
        for name in ('frame','lid'):
            pack.STOCK[name]=stock[name]
        pack.compose(stage,folder)
    else:
        maker.D=D
        maker.JOBS={dest.stem:FLEX}
        maker.SLOTS={n:4 for n,x,y in FLEX}
        maker.stock=lambda:{n:stock[n[:-2]] for n,x,y in FLEX}
        loose=folder/'items.3mf'
        maker.make(loose,FLEX,folder)
        flex24.flex13.modify(loose,stage,flex24.flex13.profile(2,35))
    with ZipFile(stage) as a, ZipFile(dest,'x',ZIP_DEFLATED) as b:
        for n in a.namelist():
            raw=a.read(n)
            if n in (pack.XML,pack.META):
                raw=raw.replace(b'K25 ',b'K28 ').replace(b'K11 assembly',dest.stem.encode())
                raw=raw.replace(b'K11 ',b'K28 ').replace(b' DS10 review HOLD',b' K28 fit')
            if n==pack.META and key=='TPU':
                cfg=ET.fromstring(raw)
                for obj in cfg.findall('object'):
                    if obj.find("metadata[@key='name']").get('value').startswith('K28 liner-'):
                        obj.insert(0,ET.Element('metadata',key='sparse_infill_density',value='45%'))
                raw=ET.tostring(cfg,encoding='utf-8',xml_declaration=True)
            b.writestr(n,raw)


def make(key):
    assert __debug__ and pack.engine()==k.load(k.D/'slicing.json')['engine']
    P.mkdir(exist_ok=True)
    dest=P/(JOBS[key]+'.3mf')
    out=P/(JOBS[key]+'.gcode.3mf')
    info=P/(key+'.json')
    assert not any(p.exists() for p in (dest,out,info))
    with tempfile.TemporaryDirectory(dir=D) as t:
        folder=Path(t)
        compose(key,folder,dest)
        result=pack.slice_project(dest,folder,out)
        k.save(info,result)
        assert result['return_code']==0
        plate,=result['sliced_plates']
        print(key,plate['warning_message'],plate['filaments'][0]['total_used_g'],plate['total_predication'],flush=True)
    with ZipFile(out) as z:
        (P/(key+'.png')).write_bytes(z.read('Metadata/top_1.png'))


if __name__=='__main__':
    for key in sys.argv[1:]:
        make(key)
