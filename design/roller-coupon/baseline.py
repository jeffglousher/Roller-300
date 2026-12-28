"""Hold the sparse profile constant when comparing the P1 and M5 cutaways."""
from slices import *

def run_old():
    out=C/'p1-matched.json'
    assert __debug__ and not out.exists()
    d=receipt(__file__)|dict(plates={},slices=ref(C/'slices.py'),engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    existing=load(C/'drive/plates.json')['plates']
    for k,v in load(BENCH/'register.json')['printed'].items():
        if k in existing and parts()[k]['stl']==v['stl'] and parts()[k]['pose']==v['pose']:
            p=existing[k]
        else:
            p=slice_one(k,v,4,None)
        print(k,p['estimate_g'],flush=True)
        d['plates'][k]=p
    finish(d)
    d['status']='sliced'
    print('P1 matched',sum(p['estimate_g'] for p in d['plates'].values()))
    save(out,d)
if __name__=='__main__':run_old()
