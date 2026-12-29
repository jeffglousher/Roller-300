"""Bench assembly and print poses. Compressed pin is an illustration only."""
from plates10 import *
from travel10 import factor
def profile(a,name,pts,thick):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xz')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for p,v in zip(pts,pts[1:]+pts[:1]):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',v))})
    a.call('sketch_finish',{})
    sk=json.loads(a.call('cad_project_model',{})['value'])['sketches'][-1]
    actual=[(e['position']['x'],e['position']['y'])for _,e in sk['snapshot']['entities']if e['type']=='point']
    assert len(actual) in (len(pts),len(pts)+1) and max(math.dist(p,q)for p,q in zip(actual,pts+pts[:1]))<1e-4,actual
    a.call('solid_extrude',dict(sketch_name=name,profile_indices=[0],operation='new_body',
           extent=dict(type='symmetric',distance=thick),taper_angle_deg=0,flip=False,target_body_ids=[]))
    return a.placed(a.added(),[0,Y,123])
def closed():
    upper_pts=upper()
    pts=[(x,round(z-(BARB-THROAT)*factor(-x),5))for x,z in upper_pts]
    # Linear chord approximation of active portions for the service view.
    pts.insert(4,(ROOT_X,HALF))
    pts.insert(5,(-6.,3.567))
    pts.insert(-1,(-6.,1.117))
    allpts=pts+pin()[len(upper_pts):-len(upper_pts)]+[(x,-z)for x,z in reversed(pts)]
    t=math.radians(28)
    return [(round(x*math.cos(t)-z*math.sin(t),6),round(x*math.sin(t)+z*math.cos(t),6)) for x,z in allpts]
def bench():
    out=D/'bench'
    out.mkdir()
    path=out/'K10-coupons.limo'
    dest=out/'views.json'
    files=refs10()
    order='coupon bearing1 inner bearing2 liner_contact wheel-center nut key'.split()
    r=receipt(__file__)|dict(files={k:files[k]for k in order+['tool','liner']},inputs=[ref(D/f)for f in ('base10.py','make10.py','plates10.py','travel10.py','print/plates.json')],ids={})
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            ids=r['ids']
            COLORS.update(coupon=(248,174,51),key=(238,75,63),tool=(52,175,158),nut=(54,105,179),
                          closed=(246,111,72),tread=(164,109,207))
            def paint(k,b):
                decorate(c,{'liner':'tread','liner_contact':'tread','wheel-center':'wheel'}.get(k,k),b)
            for k,v in r['files'].items():
                read(v)
                ids[k]=a.import_ref(k,ROOT/v['path'])
                paint(k,ids[k])
            def scene(name,parts,pos,target,offsets=None):
                view(c,name,[ids[k] for k in parts],pos,target,{ids[k]:v for k,v in (offsets or {}).items()})
            scene('01 Installed bench coupon',order,[128,218,180],[0,116,123])
            scene('02 Assembly order',order,[245,257,225],[0,157,123],
                  {k:[0,y,0] for k,y in zip(order,[-46,0,14,28,64,88,120,158])})
            scene('03 Single inner spacer',order[:4],[167,170,203],[0,116,123],
                  dict(bearing1=[0,40,0],inner=[0,53,0],bearing2=[0,66,0]))
            scene('04 Offer fork',['key','nut','tool'],[0,260,123],[-10,144,123],dict(tool=[-10,0,0]))
            b=profile(a,'Squeeze illustration',closed(),TH)
            a.move(b,[0,0,0],math.radians(28))
            ids['closed']=b
            paint('closed',b)
            scene('05 Push both tips together',['closed','nut','tool'],[0,260,123],[-10,144,123],
                  dict(tool=[PUSH,0,0],closed=[PUSH,0,0]))
            scene('06 Withdraw pin',['key','nut'],[0,260,123],[30,144,123],dict(key=[STROKE,0,0]))
            scene('07 Pin grips',['key','tool'],[-38,247,170],[-8,144,123],dict(tool=[-9,0,0]))
            layout=LAYOUTS|{'03-liner':[('liner',128,128)]}
            for i,(n,positions)in enumerate(layout.items()):
                bed=[]
                for k,x,y in positions:
                    name='inner'if k=='short-inner'else k
                    b=shifted(c,a,ids[name],[0,0,0])
                    ids['print '+k]=b
                    inboard=source()[k]['pose']=='inboard down'
                    theta=math.pi/2 if inboard else -math.pi/2
                    with zipfile.ZipFile(ROOT/load(PR/'plates.json')['plates'][k]['project']['path'])as z:
                        doc=ET.fromstring(z.read(XML))
                        m=list(map(float,doc.find('{*}build')[0].get('transform').split()))
                    c.call('solid_move_copy',dict(body_ids=[b],copy=False,pivot=dict(x=0,y=0,z=0),
                           rotation=[math.sin(theta/2),0,0,math.cos(theta/2)],
                           translation=dict(x=m[9]+x-128,y=m[10]+y-128,z=m[11])))
                    paint(name,b)
                    bed.append(b)
                view(c,'0'+str(i+8)+' '+n if i<2 else '10 '+n,bed,
                     [206,-25,290]if i==0 else [246,-48,212],[128,128,12])
            c.call('recall_named_view',dict(name='01 Installed bench coupon'))
            raw=json.loads(c.call('cad_project_model',{})['value'])
            c.call('project_set_visibility',raw['visibility']|dict(hidden_sketch_names=[s['name']for s in raw['sketches']]))
            doc=json.loads(a.save(path))
            r.update(model=ref(path),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
            c.call('cad_new_project',{})
            replay(c,path)
            r['poses']={str(v['id']):v for v in a.bodies() if v['triangle_count']}
            assert set(map(int,r['poses']))==set(ids.values())
        for v in r['files'].values():read(v)
        finish(r)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='incomplete',error=str(e)[:400])
        raise
    finally:save(dest,r)
    show(path,out,list(enumerate(['built','order','bearing','offer','push','pull','pair','first','second','liner'])))
if __name__=='__main__':bench()
