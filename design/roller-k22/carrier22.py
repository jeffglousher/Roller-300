"""K22 single-piece lower carrier. X forward, Y left and Z up, world millimetres."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'roller-k21'))
from assembly21 import *
K21=D
D=Path(__file__).resolve().parent
K=load(K21/'review/views.json')
G=load(K21/'guard/build.json')
BANDS=(-96,-54)
GATE=[(-111,y)for y in (-35.5,35.5)]
def make(a,export,r):
    r['inputs']+=[ref(K21/k)for k in ('core21.py','lower21.py','review/views.json','guard/build.json')]
    # One support plane on the bed. Keep K21 post seats, S02 lands and the gate.
    b=a.box('Four millimetre foot',[-19.7,-57,30],[39.4,114,4])
    a.combine(b,a.box('Integral floor',[-122,-25,30],[144,50,6]))
    a.combine(b,a.box('Low plug end',[19,-25,35],[3,50,4]))
    for s in (-1,1):
        def rect(n,x,y,z,l,w,h,how='join'):
            a.combine(b,a.box(n+str(s),[x,y if s>0 else -y-w,z],[l,w,h]),how)
        rect('Post ', -19.7,41,33,39.4,16,49)
        rect('Band rail ', -122,22,30,102.3,12.5,6)
        rect('Cheek ', -122,25.7,35,99,2.8,10)
        rect('Gate land ', -122,28.5,30,20,26.5,7.2)
        rect('Dock rail ', -128,53,30,108.3,10,14)
        rect('Root ', -30,34,30,10.3,21,4)
        # A full-depth flat outer bumper with outer contact and a top-open pocket.
        rect('Rib channel ', -121,56,34,92,4,12,'cut')
        for x in BANDS:
            rect('Strap '+str(x)+' ',x-1.5,28.5,29,13,3,9,'cut')
    for x,w in [(-114,12),(-80,20),(-38,48)]:
        a.combine(b,a.box('Open vent '+str(x),[x,-17,29],[w,34,9]),'cut')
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
    for x,y in GATE:zhole(a,b,'Gate '+str((x,y)),4.5,x,y,29,39)
    for x,y in LEGS:zhole(a,b,'S02 foot '+str((x,y)),4.5,x,y,29,35)
    view(a.c,'Tray from rear',[b],[-260,178,218],[-54,0,50])
    view(a.c,'Plate face',[b],[-205,-117,-198],[-54,0,50])
    export('carrier',b,POSE)
def bands(a,export,r):
    r['inputs']+=[ref(D/'carrier/build.json')]
    for x in BANDS:
        b=a.box('Webbing '+str(x),[x,-30.4,29.2],[10,60.8,51.6])
        a.combine(b,a.box('Interior '+str(x),[x-1,-29.6,30],[12,59.2,50]),'cut')
        export('band'+str(x),b,None)
def parts():
    return {k:v for folder in ('carrier','bands')for k,v in load(D/folder/'build.json')['parts'].items()}
def files():
    return {k:m for k,m in K['files'].items()if k not in ('cradle','shoe') and not k.startswith('shoe-fix')}|{k:v['step']for k,v in (G['parts']|parts()).items()}
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==K['runtime'] and K['files']==selected21()
    for name in sys.argv[1:]:
        sys.argv[1]=name
        author(D/name,{'carrier':make,'bands':bands}[name])
