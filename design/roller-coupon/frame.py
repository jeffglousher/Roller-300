"""M5 production chassis. +Y drive and -Y drive share one body. Z up."""
from coupon import *

def rotate(c,a,b):
    c.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=0,y=0,z=0),
           rotation=[0,0,1,0],pivot=dict(x=0,y=0,z=123)))
    return a.added()

def top(a,target,label):
    # 62.2 housing. 3.7 and 3.0 axial shoulders. 35.30 between stops.
    a.bore(target,label+' lip',55.5,84,128)
    a.bore(target,label+' pocket',62.2,89,124.30)
    for x in (-36.5,36.5):
        for y in (95,117):
            a.zhole(target,label+str((x,y)),5.5,x,y,53,135)

def servo_holes(a,target,label):
    for x in (-14.95,14.95):
        a.zhole(target,label+str(x),4.5,x,19,53,144)

def make(a,export,r):
    r['inputs']+=[ref(C/'coupon.py'),ref(OUT/'register.json'),ref(BENCH/'P1/views.json')]
    # The continuous central pad anchors the servo stop on each side.
    b=a.box('Servo pedestal',[-19.7,-1,54],[39.4,43,79.2])
    a.combine(b,a.box('Open motor bed',[-10.2,4,93],[20.4,40,42]),'cut')
    a.combine(b,a.box('Cable exit',[-12,-2,65],[24,8,70]),'cut')
    # Lower ear locates along Y. Keep the upper ear open.
    a.combine(b,a.box('Ear relief',[-10.6,31,84.85],[21.2,3,60]),'cut')
    servo_holes(a,b,'Motor through ')
    for x in (-19.7,8.7):
        a.combine(b,a.box('Longitudinal rib '+str(x),[x,41,54],[11,46,14]))
    block=a.box('Integral lower bearing arch',[-42,85.3,54],[84,42,69])
    top(a,block,'Lower ')
    a.combine(b,block)
    a.combine(b,rotate(a.c,a,b))
    export('frame',b,'assembly Z down')
    # Upper bearing keeper is removable. Print on its flat outer axial end.
    cap=a.box('Bearing keeper flange',[-42,85.3,123],[84,42,11])
    arch=a.ring('Upper crown',74,0,85.3,127.3)
    a.combine(arch,a.box('Crown limits',[-31,85,123.2],[62,43,38]),'intersect')
    a.combine(cap,arch)
    top(a,cap,'Upper ')
    export('bearing-keeper',cap,'outboard down')
    bar=a.box('Case clamp',[-19.7,12,133.5],[39.4,14,9.5])
    servo_holes(a,bar,'Case ')
    export('servo-keeper',bar,'assembly Z down')

def crop(a,export,r):
    src=load(C/'integral/build.json')
    assert src['status']=='replayed'
    v=src['parts']['frame']['step']
    read(v)
    r['inputs']+=[ref(C/'integral/build.json'),v,ref(C/'coupon.py')]
    b=a.import_ref('Full M5 production frame',ROOT/v['path'])
    a.combine(b,a.box('Positive Y half',[-50,0,45],[100,140,130]),'intersect')
    export('frame-coupon',b,'assembly Z down')

if __name__=='__main__':
    assert __debug__ and sys.argv[1] in ('integral','half')
    author(C/sys.argv[1],make if sys.argv[1]=='integral' else crop)
