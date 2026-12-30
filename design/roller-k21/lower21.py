"""K21 removable battery carrier and vented shoe. World mm. All floors face the bed."""
from core21 import *
SHOE=[(x,y) for x in (-111,-31) for y in (-35.5,35.5)]
LEGS=[(x,y) for x in (-11,11) for y in (-34,34)]
BANDS=(-96,-54)
def make(a,export,r):
    r['inputs']+=[ref(D/'core21.py'),ref(D/'core/build.json')]
    b=a.box('Lower bridge',[-19.7,-57,30],[39.4,114,4])
    for s in (-1,1):
        def rect(n,x,y,z,l,w,h,how='join'):
            a.combine(b,a.box(n+str(s),[x,y if s>0 else -y-w,z],[l,w,h]),how)
        rect('Post ', -19.7,41,33,39.4,16,49)
        rect('Runner ', -122,31,30,107,32,4)
        rect('Outer guide ', -122,43,33,102.3,3,11)
        rect('Dock bumper ', -128,53,30,108.3,10,14)
        rect('Open rib ', -123,56,34,99,4,12,'cut')
        rect('Relief ', -99,47,29,56,5,7,'cut')
    for x,y in POINTS:
        k=str((x,y))
        z=SEAT
        bore=cylinder_z(a,'Access '+k,10.4,29,z,x,y)
        slit=a.box('First step '+k,[x-2.3,y-5.2,z-.8],[4.6,10.4,1])
        a.combine(slit,cylinder_z(a,'Limit '+k,10.4,z-1,z+1,x,y),'intersect')
        a.combine(slit,a.box('Second step '+k,[x-2.3,y-2.3,z-.6],[4.6,4.6,1]))
        a.combine(bore,slit)
        a.combine(bore,cylinder_z(a,'Shank '+k,4.5,z-.5,83,x,y))
        a.combine(b,bore,'cut')
    for x,y in SHOE:zhole(a,b,'Clamp '+str((x,y)),4.5,x,y,29,35)
    for x,y in LEGS:zhole(a,b,'S02 foot '+str((x,y)),4.5,x,y,29,35)
    export('cradle',b,POSE)
    b=a.box('Shoe sole',[-122,-25,34],[141,50,2])
    a.combine(b,a.box('Port end', [19,-25,34],[3,50,6]))
    for s in (-1,1):
        a.combine(b,a.box('Foot '+str(s),[-122,21 if s>0 else -42,34],[99,21,3.2]))
        a.combine(b,a.box('Clear case '+str(s),[-123,20 if s>0 else -25.7,36],[102,5.7,5]),'cut')
        a.combine(b,a.box('Side rail '+str(s),[-122,25.7 if s>0 else -28.1,37],[99,2.4,8]))
        for x in BANDS:
            a.combine(b,a.box('Band slot '+str((s,x)),[x-1,28.1 if s>0 else -30.5,33],[12,2.4,14]),'cut')
    for x,y in SHOE:zhole(a,b,'Shoe clamp '+str((x,y)),4.5,x,y,33,39)
    for x,w in [(-114,13),(-81,22),(-39,18),(-13,23)]:
        a.combine(b,a.box('Vent '+str(x),[x,-17,33],[w,34,5]),'cut')
    export('shoe',b,POSE)
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    author(D/'lower',make)
