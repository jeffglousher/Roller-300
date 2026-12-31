"""Native K29 inspection model and rigid pair scan. Keep all K28 history and views."""
import copy
import base64
from lid29 import BASE, D, F, k, json, math, parts, preflight, sys, Path

MODEL = F/'Roller-300-K29.limo'
VIEWS = [(48,'split'),(49,'closed'),(50,'under'),(51,'pair')]


def assembly():
    src = preflight()
    stock = parts()
    doc = copy.deepcopy(src)
    F.mkdir()
    f = doc['body_features'][31]
    assert f['body_id']==32
    f.update(file_name='K29 lid.step', data_base64=base64.b64encode(k.read(stock['lid']['step'])).decode())
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,doc)
        a = k.Maker(c)
        k.view(c,'49 Matching housings',[34,11,13,15,32],[146,125,211],[0,66,141],
               {32:[0,0,63],13:[0,0,19],15:[0,0,19],11:[0,0,19]})
        k.view(c,'50 Closed seam',[34,32,1,3,5,11,13,15],[211,116,158],[0,65,120])
        k.view(c,'51 Both upper seats',[32],[52,109,-55],[0,68,137])
        k.view(c,'52 K29 twin drives',BASE['active'],[-380,219,266],[0,0,119])
        c.call('recall_named_view',dict(name='52 K29 twin drives'))
        saved=json.loads(a.save(MODEL))
        assert saved['views'][:48]==src['views'] and len(saved['views'])==52
        for key in ('document','body_features','assembly','body_appearances'):
            assert saved[key]==doc[key],key
        poses={str(b['id']):b for b in a.bodies()}
        assert set(poses)==set(BASE['poses'])
        for i,row in poses.items():
            assert row['triangle_count']
            if int(i) not in (32,33):
                assert row==BASE['poses'][i],i
    preflight()
    k.save(F/'views.json',dict(script=k.ref(Path(__file__)),source=BASE['model'],model=k.ref(MODEL),
           features=len(saved['document']['history']['features']),views=[n['name'] for n in saved['views']],
           runtime=BASE['runtime'],poses=poses,active=BASE['active'],stock=stock))


def scan():
    preflight()
    v = k.load(F/'views.json')
    k.read(v['model'])
    path = F/'scan.json'
    assert not path.exists()
    doc = k.native(v['model'])
    assert doc['views'][:48] == k.native(BASE['model'])['views']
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
            assert set(k.replay(c,doc,p)[1])==set(p)
            restored = json.loads(c.call('cad_project_model',{})['value'])
            assert restored['views']==doc['views'] and restored['assembly']==doc['assembly']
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
