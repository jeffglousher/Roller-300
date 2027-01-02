"""Twin bare drive. Use the K38 beam before circular chassis integration, plus its two lids."""
import base64
import copy
from datetime import datetime,timezone
import json
import math
from pathlib import Path
import sys
import zipfile

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'roller-k38'))
from seats38 import k,h,P

F=D/'review'
MODEL=F/'Roller-300-K39.limo'
OLDER=k.load(D.parent/'roller-k26/review/views.json')
BARE=k.load(D.parent/'roller-k36/review/views.json')
SEATS=k.load(P/'seats.json')
ACTIVE=set(BARE['active'])
BEAM=SEATS['frame']['parts']['frame']
LID=SEATS['lid']['parts']['lid']
PIN=k.pack.STOCK['key']


def sources():
    assert __debug__ and k.runtime_receipt()==SEATS['runtime']==BARE['runtime']==OLDER['runtime']
    assert BARE['model']['sha256']=='e0bc7fb74b8ff5b910178b4025e685c04fd27a5665a44de2e618664fa10c23e7'
    assert OLDER['model']['sha256']=='0502ade66f560db6761c9e8a6a45e99c525a51d2f3a072cd6d9bc64f879cf5e4'
    assert SEATS['radius']==27.54 and BEAM['step']['sha256']=='e5d17ad702bd7f4cfb005e49c18107d56142601d741aba92537eb6f467450c57'
    assert LID['step']['sha256']=='481750afff811bf65f4216de5da225f5ef32f9dd6564a0a46a6071a08b394791'
    refs=[BARE['model'],OLDER['model'],k.ref(P/'seats.json'),SEATS['script'],PIN['installed']]
    for item in (BEAM,LID,PIN):
        refs.extend([item['stl']])
    for item in (BEAM,LID):
        refs.append(item['step'])
    for ref in refs:
        k.read(ref)
    return refs


def assemble():
    sources()
    old=k.native(OLDER['model'])
    d=k.native(BARE['model'])
    # The adapters, threaded hubs, installed TPU interfaces, spacers,
    # races, lock nuts and pins all transfer in place.
    for i in [*range(1,17),48,49,50,51]:
        assert d['body_features'][i-1]==old['body_features'][i-1],i
    assert base64.b64decode(d['body_features'][47]['data_base64'])==k.read(PIN['installed'])
    for i,part,label in [(31,BEAM,'twin beam'),(32,LID,'lid')]:
        t=d['body_features'][i-1]
        assert t['body_id']==i and t['type']=='import_step'
        t.update(file_name='K38 '+label+'.step',data_base64=base64.b64encode(k.read(part['step'])).decode())
    assert d['body_features'][32]['body_ids']==[32] and d['body_features'][32]['rotation']==[0,0,1,0]
    return d


def build():
    d=assemble()
    assert not F.exists()
    sub=k.crop(d,ACTIVE)
    with k.NativeCadClient(timeout_seconds=200)as c:
        _,m=k.replay(c,sub,{i:BARE['metrics'][str(i)]for i in ACTIVE-{31,32,33}})
        assert set(m)==ACTIVE
        k.view(c,'71 Twin drive',sorted(ACTIVE),[-370,257,320],[0,0,123])
        k.view(c,'72 Transfer both drives',sorted(ACTIVE-set(range(36,48))),
               [-385,225,348],[0,0,145],{32:[0,0,62],33:[0,0,62]})
        k.view(c,'73 Housing only',[31,32,33],[-181,106,300],[0,0,128],
               {32:[0,0,44],33:[0,0,44]})
        k.view(c,'74 Servo to lock',sorted({31,48,50}|set(range(1,17,2))),[-222,112,291],[0,62,120])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features'] and len(saved['views'])==4
        d['views'].extend(saved['views'])
    F.mkdir()
    with zipfile.ZipFile(k.ROOT/BARE['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=k.runtime_receipt(),sources=sources(),model=k.ref(MODEL),
           script=k.ref(Path(__file__)),features=len(d['body_features']),views=[s['name']for s in d['views']],
           metrics=m,active=sorted(ACTIVE)))
    print('Saved',len(m),'installed bodies',flush=True)


def scan():
    v=k.load(F/'views.json')
    assert v['sources']==sources()
    p={int(i):t for i,t in v['metrics'].items()}
    jobs=sorted(k.candidates(ACTIVE,p,.501)|{(i,i)for i in ACTIVE})
    for i in (32,33):
        jobs.append((53 if i==32 else 54,i))
    target=F/'scan.json'
    assert not target.exists()
    report=dict(model=v['model'],runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),
                pairs=math.comb(len(p),2),controls=len(p),rows=[],hits=[],blocked_lifts=[],restored=False)
    src=k.crop(k.native(v['model']),ACTIVE)
    try:
        with k.NativeCadClient(timeout_seconds=220)as c:
            for start in range(0,len(jobs),36):
                test=copy.deepcopy(src)
                probes={}
                for j,(a,b)in enumerate(jobs[start:start+36]):
                    body=k.probe(test,j,a,b)
                    z=14 if start+j>=len(jobs)-2 else 0
                    test['body_features'][-2]['translation']['z']=z
                    probes[body]=[a,b,z]
                scene,m=k.replay(c,test,p)
                assert set(m)==set(p)|set(probes)
                for i,(a,b,z)in probes.items():
                    t=k.topology_receipt(scene[i],i)
                    hit=not t['empty_native_topology']
                    assert hit==(t['native_topology_counts']['faces']>0)==(m[i]['triangle_count']>0)==(m[i]['vertex_count']>0)
                    if a==b:
                        assert hit and all(math.dist(m[i][key],p[a][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        report['blocked_lifts' if z else 'hits'].append([a,b])
                    report['rows'].append(dict(query=[a,b,z],metrics=m[i],**t))
                print(len(report['rows']),report['hits'],flush=True)
            assert set(k.replay(c,src,p)[1])==ACTIVE
        assert sources()==v['sources']
        k.read(v['model'])
        report['restored']=True
        assert report['hits']==[[1,3],[2,4]] and report['blocked_lifts']==[[53,32],[54,33]]
    except BaseException as e:
        report['error']=repr(e)[:340]
        raise
    finally:
        k.save(target,report)


if __name__=='__main__':
    for job in sys.argv[1:]:
        {'build':build,'scan':scan,'reopen':lambda:k.show(MODEL,F,[(70,'pair'),(72,'housing')])}[job]()
