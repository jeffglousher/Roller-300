"""Unselected K16 one-piece cover trial on the exact K15 lower, no printer commands."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k15'))
from flush15 import *
from roof15 import prism
K15=D
HERE=Path(__file__).resolve().parent
PREV=load(K15/'roller/views.json')

def trial(a,export,r):
    assert runtime_receipt()==PREV['runtime']
    r['inputs'] += [ref(K15/'roof15.py'),ref(K15/'roller/views.json')]
    def old(k):
        v=PREV['files'][k]
        read(v)
        r['inputs'].append(v)
        return a.import_ref('K15 '+k,ROOT/v['path'])
    b=old('cap')
    bar=old('servo-keeper')
    # Feet share the bearing split plane. Outside the 46 mm servo bed.
    # Slopes grow toward the underside of the strap, leaving its original shim plane.
    for side in (-1,1):
        x=23.8 if side==1 else -29.6
        rail=a.box('Rail '+str(side),[x,12,123],[5.8,68.6,10.4])
        p=[(23.8,0),(29.6,0),(29.6,20),(22,20),(22,10.5),(13.3,10.5)]
        gusset=prism(a,'Servo end '+str(side),[(side*x,z) for x,z in p],12,26)
        a.combine(rail,gusset)
        # Keep the hardware entry open at the bottom. The 0.8 mm gap between
        # rail and wall is clearance, not a bearing surface.
        window=a.box('Nut passage '+str(side),[22 if side==1 else -32,14.8,122],[10,8.4,8])
        a.combine(rail,window,'cut')
        a.combine(b,rail)
    a.combine(b,bar)
    export('six',b,'assembly Z down')

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['rails']
    author(HERE/'rails',trial)
