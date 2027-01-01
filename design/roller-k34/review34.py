"""K34 native assembly. Preserve the K30 drive pair, replace only the lower."""
from coupon34 import *
from datetime import datetime,timezone
import base64
import copy
import zipfile

MODEL=F/'Roller-300-K34.limo'
A=set(K30['active'])
GROUP=[(58,'pair'),(59,'cut'),(60,'open'),(61,'profile')]


def build():
    part=k.load(P/'build.json')
    assert part['sources']==sources()
    d=k.native(K30['model'])
    d['body_features'][30].update(file_name='Coupon.step',
            data_base64=base64.b64encode(k.read(part['frame']['step'])).decode())
    paint=next(t for t in d['body_appearances']if t['body_id']==31)
    paint.update(color=dict(r=63,g=125,b=171,a=255))
    sub=k.crop(d,A)
    with k.NativeCadClient(timeout_seconds=190)as c:
        _,met=k.replay(c,sub,{i:K30['poses'][str(i)]for i in A-{31}})
        assert set(met)==A
        k.view(c,'59 Reuse both drives',sorted(A),[350,300,309],[0,0,113])
        k.view(c,'60 Print these three',[31,32,33],[309,213,318],[0,0,109],{32:[0,0,40],33:[0,0,40]})
        k.view(c,'61 Lower bearing seats',[31],[177,265,438],[0,0,102])
        k.view(c,'62 Retained R94 edges',sorted(A),[3,570,137],[0,0,123])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features'] and len(saved['views'])==4
        d['views'].extend(saved['views'])
    with zipfile.ZipFile(k.ROOT/K30['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    F.mkdir()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=part['runtime'],source=K30['model'],script=k.ref(Path(__file__)),
           model=k.ref(MODEL),frame=part['frame']['step'],features=54,active=sorted(A),metrics=met,
           views=[row['name']for row in d['views']]))
    print('Prepared',len(A),'active bodies',flush=True)


def scan():
    v=k.load(F/'views.json')
    assert k.ref(Path(__file__))==v['script'] and sources()['assembly']==v['source']
    p={int(i):m for i,m in v['metrics'].items()}
    assert set(p)==A
    pairs=k.candidates(A,p,.501)
    plan=sorted(pairs|{(i,i)for i in A})
    out=F/'scan.json'
    assert not out.exists()
    data=dict(script=v['script'],model=v['model'],runtime=k.runtime_receipt(),views=k.ref(F/'views.json'),
              pairs=math.comb(len(A),2),padding=.501,close=len(pairs),controls=len(A),rows=[],hits=[],restored=False)
    try:
        with k.NativeCadClient(timeout_seconds=200)as c:
            src=k.crop(k.native(v['model']),A)
            for first in range(0,len(plan),36):
                test=copy.deepcopy(src)
                probes={k.probe(test,n,a,b):(a,b)for n,(a,b)in enumerate(plan[first:first+36])}
                scene,met=k.replay(c,test,p)
                assert set(met)==A|set(probes)
                for i,(a,b) in probes.items():
                    info=k.topology_receipt(scene[i],i)
                    hit=not info['empty_native_topology']
                    assert (met[i]['triangle_count']>0)==(met[i]['vertex_count']>0)==hit
                    if a==b:
                        assert hit and all(math.dist(p[a][key],met[i][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        data['hits'].append([a,b])
                    data['rows'].append(dict(pair=[a,b],block=first//36,metrics=met[i],**info))
                print(len(data['rows']),data['hits'],flush=True)
            assert set(k.replay(c,src,p)[1])==A
            data['restored']=True
        k.read(v['model'])
        assert len(data['rows'])==len(plan) and data['hits']==[[1,3],[2,4]]
    except BaseException as e:
        data['error']=repr(e)[:300]
        raise
    finally:
        k.save(out,data)


if __name__=='__main__':
    for task in sys.argv[1:]:
        {'build':build,'scan':scan,'capture':lambda:k.show(MODEL,F,GROUP)}[task]()
