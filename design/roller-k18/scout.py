"""K17 limit tests on installed parts, controls and chassis-surrounding gauges."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k17'))
from assembly17 import *
K17=D
D=Path(__file__).resolve().parent
BASE=load(K17/'final/views.json')
def scout():
    file=D/'scout.json'
    assert __debug__ and not file.exists() and runtime_receipt()==BASE['runtime']
    r=dict(files=BASE['files'],groups=[],runtime=BASE['runtime'],source=ref(Path(__file__)),base=ref(K17/'final/views.json'))
    with NativeCadClient(timeout_seconds=195) as c:
        g=Proof(c,r,'Slide limits on K17','cap frame-coupon bearing1 bearing2 servo wheel-center receiver')
        for delta in (0.5,-0.5,4,-4):
            b=g.transform('cap',y=delta)
            for k in ['bearing1','bearing2','servo','wheel-center','receiver','frame-coupon']:
                g.check('y '+str(delta)+' '+k,b,k,not ((delta>0 and k=='bearing1')or(delta<0 and k=='bearing2')))
        for dx in (-0.5,0.5):
            for k in ['bearing1','bearing2']:g.check('x '+str(dx)+' '+k,g.transform('cap',x=dx),k,False,ctrl=True)
        g.preserved()
        save(file,r)
        g=Proof(c,r,'Bound a local bearing roof up to 154, and alternatives','cap')
        a=g.a
        local=a.box('Full roof',[-41.5,80.6,148],[83,46.9,6])
        stem=a.box('Raised bridge',[-13,12,148],[26,68.6,6])
        g.positive('roof',local)
        g.positive('stem',stem)
        for k,raw in surrounding():
            p=import_part(g.q,k,raw)
            g.positive(k,p)
            for side in ('L','R'):
                for name,obj in [('bearing',local),('motor',stem)]:
                    g.check(k+' '+side+' '+name,obj if side=='L'else g.transform(obj,flip=True),p,not (k=='tray' and name=='motor'))
        g.preserved()
        save(file,r)
    for g in r['groups']:
        for v in g['native_boolean_ledger']:
            if not v['empty_native_topology'] and not v['label'].startswith('positive'):
                print(v['label'],v['result_metrics']['bbox_min'],v['result_metrics']['bbox_max'])
if __name__=='__main__':scout()
