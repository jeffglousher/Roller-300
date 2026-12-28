"""External fixture references only. Dimensions in mm, z=54 under the production spine."""
from trial import *

def baseplate(a):
    b=a.box('Base stock',[-75,-122,42],[150,287,12])
    for x in (-14,14):
        for y in (17,78):
            a.zhole(b,'Driver relief '+str((x,y)),14,x,y,41,55)
    for x in (-54,54):
        for y in (-50,50):
            a.zhole(b,'External clamp '+str((x,y)),7,x,y,41,55)
    return b

def strap(a):
    b=a.box('Strap stock',[-66,42,69],[132,16,8])
    for x in (-54,54):
        a.zhole(b,'M6 through '+str(x),7,x,50,68,78)
    return b

def clamp(a):
    # Through stud for stock and nominal room for a head, washer and nut at the ends.
    b=cylinder_z(a,'External M6',6,33,87,54,50)
    for i,z in enumerate((34,77)):
        a.combine(b,cylinder_z(a,'Clamp hardware '+str(i),14,z,z+8,54,50))
    return b

def jig(a,export,r):
    r['inputs'].append(ref(BENCH/'trial.py'))
    export('plate',baseplate(a),None)
    export('strap',strap(a),None)
    export('fastener-space',clamp(a),None)

def stock():
    r=load(BENCH/'stock/build.json')
    assert r['status']=='replayed'
    return {k:v['step']for k,v in r['parts'].items()}

def shifted(c,a,b,xyz):
    c.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(zip('xyz',xyz)),
           rotation=[0,0,0,1],pivot=dict(x=0,y=0,z=123)))
    return a.added()

def layout():
    return {'ear':[(0,0,0),(10,0,0),(0,0,-49),(10,0,-49)],
            'hold':[(0,0,0),(-28,0,0),(0,61,0),(-28,61,0)],
            'strap':[(0,0,0),(0,-100,0)],
            'fastener-space':[(0,0,0),(-108,0,0),(0,-100,0),(-108,-100,0)]}

if __name__=='__main__':
    assert sys.argv[1]=='stock' and __debug__
    author(BENCH/'stock',jig)
