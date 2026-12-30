"""K21 production frame study. World mm, Z up. Preserve K20 motor and bearing datums."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k20'))
from assembly20 import *
K20=D
D=Path(__file__).resolve().parent
BASE=load(K20/'final/views.json')
POINTS=[(x,y) for y in (-49,49) for x in (-11,11)]
POSE='assembly Z down'
# Tightened stack. M4x20 under-head to tip, 0.8 washer, 4.0 nut land.
SEAT=71
NUT=86
def make(a,export,r):
    r['inputs']+=[ref(K20/'final/views.json'),ref(K20/'joint20.py')]
    b=source(a,r,BASE['files']['frame'],'Matched K20 frame')
    a.combine(b,a.box('Flat bed',[-55,-135,40],[110,270,42]),'cut')
    # Close the bottom of the original upward lead exit against the sliding pack.
    a.combine(b,a.box('Cable shelf',[-13,-6,82],[26,12,4]))
    for x,y in POINTS:
        k='Tie '+str((x,y))
        a.zhole(b,k+' bore',4.5,x,y,81,90.6)
        pocket=nut(a,k+' stop',x,y,NUT+3.8,7.4,3.8)
        a.combine(pocket,a.box(k+' load',[x if x>0 else x-12,y-3.7,NUT],[12,7.4,3.8]))
        a.combine(b,pocket,'cut')
    export('frame',b,POSE)
    half=shifted(a.c,a,b,[0,0,0])
    a.combine(half,a.box('Center plane',[-55,0,45],[110,140,130]),'intersect')
    export('frame-coupon',half,POSE)
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    author(D/'core',make)
