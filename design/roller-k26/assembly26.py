"""Both bare wheels fitted in K24, original views retained."""
from wheel26 import *
import copy, base64
model=F/'Roller-300-K26.limo'
def build():
    v=load(old.F/'views.json')
    r=load(W/'wheel.json')
    assert runtime_receipt()==r['runtime']==v['runtime']
    doc=native(SOURCE)
    F.mkdir()
    with NativeCadClient(timeout_seconds=240)as c:
        open_model(c,doc)
        a=Maker(c)
        a.ids=set(range(1,53))
        src=r['part']['step']
        read(src)
        assert a.import_step('Bare wheel 128',ROOT/src['path'])==53
        c.call('solid_move_copy',dict(body_ids=[53],rotation=[0.,0.,1.,0.],copy=True,
              pivot=dict(x=0.,y=0.,z=123.),translation=dict(x=0.,y=0.,z=0.)))
        assert a.added()==54
        for b in (53,54):paint(c,b)
        primary='41 Bare 128 wheels'
        view(c,primary,ACTIVE,[-408,239,275],[0,0,119])
        view(c,'42 Level on wheels',ACTIVE,[-580,0,123],[0,0,123])
        view(c,'43 Wheel and pin access',ACTIVE,[135,478,266],[0,73,123],
             {53:[0,35,0],50:[0,72,0],48:[61,72,0],9:[0,23,0]})
        c.call('recall_named_view',dict(name=primary))
        d=json.loads(a.save(model))
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==54 and all(poses[k]==p for k,p in v['poses'].items())
        assert d['views'][:40]==doc['views'] and d['body_features'][:52]==doc['body_features']
        assert base64.b64decode(d['body_features'][52]['data_base64'])==read(src)
        print('native',len(poses),len(d['views']),flush=True)
        save(F/'views.json',dict(model=ref(model),source=SOURCE,script=ref(Path(__file__)),runtime=v['runtime'],
            poses=poses,views=[x['name']for x in d['views']],features=len(d['body_features']),active=ACTIVE,part=src))
def scan():
    v=load(F/'views.json')
    path=F/'scan.json'
    assert not path.exists()
    doc=native(v['model'])
    p={int(k):v for k,v in v['poses'].items()}
    a={i:p[i] for i in ACTIVE}
    pairs=candidates(ACTIVE,a,.501)
    todos=sorted(pairs|{(i,i) for i in ACTIVE})
    r=dict(source=ref(F/'views.json'),script=ref(Path(__file__)),runtime=runtime_receipt(),all_pairs=math.comb(len(a),2),
           padding_mm=.501,candidates=len(pairs),controls=len(a),rows=[],flags=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            src=crop(doc,set(a))
            assert len(src['body_features'])==len(a)
            for start in range(0,len(todos),48):
                d=copy.deepcopy(src)
                probes={probe(d,j,x,y):(x,y)for j,(x,y)in enumerate(todos[start:start+48])}
                scene,m=replay(c,d,a)
                assert set(m)==set(a)|set(probes)
                for i,(x,y)in probes.items():
                    row=topology_receipt(scene[i],i)
                    empty=row['empty_native_topology']
                    assert (m[i]['triangle_count']==0)==(m[i]['vertex_count']==0)==empty
                    if x==y:
                        assert not empty and all(math.dist(m[i][v],p[x][v])<.01 for v in ['bbox_min','bbox_max'])
                    elif not empty:r['flags'].append([x,y])
                    r['rows'].append(dict(block=start//48,pair=[x,y],metrics=m[i],**row))
                print(len(r['rows']),len(todos),r['flags'],flush=True)
            assert set(replay(c,doc,p)[1])==set(p)
        read(SOURCE)
        read(v['model'])
        r.update(preserved=True,status='completed')
        assert r['flags']==[[1,3],[2,4]]
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:save(path,r)
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        if cmd=='build':build()
        elif cmd=='scan':scan()
        elif cmd=='capture':show(model,F,[(40,'pair'),(41,'level'),(42,'outward')])
        else:raise ValueError(cmd)
