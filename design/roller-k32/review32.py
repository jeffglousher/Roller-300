"""K32 assembly. K31 axles and controller mounts stay fixed. Views 65+ show the revision."""
from gauges32 import *
import copy
import base64
import zipfile
import tempfile
from datetime import datetime, timezone

MODEL=F/'Roller-300-K32.limo'
ORDER=['Band0','Band1','Boot','Pad','Backing','Stop-1','Stop1','Stand-1','Stand1','Wall']+['PD'+str(i) for i in range(1,10)]
N=70+len(ORDER)
CABLE={73,*range(81,90)}
STATION=set(range(74,81))
VEHICLE=set(prior.WHOLE)|CABLE|{71,72}
ACTIVE=VEHICLE|STATION
TAKE=ACTIVE-prior.WHEELS
VIEWS=['station','clear','underside','slide','slot','installed']
ORIENT=[-math.sin(RAD),0,math.cos(RAD)]


def stock():
    t=k.load(G/'index.json')
    assert t['inputs']==sources() and t['waypoints']==PD
    k.read(t['script'])
    b=k.load(DATA/'build.json')
    assert b['sources']==t['inputs']
    return t['files']|dict(Carrier=b['part']['step'])


def assemble(files):
    d=k.native(V['model'])
    history=d['document']['history']
    cs=d['assembly']['component_structure']
    def part(i,n,key):
        feature=dict(type='import_step',feature_id=i,body_id=i,name=n,file_name=n+'.step',
                     data_base64=base64.b64encode(k.read(files[key])).decode())
        entry=dict(name=n,id=i,kind='import_step',suppressed=False,status={'state':'ok'})
        if i<=70:
            d['body_features'][i-1]=feature
            history['features'][i-1]=entry
            cs['definitions'][i-1]['name']=n+' Part'
            cs['occurrences'][i-1]['name']=n
            return
        assert i==len(history['features'])+1
        d['body_features'].append(feature)
        history['features'].append(entry)
        history['rollback_index']=i
        cs['definitions'].append(dict(copy.deepcopy(cs['definitions'][0]),id=i,name=n+' Part',body_ids=[i]))
        cs['occurrences'].append(dict(copy.deepcopy(cs['occurrences'][0]),id=i,name=n,component_id=i))
        cs['next_component_id']=cs['next_occurrence_id']=i+1
        col=((43,57,78) if i<73 else (214,119,139) if i in CABLE else (69,95,133) if i==74
             else (99,192,159) if i in (76,77) else (158,172,189) if i==80 else (87,119,148))
        paint=copy.deepcopy(next(t for t in d['body_appearances'] if t['body_id']==62))
        paint.update(body_id=i,color=dict(zip('rgba',(*col,255))))
        d['body_appearances'].append(paint)
    part(61,'K32 fixed carrier','Carrier')
    part(62,'A110B shifted gauge','Pack')
    for i,n in enumerate(ORDER,71):
        part(i,n+' envelope',n)
    d['visibility']['hidden_body_ids']=sorted(set(range(1,N+1))-ACTIVE)
    return d


def build():
    files=stock()
    d=assemble(files)
    F.mkdir()
    sub=k.crop(d,TAKE)
    # Side view aligned to the vertical wall. World geometry remains in axle coordinates.
    with k.NativeCadClient(timeout_seconds=200)as c:
        _,metrics=k.replay(c,sub,{})
        assert set(metrics)==TAKE
        for i in TAKE & set(prior.WHOLE)-{61,62}:
            assert metrics[i]==V['metrics'][str(i)]
        side=TAKE-{32,33,55,56,57,58,59,60}
        def aligned(title,ids,eye,target):
            c.call('upsert_named_view',dict(name=title,visible_body_ids=sorted(ids),
                   camera=dict(position=eye,target=target,up=ORIENT)))
        aligned('65 Wall stand at 13 degrees',TAKE,[-19,567,103],[-19,0,103])
        aligned('66 Charger stops and plate',side,[-350,360,196],[-53,0,79])
        k.view(c,'67 Lead and rail routing',sorted(VEHICLE-prior.WHEELS),[251,95,-293],[4,0,80])
        k.view(c,'68 Rearward service stroke',sorted(VEHICLE-prior.WHEELS-CABLE-{71,72}),
               [-380,300,191],[-80,0,98],{62:[-170,0,0]})
        k.view(c,'69 Fixed carrier',[61],[-220,196,225],[-41,0,56])
        aligned('70 Installed on full wheels',TAKE,[-382,498,298],[-18,0,110])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features']
        assert len(saved['views'])==len(VIEWS)
        d['views'].extend(saved['views'])
    d['views'][-1]['visible_body_ids']=sorted(ACTIVE)
    with zipfile.ZipFile(k.ROOT/V['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=V['runtime'],script=k.ref(Path(__file__)),source=V['model'],
           model=k.ref(MODEL),files=files,features=N,active=sorted(ACTIVE),metrics=metrics,
           views=[row['name']for row in d['views']]))
    print('Prepared',N,len(d['views']),flush=True)


def capture():
    data=k.load(F/'views.json')
    src=k.native(data['model'])
    path=F/'reopen.json'
    assert not path.exists()
    r=dict(script=k.ref(Path(__file__)),model=data['model'],runtime=k.runtime_receipt(),captures=[])
    try:
        with tempfile.TemporaryDirectory(dir=F)as t:
            with k.show.__globals__['ReviewDesktop'](MODEL,Path(t)/'session')as c:
                ready=c.wait_for_project(timeout_seconds=170,expected_features=N)
                loaded=k.load(Path(ready.pop('native_published_model')))
                for key in ('body_features','assembly','document','body_appearances','views','visibility'):
                    assert src[key]==loaded[key],key
                assert ready['error_count']==0 and ready['named_views']==70
                r.update(reopen=ready,matched=True)
                for i,name in enumerate(VIEWS,64):
                    view=src['views'][i]['name']
                    pic=F/(name+'.png')
                    c.call('recall_named_view',dict(name=view))
                    c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                    result=c.call('cad_interface',dict(action='capture',path=str(pic),session_id=ready['session_id'],overwrite=False))
                    assert result['status']=='applied'
                    r['captures'].append(dict(view=view,photo=k.ref(pic)))
                    print(name,flush=True)
        k.read(r['model'])
        r['unchanged']=True
    finally:
        k.save(path,r)


if __name__=='__main__':
    for task in sys.argv[1:]:
        {'build':build,'capture':capture}[task]()
