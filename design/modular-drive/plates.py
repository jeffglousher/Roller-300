"""Offline virtual plates only. Support is disabled in settings and checked in emitted material."""
from common import *
import tempfile, orientation_review as slicer

def retained():
    rows={}
    for group,names,base in [(load(PROOF)['print_parts'],['donor-servo-adapter','inboard-bearing-cap'],BASE.parent),
            (load(REVIEW/'cup/trial.json')['exports'],['short-inner','short-outer'],REVIEW/'cup')]:
        for k in names:
            v=group[k]
            rows[k]=dict(pose='outboard down' if k=='donor-servo-adapter' else 'inboard down')
            for suffix in ['stl','step']:
                target=ref(base/v[suffix]['file'].replace(chr(92),'/'))
                assert target['sha256']==v[suffix]['sha256']
                rows[k][suffix]=target
    return rows

def parts(groups):
    rows={}
    for name in groups:
        if name=='retained':
            rows.update(retained())
        else:
            data=load(HERE/name/'build.json')
            assert data['status']=='replayed'
            rows.update(data['parts'])
    return rows

def main(dest,groups):
    assert __debug__ and not dest.exists()
    slicer.WORK=HERE
    r=dict(release=False,script=ref(Path(__file__)),plates={})
    save(dest,r)
    for name,row in parts(groups).items():
        with tempfile.TemporaryDirectory(dir=HERE,prefix='plate-') as t:
            data=slicer.slice_one(name,read(row['stl']),row['pose'],Path(t),all_wall=True)
            r['plates'][name]=data
            save(dest,r)
            print(name,data['status'],str(data.get('toolpaths',{}).get('flagged_layers'))[:130],flush=True)

if __name__=='__main__':
    main(HERE/sys.argv[1],sys.argv[2:])
