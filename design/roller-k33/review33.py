"""Carry K30 forward and verify new interfaces in disposable native copies."""
from coupon33 import *
from datetime import datetime, timezone
import copy
import base64
import zipfile
import math

MODEL=F/'Roller-300-K33.limo'
ACTIVE=set(BASE['active'])|set(range(55,63))
ADDED=ACTIVE-set(BASE['active'])
VIEWS=['pair','shelf','under','route']
HARDWARE={57,58,59,60}
PROBES=set(range(63,69))


def insert(d,i,label,step):
    cs=d['assembly']['component_structure']
    hst=d['document']['history']
    assert i==len(hst['features'])+1
    d['body_features'].append(dict(type='import_step',feature_id=i,body_id=i,name=label,file_name=label+'.step',
                                  data_base64=base64.b64encode(k.read(step)).decode()))
    hst['features'].append(dict(name=label,id=i,kind='import_step',suppressed=False,status={'state':'ok'}))
    hst['rollback_index']=i
    cs['definitions'].append(dict(copy.deepcopy(cs['definitions'][0]),id=i,name=label+' Part',body_ids=[i]))
    cs['occurrences'].append(dict(copy.deepcopy(cs['occurrences'][0]),id=i,name=label,component_id=i))
    cs['next_component_id']=cs['next_occurrence_id']=i+1
    color={55:(52,139,171),56:(236,159,65),61:(205,85,89),62:(205,85,89)}.get(i,(172,189,204))
    art=copy.deepcopy(next(x for x in d['body_appearances'] if x['body_id']==(32 if i==55 else 36)))
    art.update(body_id=i,color=dict(zip('rgba',(*color,255))))
    d['body_appearances'].append(art)


def build():
    g=k.load(G/'build.json')
    assert source()==g['script']
    d=k.native(BASE['model'])
    for i,(key,label)in enumerate(zip(g['files'],['K33 shelf','Insulated case allowance',
             'M4 rear R','M4 rear L','M4 front R','M4 front L','Right wire space','Left wire space']),55):
        assert key==['Shelf','Receiver','Fix0','Fix1','Fix2','Fix3','Right','Left'][i-55]
        insert(d,i,label,g['files'][key])
    assert len(d['views'])==58
    d['visibility']['hidden_body_ids']=sorted(set(range(1,63))-ACTIVE)
    sub=k.crop(d,ACTIVE)
    with k.NativeCadClient(timeout_seconds=200)as c:
        _,metrics=k.replay(c,sub,{i:BASE['poses'][str(i)]for i in BASE['active']})
        assert set(metrics)==ACTIVE
        group=ACTIVE-{53,54}
        k.view(c,'59 Twin drive coupon',sorted(ACTIVE),[548,281,325],[0,0,115])
        k.view(c,'60 Removable shelf',sorted({31,55,56,61,62}|HARDWARE),[257,117,284],[18,0,97],
               {56:[0,0,55],55:[0,0,-25],**{i:[0,0,-54]for i in HARDWARE}})
        k.view(c,'61 Underside fasteners',sorted(group),[246,136,-171],[13,0,105])
        k.view(c,'62 Lead passage gauges',sorted({1,2,31,32,33,55,56,61,62}),[155,-57,346],[17,0,115])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features'] and len(saved['views'])==4
        d['views'].extend(saved['views'])
    with zipfile.ZipFile(k.ROOT/BASE['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    F.mkdir()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=g['runtime'],script=k.ref(Path(__file__)),source=BASE['model'],
           model=k.ref(MODEL),files=g['files'],features=62,active=sorted(ACTIVE),metrics=metrics,
           views=[row['name']for row in d['views']]))
    print('Prepared',len(ACTIVE),'active bodies, 62 features, 62 views',flush=True)


def scan():
    v=k.load(F/'views.json')
    assert v['runtime']==k.runtime_receipt() and source()==k.load(G/'build.json')['script']
    d=k.native(v['model'])
    for i,key in enumerate(list(v['files'])[8:],63):
        insert(d,i,'Gauge '+str(i),v['files'][key])
    assert len(d['body_features'])==68
    # Check full nut travel and driver from one stock position, mirror along X and Y.
    positions={}
    for i,(x,y) in enumerate(FIX):
        for index,j in enumerate([63,64]):
            b=69+i*2+index
            key='Access '+str(b)
            t=copy.deepcopy(d['body_features'][36 if x<0 else 37])
            # Mirror the Y station by translation after the optional half turn.
            t.update(feature_id=b,name=key,body_ids=[j],translation=dict(x=0,y=y-49*(1 if x>0 else -1),z=0),
                     result_body_ids=[b])
            d['body_features'].append(t)
            hist=d['document']['history']
            hist['features'].append(dict(id=b,name=key,kind='move_copy',suppressed=False,status={'state':'ok'}))
            hist['rollback_index']=b
            positions[b]=(x,y)
    active=ACTIVE|PROBES|set(positions)
    source_doc=k.crop(d,active)
    out=F/'scan.json'
    assert not out.exists()
    r=dict(script=k.ref(Path(__file__)),model=v['model'],runtime=v['runtime'],restored=False,rows=[],hits=[])
    try:
        with k.NativeCadClient(timeout_seconds=200)as c:
            _,met=k.replay(c,source_doc,{int(i):p for i,p in v['metrics'].items()})
            assert set(met)==active
            for b,(x,y)in positions.items():
                lo,hi=[met[b][n]for n in ('bbox_min','bbox_max')]
                assert abs((lo[1]+hi[1])/2-y)<.001
                if b%2:
                    assert abs((hi[0] if x>0 else lo[0])-math.copysign(34,x))<.001
                else:
                    assert abs((hi[0]+lo[0])/2-x)<.01
            pairs=k.candidates(ACTIVE,met,.501)
            r.update(static_pairs=math.comb(len(ACTIVE),2),close=len(pairs),padding=.501,controls=len(active))
            tasks=sorted(pairs|{(i,i)for i in active}|
                         {(i,j)for i in positions for j in (31,55)}|
                         {(i,j)for i in range(65,69)for j in (31,55,56)})
            for start in range(0,len(tasks),30):
                doc=copy.deepcopy(source_doc)
                jobs={k.probe(doc,i,a,b):(a,b)for i,(a,b) in enumerate(tasks[start:start+30])}
                scene,p=k.replay(c,doc,met)
                assert set(p)==active|set(jobs)
                for i,(a,b) in jobs.items():
                    info=k.topology_receipt(scene[i],i)
                    hit=not info['empty_native_topology']
                    assert (p[i]['triangle_count']>0)==(p[i]['vertex_count']>0)==hit
                    if a==b:
                        assert hit and all(math.dist(met[a][key],p[i][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        r['hits'].append([a,b])
                    r['rows'].append(dict(pair=[a,b],block=start//30,result_metrics=p[i],**info))
                print(len(r['rows']),r['hits'],flush=True)
            assert set(k.replay(c,k.crop(k.native(v['model']),ACTIVE),
                                 {i:met[i] for i in ACTIVE})[1])==ACTIVE
            r['restored']=True
        k.read(v['model'])
        assert len(r['rows'])==len(tasks)
        assert r['hits']==[[1,3],[2,4]],r['hits']
    except BaseException as e:
        r['error']=repr(e)[:300]
        raise
    finally:
        k.save(out,r)


if __name__=='__main__':
    for task in sys.argv[1:]:
        {'build':build,'scan':scan,'capture':lambda:k.show(MODEL,F,list(enumerate(VIEWS,58)))}[task]()
