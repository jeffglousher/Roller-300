"""K15, direct drive in mm. Full base, one removable saddle cap."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k14'))
import k14
from k14 import *
K14=k14.D
D=Path(__file__).resolve().parent
BASE=load(K14/'review/views.json')
BUILD=('holder',)
OLD=('keeper-in','keeper-out')

def changes():
    info=load(D/'holder/build.json')
    assert info['status']=='replayed' and info['runtime']==BASE['runtime']
    return info['parts']

def parts():return {k:v for k,v in k14.parts().items()if k not in OLD}|changes()

def selected():
    return {k:v for k,v in k14.selected().items()if k not in (*OLD,'liner')}|{k:p['step']for k,p in changes().items()}

def mount(a,export,r):
    v=BASE['files']['frame']
    read(v)
    r['inputs'].append(v)
    frame=a.import_ref('K14 chassis',ROOT/v['path'])
    # Retain the actual center channel, ear, servo mount, strap and cable interface.
    a.combine(frame,a.box('Servo station',[-50,-42,49],[100,84,125]),'intersect')
    base=a.box('Solid lower cradle',[-41.5,LOW,54],[83,HIGH-LOW,69])
    a.bore(base,'Through seat',SEAT,78,129)
    for x,y in BOLTS:
        label='M4 '+str((x,y))
        a.zhole(base,label+' bore',4.5,x,y,111,124)
        slot=nut(a,label,x,y,118.4,7.4,3.8)
        a.combine(slot,a.box(label+' side entry',[x if x>0 else x-10,y-3.7,114.6],[10,7.4,3.8]))
        a.combine(base,slot,'cut')
    # Flat common bed. A single shallow axial abutment replaces the tall fork.
    a.combine(base,a.box('Continuous plinth',[-19.7,42,54],[39.4,LOW-42,39]))
    a.combine(base,a.box('Parking face',[-19.7,48.5,93],[39.4,8.4,13.7]))
    a.combine(frame,rotate(a.c,a,base))
    a.combine(frame,base)
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Center plane',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

    # Print with the outside crown flat on the bed. Open U, no overhead seat roof.
    cap=a.box('One piece keeper',[-41.5,LOW,123],[83,HIGH-LOW,34])
    a.bore(cap,'Axial lips',END,78,129)
    a.bore(cap,'Matched 6907 seat',SEAT,83,124.30)
    ids=[i for s in [-1,1]for i in edges(a,cap,lambda x,y,z:abs(x-s*41.5)<1e-4 and abs(z-34)<1e-4)]
    assert len(ids)==2
    a.call('solid_chamfer',dict(body_id=cap,edge_ids=ids,distance=12,tangent_chain=False))
    for x,y in BOLTS:
        label='Top '+str((x,y))
        a.combine(cap,a.box(label+' open well',[29.7 if x>0 else -43,y-5.3,132.8],[13.3,10.6,26]),'cut')
        a.zhole(cap,label+' shank',4.5,x,y,122,134)
    export('cap',cap,'assembly Z up')

if __name__=='__main__':
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1]=='holder'
    author(D/'holder',mount)
