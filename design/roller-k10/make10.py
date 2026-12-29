"""Native pin and bench tool. Port cuts preserve the K7 thread pair and torque socket."""
from base10 import *

def profile(a,name,pts,thick):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for p,v in zip(pts,pts[1:]+pts[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',v))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    actual=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert actual in (pts,pts+pts[:1]),actual
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=thick),taper_angle_deg=0,flip=False,target_body_ids=[]))
    return a.placed(a.added(),[0,Y,123])

def make(a,export,r):
    r['inputs']+=[ref(D/'base10.py'),ref(K7/'base7.py'),ref(K7/'review/views.json')]
    r['params']=params()
    assert r['runtime']==load(K7/'review/views.json')['runtime']
    if sys.argv[1]=='lock':
        export('key',profile(a,'Release pin',pin(),TH))
        export('tool',profile(a,'Press fork',fork(),5.2))
        return
    assert sys.argv[1]=='hub'
    def opened(k):
        v=selected7()[k]
        read(v)
        r['inputs'].append(v)
        b=a.import_ref(k,ROOT/v['path'])
        a.combine(b,a.box('Enlarge '+k,[-24,Y-1.9,123-EDGE],[48,3.8,2*EDGE]),'cut')
        return b
    export('nut',opened('nut'))
    b=opened('receiver')
    a.combine(b,turn(a,'Finish journal',[(R,89),(19,89),(19,124),(R-.8,124),(R,123.2)]),'cut')
    export('receiver',b,'inboard down')
    def crop(name,start):
        copy=shifted(a.c,a,b,[0,0,0])
        a.combine(copy,a.ring(name,44,0,start,149),'intersect')
        return copy
    export('coupon',crop('Combined coupon',86),'inboard down')
    stub=crop('Lock only',120.5)
    a.combine(stub,a.ring('Substitute inner race',41,0,120.5,124))
    export('stub',stub,'inboard down')

if __name__=='__main__':author(D/sys.argv[1],make)
