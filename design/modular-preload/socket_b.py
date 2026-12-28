"""Taper the ceiling of the square sleeve well and brace the capture flats."""
from base import *

def make(a,export,r):
    r['inputs'].append(ref(OUT/'base.py'))
    body=a.ring('M4 receiver',41,0,56.3,89)
    # Build a transition from nested square profiles. The square rotates with the peg.
    well=a.rounded_square('Insert well',3.5,56.1,65.15)
    limit=a.rounded_square('Ramp boundary',3.5,64.9,70.2)
    taper=turn(a,'Taper',[(0,65.1),(12.04,65.1),(5.1,69.9),(0,69.9)])
    a.combine(taper,limit,'intersect')
    a.combine(well,taper)
    a.combine(well,a.rounded_square('Hard limit',1.45,64.8,67.55))
    a.combine(body,well,'cut')
    a.combine(body,a.hexagonal('Bolt socket',10.35,67.5,72.6),'cut')
    a.bore(body,'Bolt bore',6.7,72.5,77.3)
    a.combine(body,a.hexagonal('Wheel interface',27,76.95,87.1),'cut')
    a.bore(body,'Journal',35.4,87,89.1)
    export('receiver',body,'inboard down')
if __name__=='__main__':author(OUT/sys.argv[1],make)
