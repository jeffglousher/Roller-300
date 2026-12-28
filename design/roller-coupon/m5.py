"""M5 installed assembly and its exact half-frame review configuration."""
from frame import *
from fixture import shifted

def selected():
    s=files()
    items={k:s[k] for k in ('servo opposite donor receiver cushion_contact liner_contact axle inner outer bearing1 bearing2 wheel tread_contact rim-ring trim').split()}
    for folder,names in [('integral','frame servo-keeper'),('caps','keeper-in keeper-out M4 M5'),
                         ('half','frame-coupon'),('cuts','wheel-center')]:
        d=load(C/folder/'build.json')
        assert d['status']=='replayed'
        for k in names.split():items[k]=d['parts'][k]['step']
    return items

def positions(k):
    return [(0,0,0),(-29.9,0,0)] if k=='M4' else [(0,0,0),(-73,0,0),(0,22,0),(-73,22,0)]

def assemble(folder):
    assert __debug__
    folder.mkdir()
    path=folder/'Roller-300-M5.limo'
    dest=folder/'views.json'
    r=receipt(__file__)|dict(files=selected(),left={},right={},singles={})
    try:
        with NativeCadClient(timeout_seconds=270) as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            l,h,s=r['left'],r['right'],r['singles']
            def add(k):
                v=r['files'][k]
                read(v)
                return a.import_ref('M5 '+k,ROOT/v['path'])
            def pair(k,b):
                l[k]=b
                h[k]=rotate(c,a,b) if k!='servo' else add('opposite')
            for k in r['files']:
                if k=='opposite':continue
                b=add(k)
                if k in ('frame','frame-coupon','wheel-center'):s[k]=b
                elif k=='trim':
                    for i in range(6):pair(k+'.'+str(i),a.pattern(b,i*math.pi/3) if i else b)
                elif k in ('M4','M5'):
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
            bare=[s['frame-coupon'],*[b for k,b in drive.items() if role(k) not in ('M4','M5','keeper-in','keeper-out','servo-keeper')],s['wheel-center']]
            assert len(a.ids)==len(full)+2 and a.ids==set(full+crop)
            home='01 Integrated Roller'
            view(c,home,full,[405,250,326],[0,0,116])
            view(c,'02 Production frame',[s['frame']],[300,168,300],[0,0,88])
            view(c,'03 Center plane cut',crop,[222,180,211],[0,64,99])
            view(c,'04 Seats and coupling',bare,[245,135,256],[0,75,107])
            view(c,'05 Keepers lifted',crop,[266,194,210],[0,66,121],
                 {b:[0,0,75 if role(k)in ('M4','M5') else 40]for k,b in drive.items()if role(k) in ('M4','M5','keeper-in','keeper-out','servo-keeper')})
            order=dict(servo=-54,donor=-44,cushion_contact=-23,receiver=0,liner_contact=26,
                       bearing1=39,inner=46,outer=46,bearing2=55)
            offsets={b:[0,order[k],0]for k,b in drive.items() if k in order}
            offsets[s['wheel-center']]=[0,115,0]
            view(c,'06 Coupling and bearing order',offsets.keys(),[337,242,258],[0,96,123],offsets)
            view(c,'07 External pull after nut removal',[b for b in crop if b!=drive['axle']],[254,225,216],[0,84,110],{s['wheel-center']:[0,64,0]})
            view(c,'08 Underside lock access',crop,[211,164,-43],[0,68,82])
            view(c,'09 Both drives without rims',[s['frame'],*drive.values(),*[h[k] for k in drive]],[327,215,287],[0,0,112])
            view(c,'10 Actual crop',[s['frame-coupon']],[207,171,247],[0,64,93])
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
    show(path,folder,[(0,'roller'),(1,'frame'),(2,'coupon'),(3,'open'),(5,'coupling'),(9,'cut')])

if __name__=='__main__':assemble(C/sys.argv[1])
