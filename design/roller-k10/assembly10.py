"""Preserve the K9 assembly views, with the outer spacers omitted."""
from base10 import *
COLORS.update(key=(235,75,64),nut=(54,105,169))

def positions(k):
    x,y,*_=stations[k]
    return [(xi-x,yi-y,0)for xi,yi in locations(k)]

def assemble(folder):
    assert __debug__
    folder.mkdir()
    path=folder/'Roller-300-K10.limo'
    dest=folder/'views.json'
    r=receipt(__file__)|dict(files=selected10(),inputs=[ref(D/'base10.py'),ref(K9/'review/views.json')],left={},right={},singles={})
    try:
        with NativeCadClient(timeout_seconds=270) as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            l,h,s=r['left'],r['right'],r['singles']
            def add(k):
                v=r['files'][k]
                read(v)
                return a.import_ref('K10 '+k,ROOT/v['path'])
            def pair(k,b):
                l[k]=b
                h[k]=rotate(c,a,b) if k!='servo' else add('opposite')
            for k in r['files']:
                if k in ('opposite','tread','liner','thread'):continue
                b=add(k)
                if k in ('frame','frame-coupon','wheel-center'):s[k]=b
                elif k=='trim':
                    for i in range(4):pair(k+'.'+str(i),a.pattern(b,i*math.pi/2) if i else b)
                elif k in ('strap','saddle'):
                    for i,xyz in enumerate(positions(k)):pair(k+'.'+str(i),shifted(c,a,b,xyz) if i else b)
                else:pair(k,b)
            def role(k):return k.split('.')[0]
            def coat(k,b):
                key=role(k)
                if key in ('cushion_contact','liner_contact','tread_contact'):
                    COLORS['tread']={'cushion_contact':(217,74,112),'liner_contact':(147,110,228),'tread_contact':(42,55,70)}[key]
                    key='tread'
                key={'frame':'spine','frame-coupon':'spine','wheel-center':'wheel','servo-keeper':'bridge',
                    'keeper-in':'cap','keeper-out':'cap'}.get(key,key)
                decorate(c,key,b)
            for group in [l,h,s]:
                for k,b in group.items():coat(k,b)
            full=[s['frame'],*l.values(),*h.values()]
            drive={k:v for k,v in l.items()if role(k) not in ('trim','wheel','tread_contact','rim-ring')}
            crop=[s['frame-coupon'],*drive.values(),s['wheel-center']]
            bare=[s['frame-coupon'],*[b for k,b in drive.items() if role(k) not in ('strap','saddle','keeper-in','keeper-out','servo-keeper')],s['wheel-center']]
            assert len(a.ids)==len(full)+2 and a.ids==set(full+crop)
            assert len(full)==53 and len(crop)==21
            assert not {'liner','axle','tread'} & set(l)
            home='01 Integrated Roller'
            view(c,home,full,[405,250,326],[0,0,116])
            view(c,'02 Production frame',[s['frame']],[300,168,300],[0,0,88])
            view(c,'03 Center plane cut',crop,[222,180,211],[0,64,99])
            view(c,'04 Seats and coupling',bare,[245,135,256],[0,75,107])
            view(c,'05 Keepers lifted',crop,[266,194,210],[0,66,121],
                 {b:[0,0,75 if role(k)in ('strap','saddle') else 40]for k,b in drive.items()if role(k) in ('strap','saddle','keeper-in','keeper-out','servo-keeper')})
            order=dict(servo=-54,donor=-44,cushion_contact=-23,receiver=0,liner_contact=86,
                       bearing1=64,inner=71,bearing2=78)
            offsets={b:[0,order[k],0]for k,b in drive.items() if k in order}
            offsets[s['wheel-center']]=[0,115,0]
            view(c,'06 Coupling and bearing order',offsets.keys(),[337,242,258],[0,96,123],offsets)
            view(c,'07 External pull after nut removal',[b for b in crop if b not in (drive['key'],drive['nut'])],[254,225,216],[0,84,110],{s['wheel-center']:[0,72,0]})
            view(c,'08 Side nut access',crop,[220,110,140],[0,68,124])
            view(c,'09 Both drives without rims',[s['frame'],*drive.values(),*[h[k] for k in drive]],[327,215,287],[0,0,112])
            view(c,'10 Actual crop',[s['frame-coupon']],[207,171,247],[0,64,93])
            view(c,'11 Wheel hardware',[l[k]for k in l if role(k)in ('wheel','trim','rim-ring','tread_contact')],
                [214,511,285],[0,128,123],{b:[0,43 if role(k)=='trim' else 22,0] for k,b in l.items() if role(k)in ('trim','rim-ring')})
            detail=[drive['receiver'],drive['liner_contact'],s['wheel-center'],drive['nut'],drive['key']]
            view(c,'12 Cross lock',detail,[-54,217,148],[0,138,123])
            view(c,'13 Sideways first',detail,[54,256,150],[12,131,123],
                 {drive['key']:[50,0,0]})
            view(c,'14 Printed thread',[drive['receiver'],drive['nut']],[70,179,165],[0,117,123],
                 {drive['nut']:[0,33,0]})
            view(c,'15 Shoulder engagement',[drive['key'],drive['nut']],[0,228,123],[0,144,123])
            view(c,'16 Flat split pin',[drive['key']],[-34,232,163],[0,144,123])
            view(c,'17 Pin through stud',[drive['receiver'],drive['key']],[48,209,156],[0,139,123])
            view(c,'18 Release order',[drive['receiver'],drive['nut'],drive['key']],[119,237,178],[13,137,123],
                 {drive['key']:[50,0,0],drive['nut']:[0,33,0]})
            view(c,'19 Pinch access',[drive['key'],drive['nut']],[-96,208,135],[0,140,123])
            view(c,'20 Seated head',[drive['key'],drive['nut']],[78,209,137],[0,141,123])
            view(c,'21 One piece journal',[drive['receiver']],[142,174,160],[0,106,123])
            view(c,'22 Wheel coupling',detail,[189,194,171],[0,126,123],
                 {drive['key']:[53,76,0],drive['nut']:[0,80,0],drive['liner_contact']:[0,32,0],
                  s['wheel-center']:[0,51,0]})
            view(c,'23 Shoulder and seats',[drive[k] for k in ('receiver','bearing1','bearing2','inner','liner_contact')]+[s['wheel-center'],drive['nut'],drive['key']],
                 [202,177,160],[0,108,123])
            view(c,'24 Torque socket',[s['wheel-center'],drive['liner_contact'],drive['nut']],
                 [-76,45,169],[0,128,123],{drive['liner_contact']:[0,-22,0],drive['nut']:[0,27,0]})
            rings=[drive[k] for k in ('bearing1','bearing2')]
            bench=[drive['receiver'],*rings,drive['inner']]
            offsets={drive[k]:[0,y,0] for k,y in dict(bearing1=42,inner=54,bearing2=66).items()}
            view(c,'25 Two seat assembly',bench,[207,230,204],[0,121,123],offsets)
            view(c,'26 Inner ring stops',[drive['receiver'],*rings,drive['inner'],s['wheel-center'],drive['nut'],drive['key']],
                 [179,125,168],[0,103,123])
            shell=[s['frame-coupon'],*rings,drive['keeper-in'],drive['keeper-out'],
                   *[v for k,v in drive.items() if role(k)=='saddle']]
            view(c,'27 Outer ring retention',shell,[154,217,207],[0,88,112])
            view(c,'28 Cap removal',shell,[158,242,235],[0,87,125],
                 {v:[0,0,75 if role(k)=='saddle' else 40] for k,v in drive.items() if role(k) in ('saddle','keeper-in','keeper-out')})
            view(c,'29 Shaft fit',[drive['receiver']],[119,143,205],[0,104,123])
            c.call('recall_named_view',dict(name=home))
            doc=json.loads(a.save(path))
            r.update(model=ref(path),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
            save(dest,r)
            c.call('cad_new_project',{})
            replay(c,path)
            p={v['id']:v for v in a.bodies()}
            assert set(p)==a.ids and all(v['triangle_count']for v in p.values())
            r['poses']={str(k):v for k,v in p.items()}
        finish(r)
        for v in r['files'].values():read(v)
        r['status']='replayed'
        print('features',r['features'],'bodies',len(p),'views',len(r['views']),flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:420])
        raise
    finally:save(dest,r)
    show(path,folder,[(0,'roller'),(2,'drive'),(15,'pin'),(18,'nose'),(24,'stack'),(27,'caps'),(28,'journal')])

if __name__=='__main__':assemble(D/sys.argv[1])
