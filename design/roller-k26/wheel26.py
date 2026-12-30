"""K26 unloaded rolling check. Keep the tested center, add a bare PETG rim."""
from pathlib import Path
import sys, math, json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k25'))
import packed25 as pack
from packed25 import old, ROOT, load, ref, read, save, STOCK, PREV, sha
from review24 import Maker, NativeCadClient, view, native, runtime_receipt, show
from scan24 import replay, candidates, crop, probe, topology_receipt
F=D/'review'
W=D/'wheel'
SOURCE=PREV['review']['model']
ACTIVE=sorted(set(old.active)-{35,52}|{53,54})
def open_model(c,d):
    out=c.call('cad_load_project_model',dict(model_json=json.dumps(d,separators=(',',':'))))
    assert not out['scene']['errors'] and len(out['document']['features'])==len(d['document']['history']['features'])
    return out
def paint(c,b):
    c.call('set_body_appearance',dict(body_id=b,color=dict(r=25,g=154,b=157,a=255),
        color_name='Bare wheel',material_name='PETG',filament_type='PETG',brand='Roller',
        filament_id=None,density_g_cm3=None,diameter_mm=1.75))
def wheel():
    assert runtime_receipt()==old.K['runtime']
    W.mkdir()
    source=STOCK['wheel-center']['installed']
    read(source)
    with NativeCadClient(timeout_seconds=240)as c:
        c.call('cad_new_project',{})
        a=Maker(c)
        b=a.import_step('K24 drive socket',ROOT/source['path'])
        a.combine(b,a.ring('128 mm plain rim',128,46,130,140.3))
        tool=a.ring('Six 26 mm windows',26,0,129,142,(0,167))
        a.repeats(b,tool,6)
        assert a.ids=={b}
        paint(c,b)
        view(c,'01 Bare wheel',[b],[-150,220,219],[0,132,123])
        view(c,'02 Inboard shoulder',[b],[78,-93,209],[0,132,123])
        c.call('recall_named_view',dict(name='01 Bare wheel'))
        path=W/'Bare-128.limo'
        doc=json.loads(a.save(path))
        part=a.output(W,'bare-128',b,'outboard down')
        poses=a.bodies()
        print(poses,flush=True)
    with NativeCadClient(timeout_seconds=240)as c:
        open_model(c,native(ref(path)))
        result=json.loads(c.call('cad_project_model',{})['value'])
        assert doc['views']==result['views'] and doc['body_features']==result['body_features']
        assert Maker(c).bodies()==poses
    save(W/'wheel.json',dict(source=source,prior=SOURCE,script=ref(Path(__file__)),runtime=runtime_receipt(),
            model=ref(path),features=len(doc['document']['history']['features']),poses=poses,part=part))
if __name__=='__main__':wheel()
