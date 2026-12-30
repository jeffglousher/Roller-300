"""Width limits at the two outer edges of the drive."""
from clear17 import *
def main():
    path=D/'edges.json'
    assert not path.exists() and runtime_receipt()==BASE['runtime']
    r=dict(files=BASE['files'],groups=[],runtime=BASE['runtime'],source=ref(Path(__file__)))
    with NativeCadClient(timeout_seconds=120)as c:
        g=Proof(c,r,'Face width limits','cap')
        a=g.a
        raw=next(raw for k,raw in surrounding()if k=='tray')
        tray=import_part(g.q,'tray',raw)
        g.positive('tray',tray)
        for lo,hi in [(10,40),(40,55),(55,64),(64,75),(75,81)]:
            for s in [1,-1]:
                name=str((lo,s))
                vol=a.box(name,[-52,lo if s>0 else -hi,149],[104,hi-lo,6.6])
                g.check(name,vol,tray)
                row=g.d['native_boolean_ledger'][-1]['result_metrics']
                print(name,row['bbox_min'],row['bbox_max'],flush=True)
        g.preserved()
        save(path,r)
if __name__=='__main__':main()
