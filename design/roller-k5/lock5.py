"""Keep the matched thread flanks. Provide a separate transverse passage through the unloaded nose."""
from base5 import *

def make(a,export,r):
    def inherit(k):
        v=prev()[k]
        read(v)
        r['inputs'].append(v)
        return a.import_ref('K4 '+k,ROOT/v['path'])

    def cross(b,k):
        a.combine(b,a.box(k+' through port',[-18,Y-1.9,123-W/2],[36,3.8,W]),'cut')

    b=inherit('receiver')
    a.combine(b,a.box('Shorten thread',[-9,140.1,114],[18,10,18]),'cut')
    a.combine(b,a.ring('Smooth pin land',10,0,139.4,END))
    cross(b,'Stud')
    export('receiver',b,'inboard down')

    n=inherit('nut')
    a.combine(n,a.ring('Reduce head',OD,0,129,150),'intersect')
    a.combine(n,a.ring('Pin barrel',OD,13,144,END))
    # Lead into the first female turn when built on the outside face.
    seat=turn(a,'Thread runout',[(0,139.9),(5.25,139.9),(6.5,141.15),(6.5,149),(0,149)])
    a.combine(n,seat,'cut')
    a.move(n,[0,0,0],math.radians(PHASE))
    cross(n,'Nut')
    export('nut',n)

if __name__=='__main__':build(make)
