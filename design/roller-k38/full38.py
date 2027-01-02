"""Final assembly with the wear bar installed. Retain all drive study definitions."""
from skid38 import *

FINAL=D/'Roller-300-K38.limo'
DATA=D/'assembly.json'
TAKE_FINAL=TAKE|{90,91,92}


def build():
    assert not FINAL.exists() and not DATA.exists()
    base=k.load(F/'views.json')
    q=k.load(S/'build.json')
    assert q['source']==K32['model'] and q['replayed']
    files={i:q['parts'][n]['step']for i,n in PARTS.items()}
    d=k.native(base['model'])
    cs=d['assembly']['component_structure']
    history=d['document']['history']
    for i,ref in files.items():
        n='K38 '+PARTS[i]
        feature=dict(type='import_step',feature_id=i,body_id=i,name=n,file_name=n+'.step',
                     data_base64=base64.b64encode(k.read(ref)).decode())
        entry=dict(name=n,id=i,kind='import_step',suppressed=False,status={'state':'ok'})
        if i==61:
            d['body_features'][i-1]=feature
            history['features'][i-1]=entry
            cs['definitions'][i-1]['name']=n+' Part'
            cs['occurrences'][i-1]['name']=n
            continue
        assert len(history['features'])+1==i
        d['body_features'].append(feature)
        history['features'].append(entry)
        history['rollback_index']=i
        cs['definitions'].append(dict(deepcopy(cs['definitions'][0]),id=i,name=n+' Part',body_ids=[i]))
        cs['occurrences'].append(dict(deepcopy(cs['occurrences'][0]),id=i,name=n,component_id=i))
        cs['next_component_id']=cs['next_occurrence_id']=i+1
        paint=deepcopy(next(t for t in d['body_appearances'] if t['body_id']==62))
        col=(255,119,57)if i==90 else (161,172,187)
        paint.update(body_id=i,color=dict(zip('rgba',(*col,255))))
        d['body_appearances'].append(paint)
    subset=k.crop(d,TAKE_FINAL)
    with k.NativeCadClient(timeout_seconds=240)as c:
        _,met=k.replay(c,subset,{i:base['metrics'][str(i)]for i in TAKE-{61}})
        assert set(met)==TAKE_FINAL
        k.view(c,'75 Replaceable skid',[61,62,71,72,90,91,92],[-239,177,-133],[-53,0,38])
        k.view(c,'76 Body with skid',sorted(TAKE_FINAL-set(range(74,81))),[-352,203,-137],[0,0,94])
        k.view(c,'77 Driving configuration',sorted(TAKE_FINAL-set(range(74,81))),[-471,215,184],[0,0,111])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==subset['body_features'] and len(saved['views'])==3
        d['views'].extend(saved['views'])
    d['views'][-1]['visible_body_ids']=sorted((ACTIVE|{90,91,92})-set(range(74,81)))
    with zipfile.ZipFile(MODEL)as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(FINAL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(DATA,dict(source=base['model'],model=k.ref(FINAL),runtime=k.runtime_receipt(),files=files,
           metrics=met,views=[v['name']for v in d['views']],script=k.ref(Path(__file__)),features=92))
    print('Full assembly prepared',flush=True)


def reopen_full():
    data=k.load(DATA)
    doc=k.native(data['model'])
    path=D/'reopen.json'
    assert not path.exists()
    rec=dict(model=data['model'],script=k.ref(Path(__file__)),runtime=k.runtime_receipt())
    try:
        with tempfile.TemporaryDirectory(dir=D)as t:
            with k.show.__globals__['ReviewDesktop'](FINAL,Path(t)/'session')as c:
                ready=c.wait_for_project(timeout_seconds=180,expected_features=92)
                loaded=k.load(Path(ready.pop('native_published_model')))
                for key in ('body_features','assembly','document','body_appearances','views','visibility'):
                    assert doc[key]==loaded[key],key
                assert ready['error_count']==0 and ready['named_views']==77
                rec.update(reopen=ready,matched=True)
                c.call('recall_named_view',dict(name=doc['views'][74]['name']))
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                result=c.call('cad_interface',dict(action='capture',path=str(S/'runner.png'),
                              session_id=ready['session_id'],overwrite=False))
                assert result['status']=='applied'
                rec['capture']=k.ref(S/'runner.png')
        k.read(data['model'])
        rec['unchanged']=True
    finally:
        k.save(path,rec)
    print('Reopened',ready,flush=True)


def delta():
    data=k.load(DATA)
    path=S/'scan.json'
    assert not path.exists()
    p={int(i):v for i,v in data['metrics'].items()}
    base=k.crop(k.native(data['model']),TAKE_FINAL)
    close={ab for ab in k.candidates(p,p,.501) if set(PARTS).intersection(ab)}
    plan=sorted(close|{(i,i)for i in TAKE_FINAL})
    rec=dict(model=data['model'],runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),
             pairs=math.comb(len(p),2)-math.comb(len(p)-4,2),close=len(close),
             controls=len(p),rows=[],restored=False,hits=[])
    try:
        with k.NativeCadClient(timeout_seconds=240)as c:
            for start in range(0,len(plan),32):
                test=deepcopy(base)
                probes={k.probe(test,j,a,b):(a,b)for j,(a,b)in enumerate(plan[start:start+32])}
                scene,m=k.replay(c,test,p)
                assert set(m)==set(p)|set(probes)
                for i,(a,b)in probes.items():
                    info=k.topology_receipt(scene[i],i)
                    hit=not info['empty_native_topology']
                    assert hit==(info['native_topology_counts']['faces']>0)==(m[i]['triangle_count']>0)==(m[i]['vertex_count']>0)
                    if a==b:
                        assert hit and all(math.dist(p[a][key],m[i][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        rec['hits'].append([a,b])
                    rec['rows'].append(dict(pair=[a,b],metrics=m[i],**info))
                print('Skid delta',len(rec['rows']),rec['hits'],flush=True)
            assert set(k.replay(c,base,p)[1])==set(p)
        k.read(data['model'])
        rec['restored']=True
        assert len(rec['rows'])==len(plan) and not rec['hits']
    finally:
        k.save(path,rec)


if __name__=='__main__':
    for job in sys.argv[1:]:
        {'build':build,'reopen':reopen_full,'delta':delta}[job]()
