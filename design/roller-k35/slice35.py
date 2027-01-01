"""Measure alternate coupon settings with the offline X2D engine. No device calls."""
from parts35 import *
from plate34 import pack, LAYOUT, PROFILE, height_profile
import audit30 as u
import tempfile
import re
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

A=D/'plate'
PROJECT=A/'K35-Light.3mf'
CONTROL=k.load(base.D/'plate/audit.json')
# Small reversible variants. Keep the full housing contact height profile.
OPTIONS={'geometry':{},'lean':dict(top_shell_layers='3',top_shell_thickness='0.6',bottom_shell_layers='2'),
         'fast':dict(top_shell_layers='3',top_shell_thickness='0.6',bottom_shell_layers='2',
                     sparse_infill_density='4%',sparse_infill_pattern='grid'),
         'grid':dict(top_shell_layers='3',top_shell_thickness='0.6',bottom_shell_layers='2',
                     sparse_infill_pattern='grid')}
OPTIONS['three']=OPTIONS['fast']|dict(sparse_infill_density='3%')
OPTIONS['mid']=OPTIONS['fast']|dict(sparse_infill_density='3.5%')


def project(dst,parts,changed,folder):
    pack.NAME='K35 Coupon only'
    pack.D=D
    pack.LAYOUT=LAYOUT
    pack.STOCK.update(parts)
    draft=folder/'draft.3mf'
    pack.compose(draft,folder)
    with ZipFile(draft)as z, ZipFile(dst,'x',ZIP_DEFLATED)as out:
        for n in z.namelist():
            raw=z.read(n)
            if n in (pack.XML,pack.META):
                raw=raw.replace(b'K25 ',b'K35 ').replace(b' DS10 review HOLD',b' K35 coupon')
                raw=raw.replace(b'key="brim_type" value="outer_only"',b'key="brim_type" value="no_brim"')
                raw=raw.replace(b'key="brim_width" value="2"',b'key="brim_width" value="0"')
            if n==pack.CONF:
                cfg=json.loads(raw)
                overrides=dict(infill_direction='22.5',**changed)
                cfg.update(overrides)
                cfg['different_settings_to_system'][0]+=';'+';'.join(sorted(overrides))
                raw=json.dumps(cfg).encode()
            out.writestr(n,raw)
        out.writestr(PROFILE,height_profile())


def stats(job,report):
    assert report['return_code']==0
    plate,=report['sliced_plates']
    with ZipFile(job)as z:
        info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
        assert not info.findall('warning') and meta['support_used']==meta['outside']=='false'
        assert not plate['warning_message'] and all(o.get('skipped')=='false'for o in info.findall('object'))
        code=z.read('Metadata/plate_1.gcode')
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
        paths=u.blocks(code)
        bridges={name:u.paths25.bridges(list(blocks.values()))for name,blocks in paths.items()}
        peaks={name:max((a['max_interval_mm']for a in rows),default=0)for name,rows in bridges.items()}
        cfg=json.loads(z.read(pack.CONF))
        mass=plate['filaments'][0]['total_used_g']
        return dict(seconds=int(meta['prediction']),grams=mass,usd=mass*float(cfg['filament_cost'][0])/1000,
                    peak_mm=peaks,code=k.sha(code),sparse=cfg['sparse_infill_density'],pattern=cfg['sparse_infill_pattern'],
                    top=cfg['top_shell_layers'],bottom=cfg['bottom_shell_layers'])


def trial(name):
    assert __debug__ and pack.engine()==CONTROL['engine']
    dest=D/'trials'
    dest.mkdir(exist_ok=True)
    receipt=dest/(name+'.json')
    assert not receipt.exists()
    parts=stock()
    r=dict(options=OPTIONS[name],engine=pack.engine(),parts={q:t['stl']for q,t in parts.items()})
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        folder=Path(tmp)
        src,job=folder/'candidate.3mf',folder/'trial.gcode.3mf'
        project(src,parts,OPTIONS[name],folder)
        report=pack.slice_project(src,folder,job)
        r['stats']=stats(job,report)
        print(name,r['stats'],flush=True)
    k.save(receipt,r)


if __name__=='__main__':
    for arg in sys.argv[1:]:
        trial(arg)
