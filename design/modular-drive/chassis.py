"""Two removable coaxial drives on one open guide. Lengths in millimetres."""
from common import *

def foot_holes(a,foot,station):
    # Square rotated in XY to leave 45 degree roofs during axial printing.
    for x in (-14,14):
        b=a.box('Diamond passage '+str(station)+' '+str(x),[x-2.3,station-2.3,61],[4.6,4.6,12])
        a.call('solid_move_copy',dict(body_ids=[b],copy=False,translation=dict(x=0,y=0,z=0),
            rotation=[0,0,math.sin(math.pi/8),math.cos(math.pi/8)],pivot=dict(x=x,y=station,z=0)))
        a.combine(foot,b,'cut')

def chassis(a,export,r):
    base=a.box('Spine',[-32,-105,54],[64,210,8])
    a.combine(base,a.box('Motor stops',[-22,-10,61],[44,20,8]))
    for s in (-1,1):
        a.combine(base,a.box('Motor guide '+str(s),[21.3 if s>0 else -32,-70,61],[10.7,140,8]))
        for end in (-1,1):
            a.combine(base,a.box('Cartridge guide '+str((s,end)),[27.3 if s>0 else -32,69 if end>0 else -105,61],[4.7,36,8]))
        for y in (-78,-17,17,78):
            a.zhole(base,'Underbody access '+str((s,y)),4.6,14*s,y,53,63)
    export('spine',base,'assembly Z down')

    plate=a.box('Motor bridge',[-19,24.5,62],[38,6.5,83])
    a.combine(plate,a.box('Motor shoe',[-21,10,62],[42,21,10]))
    a.combine(plate,a.box('Case opening',[-10.4,24,92.6],[20.8,8,41.3]),'cut')
    for x in (-5,5):
        for z in (88.75,137.75):
            a.bore(plate,'Ear '+str((x,z)),3.6,24,32,x,z)
    foot_holes(a,plate,17)
    export('bridge',plate)

    donor=REVIEW/'cup/one-ended-cup.step'
    assert digest(donor)=='8262958a1fa6132daf7decf8ee6221593c81216932a4c9bdabe43b73fbda68f0'
    r['inputs'].append(ref(donor))
    cup=a.import_ref('Integral 6007 retainer',donor)
    a.combine(cup,a.box('Cartridge upright',[-27,89,62],[54,38.3,26.3]))
    a.combine(cup,a.box('Cartridge shoe',[-27,70,62],[54,20,10]))
    foot_holes(a,cup,78)
    for x in (-29.45,29.45):
        a.bore(cup,'Outer race drift '+str(x),3,124,128,x,123)
    export('carrier',cup)

if __name__=='__main__':
    author(HERE/sys.argv[1],chassis)
