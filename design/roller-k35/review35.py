"""K35 assembly. Retain K34 views and replace only the two parent definitions."""
from parts35 import *
from datetime import datetime,timezone
import base64
import copy
import math
import zipfile

MODEL=F/'Roller-300-K35.limo'
A=set(K30['active'])
GROUP=[(62,'assembled'),(63,'printed'),(64,'under'),(65,'frame')]


def build():
    parts=stock()
    d=k.native(V['model'])
    for i,label in [(30,'frame'),(31,'lid')]:
        d['body_features'][i].update(file_name='K35 '+label+'.step',
                      data_base64=base64.b64encode(k.read(parts[label]['step'])).decode())
    sub=k.crop(d,A)
    with k.NativeCadClient(timeout_seconds=190)as c:
        _,met=k.replay(c,sub,{i:V['metrics'][str(i)]for i in A-{31,32,33}})
        assert set(met)==A
        k.view(c,'63 Light housing with reused drives',sorted(A),[343,227,395],[0,0,113])
        k.view(c,'64 Three parts',[31,32,33],[305,213,447],[0,0,115],{32:[0,0,43],33:[0,0,43]})
        k.view(c,'65 Inspection openings',[31,32,33],[260,137,-300],[0,0,109])
        k.view(c,'66 Cheek reliefs',[31],[220,312,206],[0,0,102])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features'] and len(saved['views'])==4
        d['views'].extend(saved['views'])
    with zipfile.ZipFile(k.ROOT/V['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    F.mkdir()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=B['runtime'],source=V['model'],script=k.ref(Path(__file__)),
           model=k.ref(MODEL),files={n:p['step']for n,p in parts.items()},features=54,active=sorted(A),metrics=met,
           views=[row['name']for row in d['views']]))
    print('Prepared',len(A),'active bodies',flush=True)


def scan():
    v=k.load(F/'views.json')
    assert k.ref(Path(__file__))==v['script'] and V['model']==v['source'] and stock()['frame']['step']==v['files']['frame']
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
