"""Roller K13. Move only the inboard support by 10 mm. Y positive outboard (left)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k12'))
import k12
from k12 import *
K12=k12.D
D=Path(__file__).resolve().parent
assert D.name=='roller-k13'
BASE=load(K12/'review/views.json')
SPAN=31.
B=119.
A=B-SPAN
FACE=A-5.
LOW=FACE-3.2
HIGH=127.5
MID=(LOW+HIGH)/2
FIRST=A-.35
PITCH=32.
BOLTS=[(s*X,FIRST+dy)for dy in (0,PITCH)for s in (1,-1)]
assert (FACE,A,B,LOW,MID,FIRST)==(83.,88.,119.,79.8,103.65,87.65)

def changes():
    items={}
    for k in BUILD:
        info=load(D/k/'build.json')
        assert info['status']=='replayed' and info['runtime']==BASE['runtime']
        assert not set(items)&set(info['parts'])
        items.update(info['parts'])
    return items

def parts():return k12.parts()|changes()
def selected():return k12.selected()|{k:v['step'] for k,v in changes().items()}

def old(a,r,k):
    v=k12.selected()[k]
    assert v==BASE['files'][k]
    read(v)
    r['inputs'].append(v)
    return a.import_ref('K12 '+k,ROOT/v['path'])

def shaft(a,export,r):
    b=old(a,r,'receiver')
    # Turn back the shoulder. Leave the socket roof, pilot and thread untouched.
    a.combine(b,turn(a,'Longer bearing journal',[(20.5,80.6),(22,80.6),(22,94),
        (17.45,94),(17.45,FACE),(19.8,FACE),(19.8,81.3)]),'cut')
    export('receiver',b,'inboard down')
    export('bearing1',a.ring('6907 A',55,35,FACE,A+5),None)
    export('inner',a.ring('Inner race sleeve',LAND,35.30,A+5,B-5),'inboard down')

def flip_cap(c,body,copy=True):
    c.call('solid_move_copy',dict(body_ids=[body],copy=copy,translation=dict(x=0,y=0,z=0),
           rotation=[0,0,1,0],pivot=dict(x=0,y=MID,z=123)))

def mount(a,export,r):
    frame=old(a,r,'frame')
    a.combine(frame,a.box('Retain servo mounts and pads',[-55,-79,49],[110,158,125]),'intersect')
    base=a.box('Long open cradle',[-41.5,LOW,54],[83,HIGH-LOW,69])
    a.bore(base,'Straight 6907 seat',SEAT,78,129)
    for x in (-19.7,8.7):
        a.combine(base,a.box('Continue rail '+str(x),[x,78,54],[11,3,14]))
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
    for name,pose in [('keeper-in','inboard down'),('saddle',None)]:
        body=old(a,r,name)
        a.move(body,[0,-10,0])
        export(name,body,pose)

if __name__=='__main__':
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1] in BUILD
    name=sys.argv[1]
    author(D/name,{'shaft':shaft,'mount':mount}[name])
