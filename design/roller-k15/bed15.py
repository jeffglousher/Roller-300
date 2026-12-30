"""Blend both sides of the axial parking face into the servo bed."""
from selected15 import *

def bed(a,export,r):
    source=selected()['frame']
    read(source)
    r['inputs']+=[source,ref(D/'k15.py'),ref(D/'selected15.py')]
    frame=a.import_ref('Continuous base',ROOT/source['path'])
    # Bring the servo side walls up to the step. Leave the actual ear and cable opening alone.
    land=a.box('Servo transition',[-19.7,42,93],[39.4,6.5,13.7])
    a.combine(land,a.box('Case passage',[-10.2,41,92],[20.4,9,18]),'cut')
    a.combine(frame,rotate(a.c,a,land))
    a.combine(frame,land)
    # Continue the solid body almost to the underside of the barrel.
    bridge=a.box('Barrel floor',[-19.7,56.9,93],[39.4,22.9,7])
    a.combine(frame,rotate(a.c,a,bridge))
    a.combine(frame,bridge)
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Center plane',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

if __name__=='__main__':
    assert runtime_receipt()==BASE['runtime'] and sys.argv[1]=='bed'
    author(D/'bed',bed)
