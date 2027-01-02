"""Offer the two bearing pieces alone for a short physical check before printing both housings."""
from drive39 import D, k, Path, h
import plate38 as base
import paths38
from plate30 import pack, ZipFile
from tempfile import TemporaryDirectory

DEST=D/'seat'
PROJECT=DEST/'K39-Seat.3mf'
TAG='Seat'


def configure():
    base.LAYOUT[TAG]=base.LAYOUT['sample'][:2]
    assert [role for _,role,*_ in base.LAYOUT[TAG]]==['bed','cover']


def build():
    configure()
    assert __debug__ and pack.engine()==k.load(h.D/'slicing.json')['engine']
    stock=base.materials()
    pack.D=D
    pack.NAME=PROJECT.stem
    pack.STOCK.update(stock)
    pack.LAYOUT=base.LAYOUT[TAG]
    DEST.mkdir()
    with TemporaryDirectory(dir=DEST)as t:
        tmp=Path(t)
        draft=tmp/'draft.3mf'
        pack.compose(draft,tmp)
        with ZipFile(draft)as source, ZipFile(PROJECT,'x',base.ZIP_DEFLATED)as dest:
            for n in source.namelist():
                raw=source.read(n)
                if n in (pack.XML,pack.META):
                    raw=raw.replace(b'K25 ',b'K39 ').replace(b'K11 ',b'K39 ').replace(b' DS10 review HOLD',b' K39 fit')
                if n==pack.CONF:
                    cfg=k.json.loads(raw)
                    cfg['infill_direction']='22.5'
                    cfg['different_settings_to_system'][0]+=';infill_direction'
                    raw=k.json.dumps(cfg).encode()
                dest.writestr(n,raw)
            dest.writestr(base.PROFILE,base.profile(TAG))
        job=tmp/'offline.gcode.3mf'
        report=pack.slice_project(PROJECT,tmp,job)
        record=DEST/'result.json'
        k.save(record,report)
        assert report['return_code']==0 and not report['sliced_plates'][0]['warning_message']
        receipt=base.audit(TAG,PROJECT,job,record)
        with ZipFile(job)as z:
            receipt['sections']=paths38.sections(TAG,z.read('Metadata/plate_1.gcode'))
            (DEST/'top.png').write_bytes(z.read('Metadata/top_1.png'))
        receipt.update(generator=k.ref(Path(__file__)),paths=k.ref(Path(paths38.__file__)),
                       cut=k.ref(base.C/'build.json'),preview=k.ref(DEST/'top.png'))
        k.save(DEST/'audit.json',receipt)
        print(receipt['seconds'],receipt['grams'],receipt['sections'])


if __name__=='__main__':
    build()
