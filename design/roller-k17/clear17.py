"""Probe the height envelope for a continuous inverted lid against legacy tray and both hands."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k16'))
from flat16 import *
from fit15 import Proof
from paths_retry import surrounding
K16=HERE
D=Path(__file__).resolve().parent
BASE=load(K16/'review/views.json')
def survey():
    file=D/'envelope.json'
    assert not file.exists() and runtime_receipt()==BASE['runtime']
    r=dict(files=BASE['files'],groups=[],runtime=BASE['runtime'],source=ref(Path(__file__)))
    with NativeCadClient(timeout_seconds=120) as c:
        g=Proof(c,r,'Crown or stem over-run','cap')
        a=g.a
        raw=next(raw for k,raw in surrounding()if k=='tray')
        tray=import_part(g.q,'tray',raw)
        g.positive('tray',tray)
        for lo,hi in [(10,27),(27,43),(43,61),(61,75),(75,80.6),(80.6,128)]:
            for s in [1,-1]:
                for x in [30,10]:
                    name=str((lo,s,x))
                    vol=a.box(name,[-x,lo if s>0 else -hi,148],[2*x,hi-lo,6.6])
                    g.check(name,vol,tray)
                    row=g.d['native_boolean_ledger'][-1]['result_metrics']
                    print(name,row['bbox_min'],row['bbox_max'],flush=True)
        g.preserved()
        save(file,r)
if __name__=='__main__':survey()
