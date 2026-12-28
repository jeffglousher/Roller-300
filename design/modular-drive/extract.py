"""Export installed transforms for the actual assembly references, not unplaced definitions."""
from common import *

def extract(dest):
    assert __debug__ and digest(CUP)==CUP_HASH
    dest.mkdir()
    r=dict(release=False,source=ref(CUP),runtime=runtime_receipt(),parts={})
    with NativeCadClient(timeout_seconds=120) as c:
        doc=replay(c,CUP)
        assert doc['views'][5]['visible_body_ids']==[1,10,34,38,52,54,62,63,64,65,68,70,72,74,76,78]
        a=Maker(c)
        q=Audit(c,r)
        m=q.metrics()
        for name,b in dict(donor=1,servo=52,opposite=53,cap=34,inner=62,outer=63,bearing1=38,bearing2=64).items():
            row=a.output(dest,name,b)
            r['parts'][name]=row|dict(bbox=[m[b]['bbox_min'],m[b]['bbox_max']])
            print(name,r['parts'][name]['bbox'])
    assert digest(CUP)==CUP_HASH
    save(dest/'installed.json',r)
if __name__=='__main__':extract(HERE/sys.argv[1])
