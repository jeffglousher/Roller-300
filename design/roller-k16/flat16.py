"""Inverted six-bolt lid. Only the two outer races pierce the top plane."""
from trial16 import *
Z=148.
STATIONS=[(s*16.5,19,143,128.6)for s in (1,-1)]+[(x,y,132.8,118.4)for x,y in BOLTS]

def flat(a,export,r):
    r['inputs'] += [ref(HERE/'trial16.py'),ref(K15/'roller/views.json')]
    b=a.box('Bearing shoulders',[-41.5,80.6,123],[83,46.9,Z-123])
    a.bore(b,'End lips',50.4,79,129)
    a.bore(b,'Race relief',55.2,83,124.3)
    # Restore a flat cross tie between races with 1.2 mm nominal axial relief either side.
    a.combine(b,a.box('Between rings',[-24,94.5,144],[48,18,Z-144]))
    # Neck avoids the motor ear and the swept coupling. Keep access from both sides.
    for side in (-1,1):
        x=13 if side>0 else -23
        arm=a.box('Link '+str(side),[x,25,135],[10,22,Z-135])
        x=20 if side>0 else -30
        a.combine(arm,a.box('Outer link '+str(side),[x,46,135],[10,34.6,Z-135]))
        x=13 if side>0 else -30
        a.combine(arm,a.box('Elbow '+str(side),[x,38,135],[17,16,Z-135]))
        a.combine(b,arm)
    a.combine(b,a.box('Case land',[-23,12,133.5],[46,14,Z-133.5]))
    for i,(x,y,z,_) in enumerate(STATIONS):
        # Flat bearing surface and completely open tool approach. Square well spans 10.6.
        if i<2:
            a.zhole(b,'Servo washer '+str(i),10.6,x,y,z,151)
        else:
            a.combine(b,a.box('Saddle recess '+str(i),[29.7 if x>0 else -43,y-5.3,z],[13.3,10.6,20]),'cut')
        a.zhole(b,'M4 '+str(i),4.5,x,y,121,150)
    export('six',b,'assembly Z up')

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['flat'] and runtime_receipt()==PREV['runtime']
    author(HERE/'flat',flat)
