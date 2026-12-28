"""Retain trim face and button position. Change M3 length to 10 for deeper grip."""
from base import *

def make(a,export,r):
    ring=a.ring('Thick outer lip',244,212,143.7,148.3)
    a.repeats(ring,a.ring('M3 passage',3.6,0,143.6,148.4,(111,123)))
    a.repeats(ring,a.ring('Recess M3 button',6.4,0,146.5,148.5,(111,123)))
    export('rim-ring',ring,'inboard down')
    pin=a.ring('M3x10',3,0,136.5,146.55,(111,123))
    a.combine(pin,a.ring('Trim button',5.7,0,146.5,148.15,(111,123)))
    a.combine(pin,a.nut('Trim nut',5.5,111,123,138.1,140.5))
    export('trim',pin,None)
if __name__=='__main__':author(OUT/sys.argv[1],make)
