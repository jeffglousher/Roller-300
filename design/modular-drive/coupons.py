"""Fit ladder for unpowered receiving. Axial build faces match the selected parts."""
from common import *

def coupons(a,export,r):
    for i,d in enumerate((62.1,62.2,62.3)):
        b=a.ring('Bore '+str(d),74,d,0,6)
        a.move(b,[80*(i-1),0,0])
        export('seat-'+str(d),b)
    for i,d in enumerate((34.8,34.9,35.0)):
        b=a.ring('Journal '+str(d),d,25,0,9)
        a.move(b,[40*(i-1),0,67])
        export('journal-'+str(d),b)
    for name,af in [('M3',5.85),('M4',7.35),('M6',10.35)]:
        x={'M3':-40,'M4':0,'M6':40}[name]
        b=a.ring('Hex '+name,19,0,0,7)
        a.combine(b,a.hexagonal(name,af,-.1,7.1),'cut')
        a.move(b,[x,0,-54])
        export('nut-'+name,b)
    face=a.box('Foot clearance sample',[-14,10,49],[28,16,10])
    for x in (-6,6):
        tool=a.box('Rotated opening '+str(x),[x-2.3,15.7,48],[4.6,4.6,12])
        a.call('solid_move_copy',dict(body_ids=[tool],copy=False,translation=dict(x=0,y=0,z=0),
            rotation=[0,0,math.sin(math.pi/8),math.cos(math.pi/8)],pivot=dict(x=x,y=18,z=0)))
        a.combine(face,tool,'cut')
    export('clamp',face)
    r['note']='Separate virtual plates. Map each measured outcome by filename. No printer submission.'

if __name__=='__main__':author(HERE/sys.argv[1],coupons)
