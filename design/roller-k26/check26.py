"""Check the exact native assembly, service evidence, inherited fit and production files."""
from wheel26 import *
import base64
from zipfile import ZipFile
DIRECTION=['vertical lift near cap','vertical lift far cap']
def checks():
    assert __debug__
    v=load(F/'views.json')
    s=load(F/'scan.json')
    t=load(F/'reopen.json')
    w=load(W/'wheel.json')
    assert v['runtime']==w['runtime']==s['runtime']==t['runtime']==runtime_receipt()
    assert v['model']==t['model'] and v['source']==w['prior']==SOURCE
    assert t['unchanged'] and t['views_match'] and not t['reopen']['error_count']
    assert t['reopen']['named_views']==43 and t['reopen']['feature_count']==54
    assert s['status']=='completed' and s['preserved'] and s['source']==ref(F/'views.json')
    for k in [v['script'],w['script'],s['script'],w['source'],w['model'],w['part']['step'],w['part']['stl']]:read(k)
    for item in t['captures']:read(item['photo'])
    d=native(v['model'])
    p=native(SOURCE)
    assert d['views'][:40]==p['views'] and d['body_features'][:52]==p['body_features']
    assert d['document']['history']['features'][:52]==p['document']['history']['features']
    assert v['part']==w['part']['step'] and base64.b64decode(d['body_features'][52]['data_base64'])==read(v['part'])
    flip=d['body_features'][53]
    assert flip['body_ids']==[53] and flip['result_body_ids']==[54]
    for k in ('type','copy','rotation','pivot','translation'):assert flip[k]==p['body_features'][51][k]
    assert d['views'][40]['visible_body_ids']==v['active']==ACTIVE
    assert sorted(set(range(1,55))-set(d['visibility']['hidden_body_ids']))==ACTIVE
    assert PREV['review']==old.assembly()
    for name,row in PREV['reports'].items():
        assert old.ledger(old.D/(name+'.json'),old.REPLAY[name])==row
    before=load(old.F/'views.json')['poses']
    assert all(v['poses'][k]==u for k,u in before.items())
    a={i:v['poses'][str(i)]for i in ACTIVE}
    pairs=candidates(ACTIVE,a,.501)
    flags=PREV['review']['proxy_intersections']
    assert s['flags']==flags==[[1,3],[2,4]]
    assert s['candidates']==len(pairs)==102 and s['controls']==37 and s['all_pairs']==math.comb(len(a),2)==666
    for j,(x,pair)in enumerate(zip(s['rows'],sorted(pairs|{(i,i)for i in a}),strict=True)):
        assert list(pair)==x['pair'] and x['block']==j//48
        old.check20.topology(x,100+j%48,pair[0]!=pair[1] and list(pair)not in flags,x['metrics'])
        if pair[0]==pair[1]:
            for k in ('bbox_min','bbox_max'):assert math.dist(x['metrics'][k],a[pair[0]][k])<.01
    results={}
    for file,expected,plan_hash in [('service',DIRECTION,'c5edc5f6c02055441a838189266ef062ff39a5b9f400fc06f9aeb2f8fff8c56c'),
                    ('order',[],'1da8463c025e5b2b972378b1cc11e318c8563fd07ee3418afff77a688fb90937')]:
        r=load(D/(file+'.json'))
        assert r['findings']==expected and r['model']==v['model'] and r['runtime']==v['runtime']
        assert r['status']==('findings' if expected else 'completed') and 'error' not in r
        read(r['script'])
        g,=r['groups']
        assert g['source_metrics_preserved']
        for row in g['imports']:
            role=row['role']
            assert row['file']==r['files'][role]==(v['part']if role=='bare'else old.FILES[role])
            assert row['payload_sha256']==row['file']['sha256']
            read(row['file'])
        rows=g['native_boolean_ledger']
        plan=[(row['label'],row['operation'],g['expect_empty'][row['label']])for row in rows]
        assert sha(json.dumps(plan).encode())==plan_hash
        assert g['controls']==[i for i,triple in enumerate(plan)if not triple[-1]]
        for j,row in enumerate(rows):
            assert row['id']==j and row['scratch_body_id']not in (row['source_body_id'],row['tool_body_id'])
            old.check20.topology(row,row['scratch_body_id'],plan[j][-1] and row['label']not in expected,row['result_metrics'])
        results[file]=dict(operations=len(rows),controls=len(g['controls']),blocked=expected)
    mm=lambda field,ax,fn:fn(u[field][ax]for u in a.values())
    width=mm('bbox_max',1,max)-mm('bbox_min',1,min)
    fixed={i:u for i,u in a.items()if i not in (53,54)}
    extreme=max((math.hypot(x,z-123),i)for i,u in fixed.items()for x in (u['bbox_min'][0],u['bbox_max'][0])for z in (u['bbox_min'][2],u['bbox_max'][2]))
    assert abs(width-295.8)<.001 and extreme[1]==31 and extreme[0]<58.34
    assert min(u['bbox_min'][2]for u in fixed.values())==82
    plate=load(D/'slicing.json')
    assert plate['engine']==pack.engine()
    for f in [plate['script'],*plate['files'],*plate['helpers']]:read(f)
    for job,num in zip(plate['jobs'],(14,2),strict=True):assert job['count']==num and job['margin_mm']>3.8
    for k in ['project','slice','report']:read(PREV['plates']['flex'][k])
    with ZipFile(D/'Roller-TPU-4.gcode.3mf')as z,ZipFile(ROOT/PREV['plates']['flex']['slice']['path'])as b:
        assert z.read('Metadata/plate_1.gcode')==b.read('Metadata/plate_1.gcode')
    print('K26',results,round(width,2),round(64-extreme[0],3),'mm nominal minimum rigid clearance')
    print('PETG', {k:sum(x[k] for x in plate['jobs']) for k in ('grams','seconds','cost_USD')})
if __name__=='__main__':checks()
