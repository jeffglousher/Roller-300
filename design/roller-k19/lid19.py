"""Whole flat crown at Z154. All depths measured from the original assembly datum."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k18'))
import joint18
from joint18 import *

K18=D
D=Path(__file__).resolve().parent
BASE=load(K18/'final/views.json')
TOP=154.

def make(a,export,r):
    r['inputs'] += [ref(K18/'final/views.json'),ref(K18/'joint18.py'),ref(K17/'lid17.py'),
                    ref(K17/'web17.py'),ref(K16/'flat16.py'),BASE['files']['cap']]
    read(BASE['files']['cap'])
    assert 150.6<TOP<155
    b=symmetric(a,'Continuous bearing roof',[(38,80.6),(41.5,84.1),(41.5,124),(38,127.5)],123,TOP)
    a.bore(b,'Retain outer rings',50.4,79,129)
    a.bore(b,'Both 6907 seats',55.2,83,124.3)
    a.combine(b,a.box('Tie between bearings',[-21,95,144],[42,17,TOP-144]))
    stem=symmetric(a,'Coupling shield',[(21,25),(13,33),(13,68.6),(26,81.6)],144,TOP)
    a.combine(b,stem)
    pad=symmetric(a,'Servo clamp',[(20,12),(23,15),(23,23),(20,26)],133.5,TOP)
    a.combine(b,pad)
    # Keep the six washer bearing planes and bridge layers in their original positions.
    holes(a,b)
    for side in (-1,1):
        x=side*34.5
        gx=GAP if side==1 else .50
        origin=x-3.5-gx
        w=7+2*gx
        tool=a.box('Final socket '+str(side),[origin,Y-6-GAP,122],[w,12+2*GAP,H+DEPTH+1])
        a.combine(tool,a.box('Entry channel '+str(side),[origin,Y-6-GAP-TRAVEL-.5,122],
                                   [w,TRAVEL+1.5,H+DEPTH-RISE+1]))
        a.combine(b,tool,'cut')
    export('lid',b,'assembly Z up')

def stock():
    return joint18.stock()|load(D/'roof/build.json')['parts']

def selected():
    top=stock()['lid']
    return BASE['files']|{'cap':top['step']}

if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime'] and sys.argv[1:]==['roof']
    author(D/'roof',make)
