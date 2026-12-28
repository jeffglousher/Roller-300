from study import *
from trial_slices import slice_at_count

def measure(folder):
    builds=load(folder/'build.json')
    assert builds['status']=='replayed'
    path=folder/'plastic.json'
    assert not path.exists()
    r=dict(script=ref(Path(__file__)),model=builds['model'],plates={},released=False)
    for k,n in [('receiver',30),('spine',90),('receiver',5),('spine',5)]:
        v=builds['parts'][k]
        with tempfile.TemporaryDirectory(dir=WORK,prefix='private-')as t:
            slicer.WORK=Path(t)
            row=slice_at_count(k,read(v['stl']),v['pose'],n,Path(t))
            row.pop('preview')
            r['plates'][k+str(n)]=row
            save(path,r)
            print(k,n,row['estimate_g'],str(row['toolpaths']['flagged_layers'])[:200],flush=True)

if __name__=='__main__':measure(WORK/sys.argv[1])
