"""Cut two bands of axial grip lands on a copy of the K7 drive. Preserve both ends."""
from base9 import *

def make(a,export,r):
    v=selected7()['receiver']
    read(v)
    r['inputs']+=[v,ref(D/'base9.py'),ref(K7/'base7.py'),ref(K7/'review/views.json')]
    r['params']=design()
    assert r['runtime']==load(K7/'review/views.json')['runtime']
    # Machine the profile on a separate solid. Cut chords in diametrically opposed pairs.
    body=turn(a,'Two bearing seats',[(0,89),*PROFILE[:4],*PROFILE[6:],(0,124)])
    for i in range(N//2):
        tool=a.box('Relief pair '+str(i),[-21,88,123-FLAT],[42,38,2*FLAT],i*math.tau/N)
        a.combine(body,tool,'intersect')
    # A full round pilot under the inner spacer prevents 0.60 mm radial wander.
    # Taper its ends so either bearing can slide on or off from the wheel side.
    collar=turn(a,'Spacer pilot',[(0,102.9),(16.975,102.9),(R,103.6),(R,109.4),
                               (16.975,110.1),(0,110.1)])
    a.combine(body,collar)
    old=a.import_ref('K7 receiver with threaded output',ROOT/v['path'])
    front=shifted(a.c,a,old,[0,0,0])
    a.combine(old,a.ring('Keep shoulder',44,0,55,89),'intersect')
    a.combine(front,a.ring('Keep coupling',42,0,124,150),'intersect')
    a.combine(old,body)
    a.combine(old,front)
    export('receiver',old,'inboard down')
    g=shifted(a.c,a,old,[0,0,0])
    a.combine(g,a.ring('Journal coupon',43,0,86,124),'intersect')
    export('gauge',g,'inboard down')
if __name__=='__main__':
    author(D/sys.argv[1],make)
