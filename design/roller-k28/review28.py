"""Rebuild only the two K26 holder parts and the derived frame cut."""
import copy
from parts28 import BASE, D, F, k, base64, json, math, parts, preflight, sys
from pathlib import Path

MODEL = F/'Roller-300-K28.limo'
REPLACE = {31:'frame',32:'lid',34:'frame-coupon'}


def assembly():
    src = preflight()
    stock = parts()
    doc = copy.deepcopy(src)
    F.mkdir()
    for i, name in REPLACE.items():
        f = doc['body_features'][i-1]
        assert f['body_id'] == i
        f.update(file_name='K28 '+name+'.step', data_base64=base64.b64encode(k.read(stock[name]['step'])).decode())
    with k.NativeCadClient(timeout_seconds=200) as c:
        k.open_model(c,doc)
        a = k.Maker(c)
        k.view(c,'44 Lower bearing grooves',[34],[104,136,199],[0,67,104])
        k.view(c,'45 Lay in both 6907s',[34,11,13,15],[114,155,210],[0,72,110],
               {13:[0,0,28],15:[0,0,28],11:[0,0,28]})
        k.view(c,'46 Seat the lid',[34,1,3,5,7,11,13,15,32],[140,141,210],[0,78,124],{32:[0,0,44]})
        k.view(c,'47 Servo feet and sockets',[32],[105,42,21],[0,70,130])
        k.view(c,'48 K28 fit build',BASE['active'],[-410,244,294],[0,0,119])
        c.call('recall_named_view',dict(name='48 K28 fit build'))
        saved = json.loads(a.save(MODEL))
        assert saved['views'][:43]==src['views'] and len(saved['views'])==48
        for key in ('document','body_features','assembly','body_appearances'):
            assert saved[key]==doc[key], key
        poses = {str(b['id']):b for b in a.bodies()}
        assert set(poses)==set(BASE['poses'])
        for i, row in poses.items():
            assert row['triangle_count']
            if int(i) not in (31,32,33,34):
                assert row==BASE['poses'][i],i
        assert max(poses[str(i)]['bbox_max'][1] for i in BASE['active']) < 147.901
    preflight()
    k.save(F/'views.json',dict(script=k.ref(Path(__file__)),source=BASE['model'],model=k.ref(MODEL),
           features=len(saved['document']['history']['features']),views=[n['name'] for n in saved['views']],
           runtime=BASE['runtime'],poses=poses,active=BASE['active'],replacements=REPLACE,stock=stock))


def scan():
    preflight()
    v = k.load(F/'views.json')
    k.read(v['model'])
    path = F/'scan.json'
    assert not path.exists()
    doc = k.native(v['model'])
    assert doc['views'][:43] == k.native(BASE['model'])['views']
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
            k.show(MODEL,F,[(43,'grooves'),(44,'races'),(45,'joint'),(46,'underside'),(47,'pair')])
        else:
            raise ValueError(job)
