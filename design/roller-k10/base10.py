"""K10 millimetres. X points toward the pull head. Y points outboard."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'roller-k7'))
from base7 import *
K7=D
D=Path(__file__).resolve().parent
K9=D.parent/'roller-k9'
EDGE=4.2
HALF=3.9
GAP=1.45
BARB=5.15
RETURN=4.68
ROOT_X=8.6
LATCH=20.4
GRIP=20.2
LAND_END=26.
TIP=29.
STROKE=52.
PUSH=2.4
THROAT=3.70
R=17.45
def upper():
    return [(26.6,4.8),(25.4,6.),(GRIP,6.),(GRIP,HALF),(-LATCH,HALF),
            (-LATCH,RETURN),(-21.05,BARB),(-LAND_END,BARB),(-TIP,4.),
            (-TIP,2.),(-LAND_END,2.),(-LATCH,GAP),(ROOT_X,GAP)]
def pin():
    # Rounded slot root, faceted at 15 degrees in the sketch.
    arc=[(round(ROOT_X+GAP*math.sin(math.radians(a)),6),round(GAP*math.cos(math.radians(a)),6))
         for a in range(15,180,15)]
    return upper()+arc+[(x,-z)for x,z in reversed(upper())]
def fork():
    p=[(-50.,6.),(-47.,9.),(-22.9,9.),(-22.9,5.6),(-LAND_END,THROAT),(-TIP,THROAT)]
    return p+[(x,-z)for x,z in reversed(p)]
def params():
    return dict(journal=2*R,lead=.8,port=[2*EDGE,3.8],blade=TH,push=PUSH,stroke=STROKE,
                thread=T,clock=PHASE,outline=[list(p)for p in pin()],fork=[list(p)for p in fork()])
def parts10():
    return {k:v for src in ('lock','hub') for k,v in load(D/src/'build.json')['parts'].items()}
def selected10():
    m=selected7()
    for k in ('outer','thread'):del m[k]
    return m|{k:v['step']for k,v in parts10().items()if k in ('key','nut','receiver')}
def refs10():
    return selected10()|{k:v['step']for k,v in parts10().items() if k in ('stub','tool','coupon')}
