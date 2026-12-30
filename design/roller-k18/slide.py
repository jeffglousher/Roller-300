"""Can the drive and lid start together outboard? Wheel removed."""
from scout import *
def run():
    file=D/'slide.json'
    assert __debug__ and not file.exists() and runtime_receipt()==BASE['runtime']
    r=dict(files=BASE['files'],groups=[],runtime=BASE['runtime'],source=ref(Path(__file__)),base=ref(K17/'final/views.json'))
    with NativeCadClient(timeout_seconds=160) as c:
        g=Proof(c,r,'Unfastened drive shifted with cap','frame-coupon servo donor receiver bearing1 bearing2 cap')
        for delta in [5,2,1]:
            for k in ['servo','receiver','donor','cap','bearing1','bearing2']:
                g.check(k+' '+str(delta),g.transform(k,y=delta),'frame-coupon')
        g.preserved()
        save(file,r)
if __name__=='__main__':run()
