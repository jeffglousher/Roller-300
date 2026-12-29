"""Carry the K5 wheel web and rim, move the torque socket outside the bearings."""
from base7 import *
def make(a,export,r):
    old=previous('wheel')
    r['inputs']+=[old,ref(OUT/'square.py')]
    b=a.import_ref('K5 wheel',ROOT/old['path'])
    a.combine(b,a.ring('Retire drilled journal',39,0,77,124),'cut')
    a.bore(b,'New center',24.5,123,142)
    a.combine(b,square(a,'Output well',6.5,8.5,123,130.5),'cut')
    a.bore(b,'Sleeve cavity',32.8,130.5,141)
    export('wheel',b)
    center=shifted(a.c,a,b,[0,0,0])
    a.combine(center,a.ring('Actual socket',CROP,0,123,145),'intersect')
    export('wheel-center',center)
    for free,k in [(True,'liner'),(False,'liner_contact')]:
        b=square(a,k+' outside',6.5,8.55 if free else 8.5,124.35,129.9)
        a.combine(b,square(a,k+' inside',6.5,5.90 if free else 6,124.1,130.2),'cut')
        for sign in (-1,1):
            for i in (0,1):
                # Free 1.65 mm bands behind the four central reliefs.
                x=11.95 if sign==1 else -13.55
                a.combine(b,a.box(k+' relief '+str((sign,i)),[x,124,119.5],[1.6,6.2,7],math.pi/4+i*math.pi/2),'cut')
        export(k,b,'inboard down' if free else None)
if __name__=='__main__':build7(make)
