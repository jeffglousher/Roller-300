"""Taper the ceiling of the square sleeve well and brace the capture flats."""
from square import *

def make(a,export,r):
    r['inputs']+=[ref(OUT/'base.py'),ref(OUT/'square.py')]
    body=a.ring('M4 receiver',41,0,56.3,89)
    # Build a transition from nested square profiles. The square rotates with the peg.
    well=a.rounded_square('Insert well',3.5,56.1,64.95)
    limit=a.rounded_square('Ramp boundary',3.5,64.7,70.2)
    taper=turn(a,'Taper',[(0,64.9),(12.04,64.9),(9.94,67.45),(5.1,70),(0,70)])
    a.combine(taper,limit,'intersect')
    a.combine(well,taper)
    a.combine(well,a.rounded_square('Hard limit',1.45,64.8,67.46))
    a.combine(body,well,'cut')
    a.combine(body,a.hexagonal('Bolt socket',10.35,67.4,72.6),'cut')
    a.bore(body,'Bolt bore',6.7,72.5,77.3)
    a.combine(body,square(a,'Wheel interface',8,3.5,76.95,87.1),'cut')
    a.bore(body,'Journal',35.4,87,89.1)
    export('receiver',body,'inboard down')
if __name__=='__main__':author(OUT/sys.argv[1],make)
