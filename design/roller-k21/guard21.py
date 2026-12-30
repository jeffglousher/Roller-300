"""Removable rear gate for a disconnected dummy only. Covers the charge face."""
from assembly21 import *
from lid17 import plate
def make(a,export,r):
    r['inputs']+=[ref(D/'core21.py'),ref(D/'lower21.py'),ref(D/'lower/build.json')]
    # Cut from one flat section. Each arm rests on a rear shoe wing.
    b=plate(a,'Dummy stop',[(-135.,-38.),(-132.,-41.),(-106.,-41.),(-104.,-39.),(-104.,-31.),
          (-106.,-29.),(-128.8,-29.),(-128.8,29.),(-106.,29.),(-104.,31.),(-104.,39.),(-106.,41.),
          (-132.,41.),(-135.,38.)],37.2,45.2)
    for y in (-35.5,35.5):
        zhole(a,b,'Rear stop '+str(y),4.5,-111,y,37,46)
    export('gate',b,POSE)
    for name,y in [('right',-35.5),('left',35.5)]:
        x=-111
        b=cylinder_z(a,name+' bolt',4,26,46,x,y)
        a.combine(b,cylinder_z(a,name+' head',7,46,50,x,y))
        a.combine(b,cylinder_z(a,name+' washer',9,45.2,46,x,y))
        a.combine(b,nut(a,name+' nut',x,y,30))
        export('gate-'+name,b,None)
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    author(D/'guard',make)
