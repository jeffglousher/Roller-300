"""Substitute the production parts into the full K32 assembly. Retain the original views."""
from chassis38 import F as CHASSIS
from seats38 import *
import tempfile
import zipfile
from datetime import datetime, timezone

F=D/'review'
MODEL=F/'Roller-300-K38.limo'
REPLACE={31:'base',32:'lid',55:'arch'}
DELTA=set(REPLACE)|{33,56}
ACTIVE=set(V['active'])
WHEELS=set(range(17,31))
TAKE=ACTIVE-WHEELS
PLATES={31,32,33,55,56}
DRIVE=set(range(1,17))|{31,32,33,55,56}
NAMES=['joints','seats','chassis','installed']


def inputs():
    t=k.load(CHASSIS/'build.json')
    assert t['sources']==sources() and t['replayed'] and t['seats']==k.ref(P/'seats.json')
    k.read(t['model'])
    return {i:t['parts'][n]['step'] for i,n in REPLACE.items()}


def build():
    files=inputs()
    d=k.native(V['model'])
    for i,ref in files.items():
        item=d['body_features'][i-1]
        assert item['type']=='import_step' and item['body_id']==item['feature_id']==i
        item.update(data_base64=base64.b64encode(k.read(ref)).decode(),file_name='K38 '+REPLACE[i]+'.step')
        label='K38 '+REPLACE[i]
        item['name']=label
        d['document']['history']['features'][i-1]['name']=label
        for group in ['definitions','occurrences']:
            elem,=[x for x in d['assembly']['component_structure'][group]if x['id']==i]
            elem['name']=label+(' Part' if group=='definitions' else '')
    for i,src in [(33,32),(56,55)]:
        t=d['body_features'][i-1]
        assert t['copy'] and t['body_ids']==[src] and t['rotation']==[0,0,1,0]
    sub=k.crop(d,TAKE)
    assert len(d['views'])==70
    with k.NativeCadClient(timeout_seconds=220) as c:
        _,met=k.replay(c,sub,{i:V['metrics'][str(i)]for i in TAKE-DELTA})
        assert set(met)==TAKE
        k.view(c,'71 Arch registration',sorted(PLATES),[-238,257,212],[0,0,117],{55:[0,0,30],56:[0,0,30]})
        k.view(c,'72 Both bearing pairs',sorted(DRIVE-{55,56}),[209,211,304],[0,0,137],
               {32:[0,0,55],33:[0,0,55]})
        k.view(c,'73 Complete housing',sorted(DRIVE|set(range(36,48))|set(range(57,61))),
               [338,231,262],[0,0,124])
        k.view(c,'74 Full wheels and chassis',sorted(TAKE-set(range(74,81))),[-482,305,305],[0,0,121])
        saved=json.loads(c.call('cad_project_model',{})['value'])
        assert saved['body_features']==sub['body_features'] and len(saved['views'])==4
        d['views'].extend(saved['views'])
    d['views'][-1]['visible_body_ids']=sorted(ACTIVE-set(range(74,81)))
    assert inputs()==files
    F.mkdir()
    with zipfile.ZipFile(k.ROOT/V['model']['path']) as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=k.runtime_receipt(),source=V['model'],script=k.ref(Path(__file__)),
           model=k.ref(MODEL),files=files,features=len(d['body_features']),active=sorted(ACTIVE),
           metrics=met,views=[v['name'] for v in d['views']]))
    print('Assembly',len(met),len(d['views']),flush=True)


def capture():
    data=k.load(F/'views.json')
    src=k.native(data['model'])
    path=F/'reopen.json'
    assert not path.exists()
    r=dict(script=k.ref(Path(__file__)),model=data['model'],runtime=k.runtime_receipt(),captures=[])
    try:
        with tempfile.TemporaryDirectory(dir=F)as t:
            with k.show.__globals__['ReviewDesktop'](MODEL,Path(t)/'session')as c:
                ready=c.wait_for_project(timeout_seconds=170,expected_features=89)
                loaded=k.load(Path(ready.pop('native_published_model')))
                for key in ('body_features','assembly','document','body_appearances','views','visibility'):
                    assert src[key]==loaded[key],key
                assert ready['error_count']==0 and ready['named_views']==74
                r.update(reopen=ready,matched=True)
                for i,name in enumerate(NAMES,70):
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
    for action in sys.argv[1:]:
        {'build':build,'capture':capture}[action]()
