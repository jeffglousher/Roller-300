"""Reuse the integrated chassis, including the arm windows. Locate arches before clamping."""
from seats38 import *

F=D/'chassis'
GAP=.16
SPAN=.48
HALF=5.
DEPTH=2.4
TIP=.4
X=51.


def toe(a,sign,slot):
    # Section in Y/Z, extruded across X. Arch builds in -Y from its outer face.
    # The outer end grows at 45 degrees. The socket opens upward throughout.
    width=HALF+((SPAN if sign==1 else GAP) if slot else 0)
    dy=GAP if slot else 0
    depth=DEPTH+(TIP if slot else 0)
    y0,y1=71-dy,80.4+dy
    p=[(y0,-depth),(y1-depth,-depth),(y1,0)]
    p.extend([(y1,1),(y0,1)])
    label=('Socket ' if slot else 'Foot ')+str(sign)
    t=h.prism(a,label,p,-width,width)
    a.call('solid_move_copy',dict(body_ids=[t],copy=False,translation=dict(x=sign*X,y=0,z=0),
           rotation=[0,0,math.sqrt(.5),math.sqrt(.5)],pivot=dict(x=0,y=0,z=123)))
    return t


def build():
    seats=k.load(P/'seats.json')
    assert seats['sources']==sources() and seats['radius']==R
    doc=k.native(B['model'])
    imp,=[t for t in doc['body_features'] if t['type']=='import_step']
    assert base64.b64decode(imp['data_base64'])==k.read(SRC['frame']['parts']['frame']['step'])
    imp.update(file_name='K38 beam.step',
               data_base64=base64.b64encode(k.read(seats['frame']['parts']['frame']['step'])).decode())
    F.mkdir()
    with k.NativeCadClient(timeout_seconds=220) as c:
        k.open_model(c,doc)
        a=h.ExactMaker(c)
        b,u=[B['parts'][n]['body'] for n in ('base','arch')]
        a.ids={b,u}
        assert a.ids=={v['id']for v in a.bodies()}
        for s in (-1,1):
            x=44 if s==1 else -59
            # Extend towards the lid, away from the side-loaded nuts.
            a.combine(u,a.box('Upper landing '+str(s),[x,67,123],[15,13,10]))
            a.combine(u,toe(a,s,False))
            pad=a.box('Lower landing '+str(s),[x,67,111],[15,13,12])
            for t in (h.rotate(c,a,pad),pad):
                a.combine(b,t)
            recess=toe(a,s,True)
            for t in (h.rotate(c,a,recess),recess):
                a.combine(b,t,'cut')
        assert a.ids=={b,u}
        parts=dict(base=a.output(F,'base',b,'assembly Z up'),arch=a.output(F,'arch',u,'outboard down'),
                   lid=seats['lid']['parts']['lid'])
        k.view(c,'05 Registration before clamping',[b,u],[-131,181,189],[-25,72,127],{u:[0,0,16]})
        k.view(c,'06 Arch feet',[u],[-133,1,51],[-18,72,130])
        k.view(c,'07 Seated arch',[b,u],[139,186,172],[0,68,121])
        c.call('recall_named_view',dict(name='05 Registration before clamping'))
        path=F/'Chassis.limo'
        saved=json.loads(a.save(path))
        assert saved['views'][:4]==doc['views']
        poses=a.bodies()
    reopen(path,saved,poses)
    assert seats['sources']==sources()
    k.save(F/'build.json',dict(model=k.ref(path),parts=parts,replayed=True,poses=poses,
           features=len(saved['document']['history']['features']),views=[s['name']for s in saved['views']],
           seats=k.ref(P/'seats.json'),sources=seats['sources'],runtime=seats['runtime'],script=k.ref(Path(__file__))))
    print('Reopened',poses,flush=True)


if __name__=='__main__':
    build()
