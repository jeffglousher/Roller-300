"""Continuous geometric screen for one prescribed deflection, not a PETG model."""
from pin7 import *

def check():
    # The straight legs are treated as cantilevers bent within their print layers.
    # Multiply this field by d, the inward movement at the shoulder. The tip
    # continues along its tangent. X is held fixed. Both sides move symmetrically.
    def factor(distance):
        t=max(0,distance-5)/(LATCH-5)
        return t*t*(3-t)/2 if t<=1 else 1+1.5*(t-1)
    pts=half()
    assert [list(p) for p in outline()]==load(D/'pin/build.json')['outline_xz']
    assert [(round(x+5,4) if x<0 else x,z)for x,z in pts[3:13]]==[(GRIP,2.5),(-15.3,2.5),(-15.3,3.2),(-15.65,3.4),
                        (-18.1,3.4),(-20.1,2.55),(-20.1,1.25),(-18.1,1.25),
                        (-15.3,.9),(0.,.9)]
    assert all(x>=-5 for x,z in pts[12:]) and max(x for x,z in pts)==24
    assert GAP==.9 and EDGE==2.8 and TH==3.2 and STROKE==50
    # The catch profile from the shoulder to the tip is piecewise linear, as is
    # factor there. Check all vertices. For 0..LATCH the inner separation is
    # smallest at the shoulder. The rounded root stays fixed.
    def height(p):
        x,z=p
        return z-SQUEEZE*factor(-x)
    max_half=max([HALF]+[height(p) for p in pts[4:9]])
    min_slot=2*min(height(p) for p in pts[9:13])
    assert max_half<=2.71 and min_slot>.35
    # During initial squeeze the catches are outside the cylinder. At the
    # opposite end of full travel even the tip has cleared. Both squeeze
    # transitions fit in these free regions without translation.
    assert GRIP>20 and LATCH>20 and STROKE-TIP>20
    # Rectangular port through two concentric solids. At the slot edge the
    # unobstructed radial gap between the pilot OD and counterbore is largest
    # across the port height. Inspect the path for an internal false catch.
    reach=lambda radius:math.sqrt(radius**2-EDGE**2)
    gap=reach(12.4)-reach(10.5)
    land=abs(pts[7][0]-pts[6][0])
    assert land>gap and 2*reach(10.5)>LAND and reach(20)-reach(12.4)>LAND
    # Upon withdrawal, just before the flat return face reaches the next
    # opening, a point on the higher land is still inside the previous one.
    # Even taking only the far end of the land, if the beam shape is
    # maintained, the previous opening must impose at least this closure.
    held=(BARB-EDGE)/factor(LATCH+LAND)
    needed=pts[5][1]-EDGE
    assert held>needed
    # Free nose enters the passage on installation. The high land must have
    # entered before jaw release on withdrawal. Native jaw strokes include
    # the working rectangle at every location through this first 1.5 mm.
    assert pts[8][1]<EDGE and -pts[6][0]-reach(20)<1.5
    assert -23.15<=pts[7][0]<-21.8<pts[6][0] and -21.8+1.5<=-20.3
    assert -TIP>=-26 and STROKE+max(x for x,z in pts)<=76
    assert HALFGAP>0 and min(pts[5][1]-EDGE-HALFGAP,EDGE-max_half)>.09
    return dict(script=ref(Path(__file__).resolve()),params=spec(),pin=parts7()['key']['step'],
                source=ref(D/'base7.py'),nut=selected7()['nut'],pilot=selected7()['receiver'],
                model='Symmetric in-plane bend with fixed X, squeeze then translate. Ideal centered slot.',
                stroke_mm=STROKE,leg_mm=HALF-GAP,tip_mm=pts[8][1]-pts[9][1],
                inward_each_mm=SQUEEZE,width_closed_max_mm=2*max_half,
                min_split_at_latch_or_tip_mm=min_slot,side_clearance_closed_mm=EDGE-max_half,
                return_face_overlap_mm=needed,barb_overlap_mm=BARB-EDGE,
                overlap_after_body_float_mm=needed-HALFGAP,
                radial_break_at_slot_edge_mm=gap,flat_length_mm=land,
                land_margin_mm=land-gap,closure_at_transfer_mm=held,
                return_margin_mm=held-needed,stroke_before_transfer_mm=-pts[6][0]-reach(20),
                free_travel_toward_head_mm=LATCH-reach(20),free_travel_toward_tip_mm=GRIP-reach(20))

EDGE=W/2
HALFGAP=EDGE-HALF

if __name__=='__main__':
    assert __debug__
    report=check()
    p=D/'travel.json'
    if sys.argv[1:]==['--write']:
        assert not p.exists()
        save(p,report)
    assert load(p)==report
    print({k:round(v,4) for k,v in report.items() if k.endswith('_mm')})
