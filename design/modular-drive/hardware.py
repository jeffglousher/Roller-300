"""Installed clearance witnesses. Unthreaded unions are envelopes, not print parts."""
from common import *

def hardware(a,export,r):
    def shaft(label,od,lo,hi,x=0,z=123):
        return a.ring(label,od,0,lo,hi,(x,z))
    tie=shaft('M6x75',6,64.6,139.7)
    a.combine(tie,shaft('M6 washer',12,138,139.6))
    a.combine(tie,shaft('M6 head',10.5,139.6,142.9))
    a.combine(tie,a.hexagonal('M6 locknut',10,68.6,74.6))
    export('axle',tie,None)
    screw=shaft('M4x16',4,129.3,145.35,37)
    a.combine(screw,shaft('Wheel button',7.6,145.3,147.5,37))
    a.combine(screw,a.nut('Wheel locknut',7,37,123,131.2,136.2))
    export('lug',screw,None)
    screw=shaft('M3x8',3,138.5,146.55,111)
    a.combine(screw,shaft('Trim button',5.7,146.5,148.15,111))
    a.combine(screw,a.nut('Trim nut',5.5,111,123,141.1,143.5))
    export('trim',screw,None)
    # Model the purchased countersink by a true 90 degree revolved head.
    stud=shaft('M3x50',3,76.95,125.55)
    a.combine(stud,a.cone('DIN 7991',125.45,126.95,3,6))
    a.combine(stud,shaft('Cap washer',7,84.9,85.4))
    a.combine(stud,a.hexagonal('M3 locknut',5.5,80.9,84.9))
    x,z=polar(35.8,1)
    a.move(stud,[x,0,z-123])
    export('capbolt',stud,None)
    ear=shaft('M3x16',3,18.2,34.25)
    a.combine(ear,shaft('Head washer',7,33.7,34.2))
    a.combine(ear,shaft('Ear button',5.7,34.2,35.85))
    a.combine(ear,shaft('Ear washer',7,24,24.5))
    a.combine(ear,a.hexagonal('Ear locknut',5.5,20,24))
    a.move(ear,[-5,0,14.75])
    export('ear',ear,None)
    def vertical(label,d,lo,hi):
        return cylinder_z(a,label,d,lo,hi,14,17)
    hold=vertical('M4x30',4,53.2,83.2)
    a.combine(hold,vertical('Underside washer',9,53.2,54))
    a.combine(hold,vertical('Foot button',7.6,51,53.2))
    a.combine(hold,vertical('Upper washer',9,72,72.8))
    a.combine(hold,vertical('M4 nut corner envelope',8.1,72.8,77.8))
    export('hold',hold,None)
    r['pattern']={'lug':6,'trim':6,'axle':1,'capbolt':3,'ear':4,'hold':4}

if __name__=='__main__':author(HERE/sys.argv[1],hardware)
