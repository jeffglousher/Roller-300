"""Low-cost, correctly oriented samples for M4 before committing to a full wheel."""
from accepted import *

def build(a,export,r):
    r['inputs']+=[ref(OUT/'square.py'),ref(OUT/'base.py')]
    # Equivalent axial journal tip and drive square, clamped to a dummy bearing face.
    b=a.ring('Journal end',35,8,89,96)
    tenon=square(a,'Wheel plug',8,1,78,89.3)
    a.bore(tenon,'Tie clearance',8,77.8,89.4)
    a.combine(b,tenon)
    export('wheel-end',b)
    # Short section at one key. Local radial and tangent axes before 30 degree pattern.
    def sample(s,top):
        cutter=a.box(s+' crop',[115,top-14,114],[11,14,18])
        a.combine(solid,cutter,'intersect')
        a.move(solid,[-69,0,0])
    solid=a.ring('Rim sample',241.6,232,109.4,143.7)
    a.combine(solid,a.box('Channel',[119.9,109.6,119.8],[2.4,34.4,6.4]),'cut')
    sample('rim',143.7)
    export('rim-key',solid)
    solid=a.ring('Key sample',246,242,110.05,143.55)
    a.combine(solid,a.box('Rib',[120.2,110.05,119.7],[1.1,33.5,6.6]))
    sample('rubber',124.05)
    a.move(solid,[29,0,0])
    export('tread',solid,'inboard down')

if __name__=='__main__':author(OUT/sys.argv[1],build)
