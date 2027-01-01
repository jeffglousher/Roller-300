"""Native K30 inspection model and rigid pair scan. Keep all K29 history and views."""
import copy
import base64
from housing30 import BASE, D, F, k, json, math, parts, preflight, sys, Path

MODEL = F/'Roller-300-K30.limo'
VIEWS = [(52,'split'),(53,'closed'),(54,'under'),(55,'pair'),(56,'seam'),(57,'end')]
REPLACE={31:'frame',32:'lid',34:'frame-coupon',36:'strap'}


import tempfile
import zipfile
from datetime import datetime, timezone

def reopen(path,original):
    with tempfile.TemporaryDirectory(dir=F) as tmp:
        with k.show.__globals__['ReviewDesktop'](path,Path(tmp)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=130,expected_features=54)
            result=k.load(Path(ready.pop('native_published_model')))
            for key in ('body_features','document','views','assembly','body_appearances','visibility'):
                assert result[key]==original[key],key
            assert ready['error_count']==0
            # A desktop session publishes its own loaded assembly.
            return ready


def assembly():
    src = preflight()
    stock = parts()
    doc = copy.deepcopy(src)
    F.mkdir(exist_ok=True)
    assert not any(F.iterdir())
    for i,key in REPLACE.items():
        f=doc['body_features'][i-1]
        assert f['body_id']==i and f['type']=='import_step'
        f.update(file_name='K30 '+key+'.step', data_base64=base64.b64encode(k.read(stock[key]['step'])).decode())
    move=doc['body_features'][37]
    assert move['body_ids']==[36] and move['translation']['x']==-33
    move['translation']['x']=-37.
    with k.NativeCadClient(timeout_seconds=200) as c:
        # The archived full wheel alone takes 10 MB of the line-limited
        # headless channel. Author new views on the exact review subset.
        subset=k.crop(doc,set(BASE['active'])|{34})
        k.open_model(c,subset)
        a = k.Maker(c)
        k.view(c,'53 Seam down housing',[34,11,13,15,32],[146,125,211],[0,66,141],
               {32:[0,0,63],13:[0,0,19],15:[0,0,19],11:[0,0,19]})
        k.view(c,'54 Common seam',[34,32,1,3,5,11,13,15],[211,116,158],[0,65,120])
        k.view(c,'55 Locator pads',[32],[52,109,-55],[0,68,137])
        k.view(c,'56 K30 twin drives',BASE['active'],[-380,219,266],[0,0,119])
        k.view(c,'57 Flat chassis split',[34],[72,186,309],[0,65,104])
        k.view(c,'58 Relieved lower arch',[34],[0,258,127],[0,99,104])
        c.call('recall_named_view',dict(name='56 K30 twin drives'))
        state=json.loads(c.call('cad_project_model',{})['value'])
        assert state['body_features']==subset['body_features'] and len(state['views'])==6
        doc['views'].extend(state['views'])
        assert len(doc['views'])==58 and doc['views'][:52]==src['views']
        poses=copy.deepcopy(BASE['poses'])
        for row in a.bodies():
            i=row['id']
            assert row['triangle_count'] and str(i) in poses
            if i not in (31,32,33,34,36,37,38,39):
                assert row==poses[str(i)],i
            poses[str(i)]=row
    with zipfile.ZipFile(k.ROOT/BASE['model']['path']) as z:
        manifest=json.loads(z.read('manifest.json'))
    manifest['saved_at']=datetime.now(timezone.utc).isoformat()
    with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json',json.dumps(manifest,indent=2))
        z.writestr('model.json',json.dumps(doc,separators=(',',':')))
    ready=reopen(MODEL,doc)
    preflight()
    k.save(F/'views.json',dict(script=k.ref(Path(__file__)),source=BASE['model'],model=k.ref(MODEL),
           features=len(doc['document']['history']['features']),views=[n['name'] for n in doc['views']],
           runtime=BASE['runtime'],file_replay=ready,poses=poses,active=BASE['active'],stock=stock))


def scan():
    preflight()
    v = k.load(F/'views.json')
    k.read(v['model'])
    path = F/'scan.json'
    assert not path.exists()
    doc = k.native(v['model'])
    assert doc['views'][:52] == k.native(BASE['model'])['views']
    p = {int(i):r for i,r in v['poses'].items()}
    a = {i:p[i] for i in v['active']}
    pairs = k.candidates(a,a,.501)
    todo = sorted(pairs | {(i,i) for i in a})
    width = max(b['bbox_max'][1] for b in a.values()) - min(b['bbox_min'][1] for b in a.values())
    assert abs(width-295.8)<.001
    r = dict(script=k.ref(Path(__file__)),runtime=v['runtime'],model=v['model'],views=k.ref(F/'views.json'),
             controls=len(a),pairs=math.comb(len(a),2),padding_mm=.501,close=len(pairs),
             width_mm=round(width,4),rows=[],flags=[],restored=False)
    try:
        with k.NativeCadClient(timeout_seconds=230) as c:
            src = k.crop(doc,set(a))
            for start in range(0,len(todo),42):
                stage = copy.deepcopy(src)
                probes = {k.probe(stage,j,x,y):(x,y) for j,(x,y) in enumerate(todo[start:start+42])}
                scene, met = k.replay(c,stage,a)
                assert set(met)==set(a)|set(probes)
                for i,(x,y) in probes.items():
                    rec = k.topology_receipt(scene[i],i)
                    hit = not rec['empty_native_topology']
                    assert (met[i]['triangle_count']>0)==(met[i]['vertex_count']>0)==hit
                    if x==y:
                        assert hit and all(math.dist(met[i][key],p[x][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        r['flags'].append([x,y])
                    r['rows'].append(dict(block=start//42,pair=[x,y],hit=hit,metrics=met[i],
                                     topology=rec['full_topology_sha256'],**rec['native_topology_counts']))
                print(len(r['rows']),len(todo),r['flags'],flush=True)
            assert set(k.replay(c,src,a)[1])==set(a)
        r['file_replay']=reopen(MODEL,doc)
        preflight()
        k.read(v['model'])
        assert len(r['rows'])==len(todo)
        r['restored']=True
        assert r['flags']==[[1,3],[2,4]],r['flags']
    finally:
        k.save(path,r)


if __name__=='__main__':
    assert __debug__
    for job in sys.argv[1:]:
        if job=='build':
            assembly()
        elif job=='scan':
            scan()
        elif job=='capture':
            k.show(MODEL,F,VIEWS)
        else:
            raise ValueError(job)
