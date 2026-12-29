"""Ideal centered squeeze only. No inference of PETG properties, loads or actual snap."""
from base10 import *
def factor(x):
    # Magnitude of displacement, normalized at the contact point of the tool.
    # x is distance toward the nose. Continue the loaded beam along the tangent.
    t=max(x+ROOT_X,0)/(LAND_END+ROOT_X)
    return t*t*(3-t)/2 if t<=1 else 1+1.5*(t-1)

def calculate():
    assert params()==load(D/'lock/build.json')['params']==load(D/'hub/build.json')['params']
    u=upper()
    d=BARB-THROAT
    # Linear sides, monotone closure. Use interval endpoints, including possible
    # interior minimum of the inner edge (concave after displacement).
    def height(i):
        x,z=u[i]
        return z-d*factor(-x)
    assert u[6:10]==[(-21.05,BARB),(-26.,BARB),(-29.,4.),(-29.,2.)]
    # The short shoulder ramp rises more steeply than closure on the whole beam.
    slope=1.5/(ROOT_X+LAND_END)
    assert d*slope<(BARB-RETURN)/.65
    closed=max(HALF,height(5),height(6),height(7),height(8))
    slit=2*min(height(i)for i in range(9,13))
    assert closed<4.05 and slit>.6
    # From full compression to free the available space at the fork only grows
    # as it retracts. At full squeeze the 7.4 wide throat touches the high land
    # exactly at its break. The taper opens faster than the leg slopes.
    assert fork()[3:6]==[(-22.9,5.6),(-26.,THROAT),(-29.,THROAT)]
    assert (5.6-THROAT)/3.1>d*slope and height(7)==THROAT and height(8)<THROAT
    assert 5.6>BARB and TIP-PUSH>20 and 22.9-PUSH>20
    reach=lambda r:math.sqrt(r*r-EDGE*EDGE)
    gap=reach(12.4)-reach(10.5)
    flat=LAND_END-21.05
    # At transfer between openings even the remote edge of the flat imposing
    # closure keeps the square shoulder below the ideal opening edge.
    held=(BARB-EDGE)*factor(LATCH)
    needed=RETURN-EDGE
    assert held>needed+.20 and flat>gap and min(2*reach(10.5),reach(20)-reach(12.4))>flat
    assert 21.05-reach(20)<PUSH and STROKE-TIP>20 and min(GRIP,LATCH)>20
    assert needed>EDGE-HALF and u[8][1]<EDGE
    return dict(source=ref(D/'base10.py'),script=ref(Path(__file__)),pin=parts10()['key']['step'],
        stroke=STROKE,push=PUSH,fork_to_nut=22.9-PUSH-20,port=2*EDGE,body=2*HALF,tip=2,
        leg=HALF-GAP,root_radius=GAP,flex_span=ROOT_X+LAND_END,each_leg_at_tool=d,
        closed=2*closed,minimum_slot=slit,side_margin=EDGE-closed,land=flat,internal_break=gap,
        return_margin=held-needed,overlap=needed,offset_overlap=needed-(EDGE-HALF),
        push_required=21.05-reach(20),engaged_at_push=PUSH-21.05+reach(20),
        pin_slide_at_center=LATCH+GRIP-2*reach(20),full_tip_projection=TIP-20,
        limits='Fixed X, symmetric tip deflection, centered rigid opening. Excludes wear, yaw, friction, material and tolerances.')
if __name__=='__main__':
    assert __debug__
    r=calculate()
    p=D/'travel.json'
    if sys.argv[1:]==['--write']:
        assert not p.exists()
        save(p,r)
    assert r==load(p)
    print(r)
