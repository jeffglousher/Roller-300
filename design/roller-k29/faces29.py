"""Extract contact-plane edge polylines from installed Limo CAD. All XY pairs are mm."""
from lid29 import k, D, K28, parts, preflight, Path
from parts28 import OLD


def read_plane(a,body,z):
    obj,=[b for b in a.call('solid_scene',{})['bodies']if b['id']==body]
    paths=[]
    for e in obj['edges']:
        pts=e['points']
        if len(pts)>1 and all(abs(q['z']-z)<.0005 for q in pts):
            row=[[round(q['x'],4),round(q['y'],4)]for q in pts]
            paths.append(row)
    return paths


def verify(data):
    samples=data['profiles']
    for name,r in samples.items():
        k.read(r['source'])
        points=r['bearing']
        ends={tuple(p) for path in points for p in (path[0],path[-1])}
        for side in (-1,1):
            def edge(x,y,u,v):
                a,b=[side*x,y],[side*u,v]
                return any(line in ([a,b],[b,a]) for line in points)
            if name in ('K26 lid','K28 lid'):
                assert edge(38,80.6,41.5,84.1) and edge(41.5,124,38,127.5)
            else:
                assert edge(41.5,79.8,41.5,127.5)
            if name=='K26 base':
                assert edge(27.6,79.8,27.6,127.5)
            if name=='K26 lid':
                assert edge(27.6,83,27.6,124.3)
            if name=='K28 lid':
                assert edge(27.7,80.6,27.7,94.5)
            if name in ('K28 base','K29 lid'):
                lower=name=='K28 base'
                x=27.6 if lower else 27.7
                slots=((83,93.8),(113.5,124.3))if lower else ((82.6,94.2),(113.1,124.7))
                for lo,hi in slots:
                    assert edge(x,lo,x,hi)
                    assert edge(25.5,lo,x,lo) and edge(25.5,hi,x,hi)
                for y in (79.8,127.5):
                    assert edge(25.5,y,41.5,y)
                assert (side*41.5,79.8) in ends
                for y in (87.65,119.65):
                    # Full circles are sampled by the native scene.
                    assert any(len(line)>6 and all(abs((u-side*35)**2+(v-y)**2-2.25**2)<.005
                                                   for u,v in line)for line in points)
                rails=r['rails']
                assert any(max(abs(p[0]-side*23)for p in line)<.001 and
                           abs(max(p[1]for p in line)-42)<.001 and min(p[1]for p in line)<.41 for line in rails)
    return True


def build():
    preflight()
    out=D/'faces.json'
    assert not out.exists()
    v=parts()
    study={'K26 base':OLD['frame-coupon'],'K26 lid':OLD['lid'],
           'K28 base':v['frame-coupon']['step'],'K28 lid':k.load(K28/'parts/lid/build.json')['parts']['lid']['step'],
           'K29 lid':v['lid']['step']}
    r=dict(script=k.ref(Path(__file__)),runtime=k.runtime_receipt(),profiles={})
    with k.NativeCadClient(timeout_seconds=150) as c:
        c.call('cad_new_project',{})
        a=k.Maker(c)
        for name,row in study.items():
            k.read(row)
            b=a.import_step(name,k.ROOT/row['path'])
            r['profiles'][name]=dict(source=row,bearing=read_plane(a,b,123),
                                      rails=read_plane(a,b,133.5 if name=='K26 lid'else 133.2))
    preflight()
    k.save(out,r)
    print('Mating profiles',verify(r))


if __name__=='__main__':
    build()
