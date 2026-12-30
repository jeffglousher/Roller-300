"""Verify the liner override against a matched 35/35 percent control and inspect paths."""
from k14 import *
import paths_tpu as tp
from slice14 import JOBS,ZipFile,ZIP_DEFLATED,ams,META,tempfile
import xml.etree.ElementTree as ET
KEY='02-TPU-gyroid'
CONTROL=D/'control'
OBJECTS=JOBS[KEY]
def control():
    CONTROL.mkdir()
    src=D/'plates'/(KEY+'.3mf')
    project=CONTROL/'comparison-only.3mf'
    tag=b'<metadata key="sparse_infill_density" value="45%" />'
    with ZipFile(src)as a,ZipFile(project,'x',ZIP_DEFLATED)as b:
        for n in a.namelist():
            raw=a.read(n)
            if n==META:
                assert raw.count(tag)==1
                raw=raw.replace(tag,b'')
            b.writestr(n,raw)
    with tempfile.TemporaryDirectory(dir=D)as t:
        result=ams.slice(project,Path(t),CONTROL/'comparison-only.gcode.3mf')
        assert result['return_code']==0 and not result['sliced_plates'][0]['warning_message']
        save(CONTROL/'result.json',result)

def audit():
    meta=load(D/'plates/verified.json')
    assert meta['exe']==ams.digest(ams.EXE) and meta['engine']==ams.digest(ams.EXE.parent/'BambuStudio.dll')
    inputs=[K13/'plates'/(KEY+'.gcode.3mf'),CONTROL/'comparison-only.gcode.3mf',D/'plates'/(KEY+'.gcode.3mf')]
    sources=[D/'plates'/(KEY+'.3mf'),CONTROL/'comparison-only.3mf']
    with ZipFile(sources[0])as a,ZipFile(sources[1])as b:
        assert a.namelist()==b.namelist()
        for name in a.namelist():
            assert a.read(name).replace(b'<metadata key="sparse_infill_density" value="45%" />',b'')==b.read(name)
    for path,over in zip(inputs,[None,None,'45%']):
        with ZipFile(path)as z:
            conf=json.loads(z.read('Metadata/project_settings.config'))
            assert conf['wall_loops']=='2' and conf['sparse_infill_density']==('15%' if path==inputs[0] else '35%')
            assert conf['sparse_infill_pattern']=='gyroid' and conf['enable_support']=='0'
            obj=[{m.get('key'):m.get('value')for m in ob.findall('metadata')}for ob in ET.fromstring(z.read(META)).findall('object')]
            assert {v['name'].split()[1]:v.get('sparse_infill_density')for v in obj}=={'cushion':None,'liner':over}
    base,uniform,new=[tp.collect(p,OBJECTS)for p in inputs]
    result=dict(files=[ref(p)for p in inputs+sources+[CONTROL/'result.json',Path(__file__),Path(tp.__file__)]],parts={})
    assert uniform['cushion']==new['cushion']
    for k,n in [('cushion',38),('liner',28)]:
        old,trial,actual=[tp.evidence(c[k])for c in (base,uniform,new)]
        assert actual['layers']==n and actual['sparse_layers']==list(range(4,n-2))
        assert not any('support' in name.lower()for name in actual['xy_extrusion_mm'])
        if k=='liner':
            assert actual['xy_extrusion_mm']['Sparse infill']>trial['xy_extrusion_mm']['Sparse infill']
            assert actual['model_E_mm']>trial['model_E_mm']
        else:
            assert actual['xy_extrusion_mm']['Sparse infill']>4*old['xy_extrusion_mm']['Sparse infill']
        # Mid-layer point with a disk clear of nominal bead outlines inside one flat.
        r=(8.725 if k=='cushion' else 13.725)
        layer=new[k][12]
        gap,center=max((tp.gap(layer,q),q) for s in (1,-1)for t in (1,-1)
            for j in range(30,56) for dr in (-.3,-.15,0,.15,.3)
            for q in [[s*(r+dr+j/10)/math.sqrt(2),t*(r+dr-j/10)/math.sqrt(2)]])
        assert gap>.15
        result['parts'][k]=dict(previous=old,uniform=trial,actual=actual,
                sample=dict(layer=13,xy_mm=center,clear_radius_mm=gap))
    return result,new

if __name__=='__main__':
    assert __debug__
    record=sys.argv[1:]==['--record']
    if record:control()
    result,_=audit()
    out=D/'tpu-paths.json'
    if record:
        assert not out.exists()
        save(out,result)
    assert load(out)==result
    for k,v in result['parts'].items():print(k,v['uniform']['model_E_mm'],v['actual']['model_E_mm'],v['sample'])
