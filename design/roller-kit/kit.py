"""K1. Standardize the six upper clamps on M4 x 20 from the photographed kit."""
from pathlib import Path
import sys
K=Path(__file__).resolve().parent
sys.path.insert(0,str(K.parent/'roller-coupon'))
from m5 import *
import m5
from slices import slice_one
from register_m5 import validate_profile

# center x, y, joint z, clamp top z, nut bearing face z. Both rows
# have 9.8 grip above frame (including the 0.3 motor packing allowance).
stations={'strap':(16.5,19,133.2,143,128.6),'saddle':(38,95,123,132.8,118.4)}

def locations(key):
    x,y,*_=stations[key]
    return [(sign*x,y+dy) for dy in ([0]if key=='strap'else [0,22])for sign in (1,-1)]

def nut(a,k,x,y,top,af=7,h=3.2):
    # Start along Y with X through corners. Put flats parallel to insertion (X).
    b=a.hexagonal(k,af,0,h)
    a.c.call('solid_move_copy',dict(body_ids=[b],copy=False,translation=dict(x=x,y=y,z=top-h-123),
         rotation=[math.sqrt(.5),0,0,math.sqrt(.5)],pivot=dict(x=0,y=0,z=123)))
    return b

def pocket(a,b,key):
    _,_,z,top,bearing=stations[key]
    for x,y in locations(key):
        k=key+str((x,y))
        a.zhole(b,k+' bore',4.5,x,y,z-12,z+1)
        # Flat-sided slot with a hexagonal backstop. Nut can slide along X.
        tool=nut(a,k+' end',x,y,bearing,7.4,3.8)
        a.combine(tool,a.box(k+' entry',[x if x>0 else x-10,y-3.7,bearing-3.8],[10,7.4,3.8]))
        a.combine(b,tool,'cut')

def make(a,export,r):
    r['inputs']+=[ref(C/'register.json'),ref(C/'frame.py'),ref(C/'caps.py')]
    b=a.box('Integrated end',[-23,-1,54],[46,43,79.2])
    a.combine(b,a.box('Open motor bed',[-10.2,4,93],[20.4,40,42]),'cut')
    a.combine(b,a.box('Cable exit',[-12,-2,65],[24,8,70]),'cut')
    a.combine(b,a.box('Ear relief',[-10.6,31,84.85],[21.2,3,60]),'cut')
    pocket(a,b,'strap')
    for x in (-19.7,8.7):
        a.combine(b,a.box('Rib'+str(x),[x,41,54],[11,46,14]))
    block=a.box('Bearing saddle',[-44.5,85.3,54],[89,42,69])
    a.bore(block,'Lower lip',55.5,84,128)
    a.bore(block,'Seat',62.2,89,124.30)
    pocket(a,block,'saddle')
    a.combine(b,block)
    a.combine(b,rotate(a.c,a,b))
    export('frame',b,'assembly Z down')
    bar=a.box('Case clamp',[-23,12,133.5],[46,14,9.5])
    for x,y in locations('strap'):a.zhole(bar,'Case '+str(x),4.5,x,y,132,144)
    export('servo-keeper',bar,'assembly Z down')
    for k,lo,hi,y,inside in [('keeper-in',85.3,103,95,True),('keeper-out',110,127.3,117,False)]:
        cap=a.box(k+' flange',[-44.5,lo,123],[89,hi-lo,9.8])
        arch=a.ring(k+' crown',74,0,lo,hi)
        a.combine(arch,a.box(k+' limits',[-31,lo-1,123.2],[62,hi-lo+2,38]),'intersect')
        a.combine(cap,arch)
        a.bore(cap,k+' shoulder',55.5,lo-1,hi+1)
        a.bore(cap,k+' seat',62.2,89 if inside else lo-1,hi+1 if inside else 124.3)
        for x in (-38,38):
            name=k+str(x)
            a.zhole(cap,name,4.5,x,y,122,134)
            d=a.box(name+' roof',[x-2.25,y-2.25,122],[4.5,4.5,13])
            a.c.call('solid_move_copy',dict(body_ids=[d],copy=False,translation=dict(x=0,y=0,z=0),
                    rotation=[0,0,math.sin(math.pi/8),math.cos(math.pi/8)],pivot=dict(x=x,y=y,z=0)))
            a.combine(d,a.box(name+' clip',[x-1.65,y if inside else y-4,121],[3.3,4,16]),'intersect')
            a.combine(cap,d,'cut')
        export(k,cap,'inboard down'if inside else 'outboard down')
    # Solid simplified hardware. Group names describe locations, not thread sizes.
    for key,(x,y,z,top,bearing)in stations.items():
        b=cylinder_z(a,key+' M4 x 20',4,top-19.2,top+.9,x,y)
        a.combine(b,cylinder_z(a,key+' washer',9,top,top+.8,x,y))
        a.combine(b,cylinder_z(a,key+' head',7,top+.8,top+4.8,x,y))
        a.combine(b,nut(a,key+' AF7',x,y,bearing))
        export(key,b,None)

def crop(a,export,r):
    d=load(K/'mounts/build.json')
    assert d['status']=='replayed'
    v=d['parts']['frame']['step']
    read(v)
    r['inputs']+=[ref(K/'mounts/build.json'),v]
    b=a.import_ref('Production K1',ROOT/v['path'])
    a.combine(b,a.box('Motor end',[-50,0,45],[100,140,130]),'intersect')
    export('frame-coupon',b,'assembly Z down')

if __name__=='__main__':
    key=sys.argv[1]
    author(K/key,{'mounts':make,'half':crop}[key])
