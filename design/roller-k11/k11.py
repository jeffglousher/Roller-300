"""K11 drop-in trial, millimetres. Nominal left wheel is +Y."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'roller-k10'))
from base10 import *
K10=D
D=Path(__file__).resolve().parent
assert D.name=="roller-k11"
START=57.5
STOP=56.9
ADVANCE=2.6
INSERT=1.2

def parts():
    b=load(D/'final/build.json')
    assert b['status']=='replayed'
    return b['parts']

def selected():
    return selected10()|{k:v['step'] for k,v in parts().items()}

def make(a,export,r):
    assert runtime_receipt()==load(K10/'review/views.json')['runtime']
    refs=selected10()
    def original(key):
        v=refs[key]
        r['inputs'].append(v)
        read(v)
        return a.import_ref('K10 '+key,ROOT/v['path'])
    # Translate the whole tapered socket roof. Keep the 19 mm flats, outer land,
    # bearing shoulder, journal, torque square and lock geometry at their K10 datums.
    hub=original('receiver')
    socket=shifted(a.c,a,hub,[0,ADVANCE,0])
    a.combine(socket,a.ring('Shifted socket zone',43,0,59,77.8),'intersect')
    a.combine(hub,a.ring('Replace roof',44,0,60,77.5),'cut')
    a.combine(hub,socket)
    # Preserve the full drive contact length. Both the hub mouth and the
    # intended insert location move 1.2 mm outboard. The roof moves 2.6 mm.
    a.combine(hub,a.ring('Flat stop face',44,0,55,START),'cut')
    for key in ['cushion_contact']:
        liner=original(key)
        a.move(liner,[0,INSERT,0])
        export(key,liner,None)
    export('receiver',hub,'inboard down')
    frame=original('frame')
    # Pads grow vertically from the two existing rails. The open top admits
    # the docked drive. No projecting tabs, hidden shelves or new connectors.
    for sign in [1,-1]:
        pad=a.box('Stop rail '+str(sign),[8.7 if sign==1 else -19.7,48.5,67],[11,STOP-48.5,56])
        a.bore(pad,'Adapter sweep '+str(sign),32.4,48,58)
        a.combine(frame,rotate(a.c,a,pad))
        a.combine(frame,pad)
    export('frame',frame,'assembly Z down')
    half=shifted(a.c,a,frame,[0,0,0])
    a.combine(half,a.box('Production center cut',[-50,0,45],[100,140,130]),'intersect')
    export('frame-coupon',half,'assembly Z down')

if __name__=='__main__':
    assert sys.argv[1:]==['final']
    author(D/'final',make)
