"""Roller K12, mm. Positive Y points toward the left wheel."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k11'))
import k11
from k11 import *
K11=k11.D
D=Path(__file__).resolve().parent
assert D.name=='roller-k12'
BASE11=load(K11/'release/review/views.json')
# Maintain wheel, servo, lock, service gap and bearing center distance.
# Move the pair 2 mm toward the wheel. Inner faces start at Y93 and Y114.
SEAT=55.20
END=50.40
LAND=39.6
LOW=89.8
HIGH=127.5
MID=(LOW+HIGH)/2
X=35.
FIRST=97.65
PITCH=22.
BOLTS=[(s*X,FIRST+dy)for dy in (0,PITCH)for s in (1,-1)]
BUILD=('shaft','mount')
def parts():
    items={}
    for k in BUILD:
        info=load(D/k/'build.json')
        assert info['status']=='replayed' and info['runtime']==BASE11['runtime']
        assert not set(items)&set(info['parts'])
        items.update(info['parts'])
    return items

def selected():
    return k11.selected()|{k:v['step'] for k,v in parts().items()}

def old(a,r,k):
    v=k11.selected()[k]
    assert v==BASE11['files'][k]
    read(v)
    r['inputs'].append(v)
    return a.import_ref('K11 '+k,ROOT/v['path'])

def shaft(a,export,r):
    # Extend the inboard shoulder only. No changes at the 24 x 3.2 thread.
    b=old(a,r,'receiver')
    a.combine(b,a.ring('Longer shoulder',41,0,88.5,93))
    a.combine(b,turn(a,'A ring relief',[(20.5,90.6),(21.5,90.6),(21.5,94),(19.8,94),(19.8,91.3)]),'cut')
    export('receiver',b,'inboard down')
    for k,y in [('bearing1',93),('bearing2',114)]:
        export(k,a.ring('6907 '+k,55,35,y,y+10),None)
    export('inner',a.ring('Inner race sleeve',LAND,35.30,103,114),'inboard down')
    b=old(a,r,'wheel')
    a.combine(b,turn(a,'B ring relief',[(19.8,123),(21.5,123),(21.5,126.4),(20.5,126.4),(19.8,125.7)]),'cut')
    export('wheel',b)
    center=shifted(a.c,a,b,[0,0,0])
    a.combine(center,a.ring('Center crop',50,0,123,145),'intersect')
    export('wheel-center',center)

def flip_cap(c,body,copy=True):
    c.call('solid_move_copy',dict(body_ids=[body],copy=copy,translation=dict(x=0,y=0,z=0),
           rotation=[0,0,1,0],pivot=dict(x=0,y=MID,z=123)))

def mount(a,export,r):
    # Keep the actual servo bed and stop rails. Both ends get the same cut.
    frame=old(a,r,'frame')
    a.combine(frame,a.box('Retained rails',[-55,-85,49],[110,170,125]),'intersect')
    base=a.box('Open cradle',[-41.5,LOW,54],[83,HIGH-LOW,69])
    a.bore(base,'Straight 6907 seat',SEAT,88,129)
    for x in (-19.7,8.7):
        a.combine(base,a.box('Continue rail '+str(x),[x,84,54],[11,7,14]))
    for x,y in BOLTS:
        label='Nut '+str((x,y))
        a.zhole(base,label+' bore',4.5,x,y,111,124)
        slot=nut(a,label,x,y,118.4,7.4,3.8)
        a.combine(slot,a.box(label+' side entry',[x if x>0 else x-10,y-3.7,114.6],[10,7.4,3.8]))
        a.combine(base,slot,'cut')
    a.combine(frame,rotate(a.c,a,base))
    a.combine(frame,base)
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Chassis center cut',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')
    # One common part. The end wall starts flat on the bed. No internal ledge in the saddle.
    cap=a.box('Cap flange',[-41.5,LOW,123],[83,15.7,9.8])
    arch=a.ring('Crown',68,0,LOW,105.5)
    a.combine(arch,a.box('Crown trim',[-29,89,123.2],[58,18,35]),'intersect')
    a.combine(cap,arch)
    a.bore(cap,'Rotating clearance',END,89,106)
    a.bore(cap,'Race seat',SEAT,93,106)
    for x in (-X,X):
        name='Upper '+str(x)
        a.zhole(cap,name,4.5,x,FIRST,122,134)
        roof=a.box(name+' roof',[x-2.25,FIRST-2.25,122],[4.5,4.5,13])
        a.c.call('solid_move_copy',dict(body_ids=[roof],copy=False,translation=dict(x=0,y=0,z=0),
            rotation=[0,0,math.sin(math.pi/8),math.cos(math.pi/8)],pivot=dict(x=x,y=FIRST,z=0)))
        a.combine(roof,a.box(name+' clip',[x-1.65,FIRST,121],[3.3,4,16]),'intersect')
        a.combine(cap,roof,'cut')
    export('keeper-in',cap,'inboard down')
    flip_cap(a.c,cap)
    export('keeper-out',a.added(),'outboard down')
    screw=old(a,r,'saddle')
    a.move(screw,[X-38,FIRST-95,0])
    export('saddle',screw,None)

if __name__=='__main__':
    assert runtime_receipt()==BASE11['runtime'] and len(sys.argv)==2
    name=sys.argv[1]
    author(D/name,{'shaft':shaft,'mount':mount}[name])
