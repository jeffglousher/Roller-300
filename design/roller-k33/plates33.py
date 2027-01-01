"""Editable two-plate PETG coupon. Slice only in Bambu Studio's offline CLI."""
from coupon33 import D,G,k,h,source
from plate30 import LAYOUT,PROFILE,height_profile,pack
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
import json
import tempfile
import sys

P=D/'plates'
PROJECT=P/'Roller-K33-Prepare.3mf'
SHELF=P/'K33-Shelf-only.3mf'
NAME='Roller K33 twin drive'
XML,META,CONF,CORE=pack.XML,pack.META,pack.CONF,pack.CORE
FIRST=LAYOUT+[
    ('nut-L','nut',25,117,0),('nut-R','nut',231,139,180),
    ('pin-L','key',132,11,0),('pin-R','key',124,245,180),
    ('release-fork','tool',126,31,0)]
SECOND=[
    ('wheel-L','bare-128',69,69,0),('wheel-R','bare-128',187,187,0),
    ('receiver-shelf','shelf',55,192,0)]
for side,x in [('L',163),('R',222)]:
    SECOND.extend([('hub-'+side,'receiver',x,32,0),('spacer-'+side,'inner',x,90,0),
                   ('adapter-'+side,'donor-servo-adapter',x,90,0)])
EXTRA=[('receiver-shelf','shelf',128,128,0)]


def stock():
    g=k.load(G/'build.json')
    assert g['script']==source()
    pack.STOCK.update(h.parts())
    pack.STOCK['shelf']=g['part']
    pack.STOCK['bare-128']=k.load(D.parent/'roller-k26/wheel/wheel.json')['part']
    return pack.STOCK


def single(dst,layout,name):
    tmp=dst.parent/dst.stem
    tmp.mkdir()
    pack.D=D
    pack.LAYOUT=layout
    pack.NAME=name
    stage=tmp/'draft.3mf'
    pack.compose(stage,tmp)
    with ZipFile(stage) as a,ZipFile(dst,'x',ZIP_DEFLATED) as z:
        for n in a.namelist():
            raw=a.read(n)
            if n in (META,XML):
                raw=raw.replace(b'K25 ',b'K33 ').replace(b' DS10 review HOLD',b' K33 bench')
            if n==META and layout==FIRST:
                raw=raw.replace(b'key="brim_type" value="outer_only"',b'key="brim_type" value="no_brim"')
            if n==CONF:
                cfg=json.loads(raw)
                cfg['infill_direction']='22.5'
                cfg['different_settings_to_system'][0]+=';infill_direction'
                raw=json.dumps(cfg).encode()
            z.writestr(n,raw)
        if layout==FIRST:
            z.writestr(PROFILE,height_profile())


def build():
    import plates26
    stock()
    P.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=D)as t:
        tmp=type(D)(t)
        left,right=tmp/'first.3mf',tmp/'second.3mf'
        single(left,FIRST,'K33 Housing and locks')
        single(right,SECOND,'K33 Wheels hubs and shelf')
        single(tmp/SHELF.name,EXTRA,'K33 Shelf only')
        plates26.NAME,plates26.DRIVE=NAME,FIRST
        plates26.both(PROJECT,left,right)
        (tmp/SHELF.name).rename(SHELF)


def slice_to(src,out):
    out.mkdir()
    with tempfile.TemporaryDirectory(dir=D)as t:
        dst=out/'preview.gcode.3mf'
        result=pack.slice_project(src,type(D)(t),dst)
        k.save(out/'slice.json',result)
        assert result['return_code']==0
        with ZipFile(dst)as z:
            for i,p in enumerate(result['sliced_plates'],1):
                data=json.loads(z.read(f'Metadata/plate_{i}.json'))
                print(i,p['warning_message'],p['filaments'][0]['total_used_g'],p['total_predication'],
                      data['bbox_all'],len(data['bbox_objects']),flush=True)
                (out/f'top-{i}.png').write_bytes(z.read(f'Metadata/top_{i}.png'))


if __name__=='__main__':
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    for job in sys.argv[1:]:
        if job=='build':
            build()
        elif job=='slice':
            slice_to(PROJECT,P/'both')
        elif job=='extra':
            slice_to(SHELF,P/'shelf')
        else:
            raise ValueError(job)
