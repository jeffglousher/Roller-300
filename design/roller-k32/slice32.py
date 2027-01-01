"""Offline matched S05 plate. No printer connection. Preserve the editable project only."""
import tempfile
import zipfile
import re
from xml.etree import ElementTree as ET
from carrier32 import *
from slice31 import SLICER,pack


def build():
    assert __debug__
    build=k.load(DATA/'build.json')
    assert build['sources']==sources()
    old=k.load(S/'slices.json')
    template=old['template']
    k.read(template)
    assert pack.engine()==k.load(h.D/'slicing.json')['engine'] and old['engine']==pack.engine()['engine']
    project=DATA/'K32-Carrier.3mf'
    source=build['part']['stl']
    k.read(source)
    settings=zipfile.ZipFile(k.ROOT/template['path']).read(pack.CONF)
    cfg=json.loads(settings)
    assert {n:cfg[n]for n in old['profile']}==old['profile']
    assert cfg['enable_support']=='0' and cfg['sparse_infill_pattern']=='gyroid'
    with tempfile.TemporaryDirectory(dir=DATA) as folder:
        t=Path(folder)
        draft,_,_,bounds=SLICER.create_project(k.ROOT/source['path'],t,'K32 Carrier','assembly Z down',False)
        with zipfile.ZipFile(draft) as a,zipfile.ZipFile(project,'x',zipfile.ZIP_DEFLATED) as b:
            for n in a.namelist():
                assert not n.endswith('.gcode')
                raw=a.read(n)
                if n==pack.CONF:
                    raw=settings
                if n in (pack.XML,pack.META):
                    raw=raw.replace(b' DS10 review HOLD',b' K32 inert fit')
                b.writestr(n,raw)
        job=t/'test.gcode.3mf'
        rec=pack.slice_project(project,t,job)
        k.save(DATA/'result.json',rec)
        assert rec['return_code']==0
        pl,=rec['sliced_plates']
        assert not pl['warning_message'] and len(pl['objects'])==1
        with zipfile.ZipFile(job) as z:
            data=z.read('Metadata/plate_1.gcode')
            assert not re.search(rb'^; FEATURE: (Support|Prime tower)',data,re.M)
            info,=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
            meta={m.get('key'):m.get('value')for m in info.findall('metadata')}
            assert meta['outside']==meta['support_used']=='false' and not info.findall('warning')
        geometry=SLICER.verify_sliced_geometry(project,job)
        placed,=SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes'](project)
        tris=SLICER.create_project.__globals__['read_stl'](k.ROOT/source['path'])
        delta=max(abs(m+u-n)for g,l in zip(tris,placed,strict=True)for p,q in zip(g,l,strict=True)
                  for m,u,n in zip(p,[169,128,-30],q,strict=True))
        assert delta<.0001 and geometry['passed']
        out=dict(project=k.ref(project),source=source,script=k.ref(Path(__file__)),engine=pack.engine(),
                 result=k.ref(DATA/'result.json'),template=template,geometry=geometry,placement_error=delta,
                 support_paths=False,profile=old['profile'],gcode_sha256=k.sha(data),
                 grams=sum(f['total_used_g']for f in pl['filaments']),seconds=pl['total_predication'])
        print(out['grams'],out['seconds'],bounds)
        k.save(DATA/'slice.json',out)


if __name__=='__main__':
    build()
