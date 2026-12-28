"""Mechanical follow-up to the preserved M2. Installed software only."""
from pathlib import Path
import sys
WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/'modular-drive'))
from common import *
from check import catalog
from plates import slicer
import tempfile
from slice_review import PLANS

def stamp():
    return dict(runtime=runtime_receipt(),m2=ref(HERE/'M2/Roller-300-M2.limo'),
                code=ref(Path(__file__)),source=sources(),release=False)

def plate(name,data,pose,solid=True):
    with tempfile.TemporaryDirectory(dir=WORK,prefix='private-')as t:
        slicer.WORK=Path(t)
        row=slicer.slice_one(name,data,pose,Path(t),all_wall=solid)
        assert row['status']=='zero-support slice' and row['toolpaths']['support_xy_moves']==0
        assert not row['warnings'] and row['geometry']['passed']
        row.pop('preview')
        return row

def compare(path):
    assert not path.exists() and __debug__
    old=REVIEW.parent/'DS11-support-free-inline-2026-12-05/DS10-zero-support-orientations.json'
    d=load(old)
    assert d['run_complete'] and digest(slicer.INSTALL/'bambu-studio.exe')==d['slicer_exe_sha256']
    assert digest(slicer.INSTALL/'BambuStudio.dll')==d['slicer_engine_sha256']
    src=REVIEW.parent/'DS10-review-2026-12-05/slicer-review.json'
    reg=HERE/'print-register.json'
    r=stamp()|dict(inputs=[ref(f) for f in (old,src,reg)],baseline={},current={},done=False)
    for item in load(src)['rows']:
        k=item['role']
        raw=payload(item['source'])
        row,=[v for v in d['results'] if v['role']==k and v['orientation']==PLANS[k][0]]
        assert row['source_sha256']==sha(raw) and row['status']=='zero-support slice'
        assert row['toolpaths']['support_xy_moves']==0 and row['geometry']['passed']
        r['baseline'][k]=dict(g=row['estimate_g'],pose=row['orientation'],sha256=sha(raw))
    assert len(r['baseline'])==19
    save(path,r)
    for name,v in load(reg).items():
        template=next(row for row in d['results']if row['role']==('tread' if name=='tread' else 'wheel-core'))
        row=plate(name,read(v['stl']),v['pose'],False)
        assert row['profile_bindings']==template['profile_bindings'] and row['process']==template['process']
        r['current'][name]=row
        print(name,row['estimate_g'],list(row['toolpaths']['flagged_layers']),flush=True)
        save(path,r)
    r['done']=True
    save(path,r)
if __name__=='__main__':compare(WORK/sys.argv[1])
