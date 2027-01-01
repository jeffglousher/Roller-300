"""Full-size K31 review copy. The two amber and violet volumes are packaging gauges."""
import base64
import copy
from datetime import datetime, timezone
import tempfile
import zipfile
from integrate31 import *

MODEL=F/'Roller-300-K31.limo'
VIEWS=[(58,'assembled'),(59,'frame'),(60,'split'),(61,'bay'),(62,'side'),(63,'service')]
MECH=set(K30['active'])-{53,54}
WHEELS=set(range(17,31))
ADDED=set(range(55,71))
ARCH={55,56,57,58,59,60}
SHAPE={31,32,33,55,56}
INSIDE={61,62,63,64,65,66,67,68,69,70}
WHOLE=sorted(MECH|WHEELS|ADDED)


def get_stock():
    stock=before()
    current=k.load(P/'build.json')
    assert k.load(P/'recheck.json')['status']=='completed'
    assert current['parts']['arch']==stock['arch']
    return sources()|{key:r['step'] for key,r in current['parts'].items()}


def save_gauges():
    with k.NativeCadClient(timeout_seconds=150) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        # Envelope around hub shell including front cap, and a power board gauge.
        bounds={'hub':([42.812,-47,115.2],[145.112,47,197.2]),'board':([45,-34,86.105],[101,52,102.702])}
        for name,(lo,hi) in bounds.items():
            b=a.box(name,lo,[v-u for u,v in zip(lo,hi)])
            a.output(F,name,b)


def clone(data):
    return copy.deepcopy(data)


def compose(files):
    src=k.native(K30['model'])
    d=clone(src)
    history=d['document']['history']
    cs=d['assembly']['component_structure']
    def insert(i,label,color,part=None,copy_id=None,turn=False,delta=(0.,0.,0.)):
        assert i==len(history['features'])+1
        if part:
            f=dict(type='import_step',body_id=i,file_name=label+'.step',
                   data_base64=base64.b64encode(k.read(files[part])).decode())
        else:
            f=clone(src['body_features'][36 if turn else 37])
            f.update(body_ids=[copy_id],translation=dict(zip('xyz',delta)),result_body_ids=[i])
        f.update(name=label,feature_id=i)
        d['body_features'].append(f)
        history['features'].append(dict(name=label,id=i,kind=f['type'],suppressed=False,status={'state':'ok'}))
        history['rollback_index']=i
        comp=clone(cs['definitions'][0])
        comp.update(id=i,name=label+' Part',body_ids=[i])
        cs['definitions'].append(comp)
        occ=clone(cs['occurrences'][0])
        occ.update(id=i,component_id=i,name=label)
        cs['occurrences'].append(occ)
        cs['next_component_id']=cs['next_occurrence_id']=i+1
        template=clone(next(x for x in d['body_appearances'] if x['body_id']==(32 if i<=56 else 36)))
        template.update(body_id=i,color=dict(zip('rgba',(*color,255))))
        d['body_appearances'].append(template)
    d['body_features'][30].update(file_name='K31 lower.step',data_base64=base64.b64encode(k.read(files['base'])).decode())
    next(x for x in d['body_appearances'] if x['body_id']==31)['color']=dict(r=64,g=114,b=154,a=255)
    mint,metal,teal=(94,190,171),(180,195,210),(63,150,163)
    insert(55,'Arch left',mint,'arch')
    insert(56,'Arch right',mint,copy_id=55,turn=True)
    for j in range(2):
        insert(57+2*j,'Clamp A'+str(j),metal,copy_id=36,delta=(X*(1-2*j)-18.5,Y-19,.2))
        insert(58+2*j,'Clamp B'+str(j),metal,copy_id=57+2*j,turn=True)
    insert(61,'S05 support',teal,'slot')
    insert(62,'A110B gauge',(236,159,65),'pack')
    insert(63,'S05 left',teal,'Left')
    insert(64,'S05 right',teal,'Right')
    insert(65,'Controller envelope',(162,135,213),'hub')
    insert(66,'Card envelope',(118,95,165),'board')
    for j in range(4):
        insert(67+j,'Post '+str(j),metal,'post'+str(j))
    d['visibility']['hidden_body_ids']=sorted(set(range(1,71))-set(WHOLE))
    return d


def build():
    files=get_stock()
    F.mkdir()
    save_gauges()
    files.update({name:k.ref(F/(name+'.step'))for name in ('hub','board')})
    d=compose(files)
    # Use the editable inspection subset on the headless channel, then load the entire file on desktop.
    take=set(WHOLE)-WHEELS
    sub=k.crop(d,take)
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,sub)
        a=k.Maker(c)
        met={p['id']:p for p in a.bodies()}
        assert set(met)==take
        k.view(c,'59 Full wheels and package study',sorted(take),[-550,218,314],[0,0,122])
        k.view(c,'60 Lower frame and end plates',[31],[288,283,326],[0,0,87])
        k.view(c,'61 Independent arches',sorted(SHAPE),[340,253,266],[0,0,145],{55:[0,0,52],56:[0,0,52]})
        k.view(c,'62 Open center',sorted(MECH|ADDED),[362,156,334],[0,0,128])
        k.view(c,'63 Side projection',sorted(MECH|ADDED),[8,536,131],[8,0,123])
        k.view(c,'64 Rear pack withdrawal',sorted(MECH|ADDED),[-430,218,196],[-54,0,116],{62:[-110,0,0]})
        result=json.loads(c.call('cad_project_model',{})['value'])
        assert result['body_features']==sub['body_features']
        d['views'].extend(result['views'])
    d['views'][58]['visible_body_ids']=WHOLE
    assert len(d['views'])==64
    with zipfile.ZipFile(k.ROOT/K30['model']['path'])as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED)as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(d,separators=(',',':')))
    k.save(F/'views.json',dict(runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),model=k.ref(MODEL),
           source=K30['model'],files=files,features=70,views=[n['name']for n in d['views']],
           metrics=met,active=WHOLE))
    print('prepared full file',flush=True)


def capture():
    meta=k.load(F/'views.json')
    src=k.native(meta['model'])
    target=F/'reopen.json'
    assert not target.exists()
    r=dict(runtime=k.runtime_receipt(),model=meta['model'],captures=[])
    try:
        with tempfile.TemporaryDirectory(dir=F)as t:
            with k.show.__globals__['ReviewDesktop'](MODEL,Path(t)/'session')as c:
                ready=c.wait_for_project(timeout_seconds=135,expected_features=70)
                loaded=k.load(Path(ready.pop('native_published_model')))
                for key in ('body_features','assembly','document','body_appearances','views','visibility'):
                    assert src[key]==loaded[key],key
                assert ready['error_count']==0 and ready['named_views']==64
                r.update(reopen=ready,matched=True)
                for i,name in VIEWS:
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
        k.save(target,r)


if __name__=='__main__':
    for task in sys.argv[1:]:
        {'build':build,'capture':capture}[task]()
