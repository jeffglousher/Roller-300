"""K30. Native twin frame and reversible six-screw lid. World Z123 split, mm."""
import base64
import json
import math
import sys
from pathlib import Path

D=Path(__file__).resolve().parent
K29=D.parent/'roller-k29'
K28=D.parent/'roller-k28'
sys.path.insert(0,str(K29))
from lid29 import k, SEATS, START, END, RELIEF, holes
from k14 import edges, shifted, rotate
from roof15 import prism
from proof20 import nut

F=D/'review'
BASE=k.load(K29/'review/views.json')
STATIONS=[(x,y,132.8,118.4) for x,y in
          [(18.5,19),(-18.5,19),(35,87.65),(-35,87.65),(35,119.65),(-35,119.65)]]
KEY_X=34.5
KEY_Y=104.
GX=.12
GY=.14
OFFSET=.22
MOTOR=10.08

def preflight():
    assert __debug__ and k.runtime_receipt()==BASE['runtime']
    assert BASE['model']['sha256']=='d2f57c04e3e28af14009d8b2cf1eee1c464f637eee8880069c42219fd5ee6add'
    assert len(BASE['views'])==52 and SEATS==[(83,93.8),(113.5,124.3)]
    doc=k.native(BASE['model'])
    assert k.read(k.old.FILES['strap'])==base64.b64decode(doc['body_features'][35]['data_base64'])
    return doc

def roof(a,name,r,lo,hi,limit=None):
    # Sketch in cross-section. Close each tangent pair with a six mm bridge.
    t=math.sqrt(2)*r
    h=t-3 if limit is None else limit
    p=[(-t/2,-t/2),(-t+h,-h),(t-h,-h),(t/2,-t/2)]
    v=prism(a,name+' flats',p,lo,hi)
    a.combine(v,a.ring(name+' arc',2*r,0,lo,hi))
    return v

class ExactMaker(k.Maker):
    def call(self,name,args):
        val=super().call(name,args)
        if name=='sketch_begin':
            super().call('sketch_set_grid_snap',dict(enabled=False))
        return val

def slot(a,b,x,y,top,depth=True):
    label='Nut '+str((x,y))
    if depth:
        a.zhole(b,label+' M4',4.5,x,y,111,124)
    else:
        a.zhole(b,label+' tie',4.5,x,y,81,90.6)
    t=nut(a,label,x,y,top,7.4,3.8)
    a.combine(t,a.box(label+' entry',[x if x>0 else x-16,y-3.7,top-3.8],[16,7.4,3.8]))
    # First bridge the slot transversely on both sides of the screw.
    # Then close the remaining pair of strips before printing the round tip relief.
    a.combine(t,a.box(label+' bridge',[x-2.3,y-3.7,top-4],[4.6,7.4,.4]))
    a.combine(t,a.box(label+' square',[x-2.3,y-2.3,top-4.2],[4.6,4.6,.6]))
    a.combine(b,t,'cut')

def lug(a,side):
    x=side*KEY_X
    t=a.box('Locator '+str(side),[x-3.5,KEY_Y-7,119.8],[7,14,4])
    ids=edges(a,t,lambda x,y,z:abs(z+3.2)<.0001)
    assert len(ids)==4
    a.call('solid_chamfer',dict(body_id=t,edge_ids=ids,distance=1,tangent_chain=False))
    return t

def lower(a):
    b=a.box('Motor bed',[-25.5,0,82],[51,56.9,41])
    a.combine(b,a.box('Coupling',[-31,56.9,82],[62,START-56.9,41]))
    a.combine(b,a.box('Bearing block',[-41.5,START,82],[83,END-START,41]))
    def cut(name,x,lo,hi,z):
        a.combine(b,a.box(name,[-x,lo,z],[2*x,hi-lo,130-z]),'cut')
    cut('Cable',12,-1,6,86)
    cut('Case',MOTOR,5,48.5,93)
    # Span between both side rails. A split floor left two free edges.
    cut('Ear',10.6,31,34,84.85)
    # Clear the entire vertical drop, including the adapter mounted to the servo.
    # Short radius then two tangents terminate at the original parking stop height.
    a.combine(b,roof(a,'Parking stop',14.6,42,56.9,16.3),'cut')
    a.combine(b,roof(a,'Hub',21,56.9,START),'cut')
    a.combine(b,roof(a,'Shoulders',25.5,START,END),'cut')
    for i,(lo,hi) in enumerate(SEATS):
        a.combine(b,roof(a,'6907 pocket '+str(i),27.6,lo,hi),'cut')
    for s in (-1,1):
        x=s*KEY_X
        a.combine(b,a.box('Recess '+str(s),[x-3.5-GX,KEY_Y-7-GY,119.4],
                          [7+2*GX,14+2*GY,5]),'cut')
        slot(a,b,s*11,49,89.8,False)
    for x,y,z,seat in STATIONS:
        slot(a,b,x,y,seat)
    a.combine(b,rotate(a.c,a,b))
    return b

def crown(a,p):
    a.bore(p,'Clear hub and spacer',51,79,129)
    for i,(lo,hi) in enumerate(SEATS):
        # A horizontal capsule preserves the vertical limit without using the
        # bearing to force the lid into lateral registration.
        lo,hi=lo-RELIEF,hi+RELIEF
        for dx in (-OFFSET,OFFSET):
            a.bore(p,'Race '+str((i,dx)),55.2,lo,hi,x=dx)
        a.combine(p,a.box('Crown tangent '+str(i),[-OFFSET,lo,123],[2*OFFSET,hi-lo,27.6]),'cut')

def upper(a,sweep=False):
    z=284 if sweep else 154
    def box(label,x,lo,hi,bottom):
        return a.box(label,[-x,lo,bottom],[2*x,hi-lo,z-bottom])
    b=box('Bearing cover',41.5,START,END,123)
    crown(a,b)
    a.combine(b,box('Coupling roof',31,56.9,START,144))
    a.combine(b,box('Case roof',25.5,.4,56.9,144))
    a.combine(b,box('Case contact',11.5,12,26,133.5))
    for s in (-1,1):
        for name,x,w,lo,hi in [('Case',10.8,25.5,.4,42),('Input',14.8,25.5,42,56.9),
                               ('Hub',21.6,31,56.9,START)]:
            a.combine(b,a.box(name+' rail '+str(s),[x if s>0 else -w,lo,123],[w-x,hi-lo,22]))
        a.combine(b,lug(a,s))
    a.combine(b,a.box('Lead opening',[-12,-1,122],[24,7,z-120]),'cut')
    if not sweep:
        holes(a,b,STATIONS)
    return b

def strap(a):
    b=a.import_step('M4 stack',k.ROOT/k.old.FILES['strap']['path'])
    a.move(b,[2,0,-10.2])
    return b

def build(name):
    preflight()
    dest=D/name
    assert not dest.exists()
    with k.NativeCadClient(timeout_seconds=220) as c:
        c.call('cad_new_project',{})
        a=ExactMaker(c)
        b={'frame':lower,'lid':upper,'strap':strap}[name](a)
        assert a.ids=={b}
        dest.mkdir()
        pose=None if name=='strap' else 'assembly Z up'
        rows={name:a.output(dest,name,b,pose)}
        eye,center=([147,172,289],[0,0,106]) if name=='frame' else (
            ([110,153,-43],[0,65,135]) if name=='lid' else ([53,45,157],[18.5,19,123]))
        start='01 '+name
        k.view(c,start,[b],eye,center)
        if name=='frame':
            half=shifted(c,a,b,[0,0,0])
            a.combine(half,a.box('Cut from twin',[-55,0,45],[110,140,130]),'intersect')
            rows['frame-coupon']=a.output(dest,'frame-coupon',half)
            k.view(c,'02 Grooves and screw seats',[half],[0,242,137],[0,91,99])
            k.view(c,'03 Split face',[half],[53,136,253],[0,68,102])
        elif name=='lid':
            k.view(c,'02 Flat roof',[b],[110,160,270],[0,65,137])
        c.call('recall_named_view',dict(name=start))
        path=dest/(name+'.limo')
        doc=json.loads(a.save(path))
        poses=a.bodies()
        if name=='lid':
            for prefix in ('Washer','Limit','Shank'):
                for i,(x,y,z,seat) in enumerate(STATIONS):
                    sk,=[s for s in doc['sketches'] if s['name']==prefix+' '+str(i)]
                    assert sk['snapshot']['entities'][0][1]['center']==dict(x=x,y=y)
    with k.NativeCadClient(timeout_seconds=220)as c:
        k.open_model(c,k.native(k.ref(path)))
        replay=json.loads(c.call('cad_project_model',{})['value'])
        for key in ('views','body_features','document','extrudes','sketches'):
            assert replay[key]==doc[key],key
        assert k.Maker(c).bodies()==poses
    preflight()
    k.save(dest/'build.json',dict(model=k.ref(path),parts=rows,poses=poses,runtime=BASE['runtime'],
           features=len(doc['document']['history']['features']),views=[q['name']for q in doc['views']],
           script=k.ref(Path(__file__)),source=BASE['model'],replayed=True))
    print(name,'replayed',len(doc['body_features']),flush=True)

def parts():
    out={n:BASE['stock'][n]for n in ('liner','cushion')}
    for name in ('frame','lid','strap'):
        rec=k.load(D/name/'build.json')
        assert rec['replayed'] and rec['source']==BASE['model'] and rec['runtime']==BASE['runtime']
        k.read(rec['model'])
        k.read(rec['script'])
        out.update(rec['parts'])
    for p in out.values():
        k.read(p['step'])
        if 'stl' in p:
            k.read(p['stl'])
    return out

if __name__=='__main__':
    for name in sys.argv[1:]:
        build(name)

