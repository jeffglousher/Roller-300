"""Measure usable central strip for a single pitched bed face."""
from clear17 import *
def probe():
    dest=D/'slope.json'
    assert __debug__ and not dest.exists() and BASE['runtime']==runtime_receipt()
    r=dict(groups=[],files=BASE['files'],runtime=BASE['runtime'],source=ref(Path(__file__)))
    with NativeCadClient(timeout_seconds=120)as c:
        g=Proof(c,r,'Central strip limits','cap')
        raw=next(raw for k,raw in surrounding()if k=='tray')
        tray=import_part(g.q,'tray',raw)
        g.positive('tray',tray)
        for w in (24,18,14,9,6):
            for s in [1,-1]:
                label=str((w,s))
                v=g.a.box('Strip '+label,[-w,58 if s>0 else -82,149],[w*2,24,8])
                g.check(label,v,tray)
                p=g.d['native_boolean_ledger'][-1]['result_metrics']
                print(label,p['bbox_min'],p['bbox_max'],flush=True)
        g.preserved()
        save(dest,r)
if __name__=='__main__':probe()
