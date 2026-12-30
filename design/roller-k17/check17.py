"""Audit the unpowered six-screw study, including geometry lineage and failure controls."""
from assembly17 import *
from check11 import references,topology,candidates
from collections import Counter
from copy import deepcopy
from zipfile import ZipFile
import re

def data(k):return load(D/(k+'.json'))
SPEC={
'access':['e3bd76582957f7f2f2ca51e02abb972e3f5d30f2447ceb3ad6cd4e8b0c61104d','81d142212745eacac51ea8bfbba26c5d49896664a1dad468c30532c8d1c4da0b'],
'lift':['a7b354b444700d6b2bcf58868594a7c27eb7eabb6fc439f95fb02a2b0df6d5de'],
'neighbours':['1c7e10b91726a3eaf7dfdd267a9e16939f5b26272114431e318b371002af85b0'],
'seat':['b0c110ce2bef09a1d322b8a7742b3403c6530b1cef61da1dbe2fded39899b005'],
}

def groups(k,r):
    assert r['status']=='completed' and not r['findings'] and 'error'not in r and r['runtime']==BASE['runtime']
    assert r['model']==data('final/views')['model'] and r['files']==selected()
    assert r['source']==ref(D/'proof17.py')
    for g,digest in zip(r['groups'],SPEC[k],strict=True):
        assert g['source_metrics_preserved']
        rows=g['native_boolean_ledger']
        seq=[(v['label'],v['operation'],g['expect_empty'][v['label']])for v in rows]
        assert sha(json.dumps(seq).encode())==digest
        assert len(rows)==len(g['expect_empty'])
        for v in g['imports']:
            key=v['role']
            assert v['file']['sha256']==v['payload_sha256']
            if key in r['files']:assert v['file']==r['files'][key]
            else:assert r['surroundings'][key]==v['payload_sha256']
        for i,row in enumerate(rows):
            assert row['id']==i and (i not in g['controls'])==seq[i][-1]
            assert row['source_body_id']!=row['scratch_body_id']!=row['tool_body_id']
            topology(row,row['scratch_body_id'],seq[i][-1],row['result_metrics'])

def verify_installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'final/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(51,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,52)) and len(ids)==49
    assert r['self_controls']==len(bounds)==51
    assert set(bounds)-set(ids)=={34,35}
    assert len(r['trial'])==19 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==158 and len(crop)==r['trial_candidates']==49
    assert len(crop-pairs)==r['trial_extra']==21
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,52+j%51,j//51*51)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,34:6,32:6,33:6}


def register():
    prior=load(K15/'register.json')
    out={k:prior[k]for k in ['hardware','installed','vehicle_only','bench_tool','stack_mm','bearing_proxies']}
    del out['installed']['servo-keeper']
    for k,v in out['installed'].items():
        v['supply']='existing matched drive' if k not in ('frame-coupon','cap') else 'K17-holder'
    lid=data('web/build')['parts']['lid']
    out['installed']['cap'].update(installed=lid['step'],free_step=lid['step'],stl=lid['stl'],pose=lid['pose'])
    assert all(v['installed']==selected()[v['role']] for v in out['installed'].values())
    out['stack_mm']['bearing_end_start']=out['stack_mm'].pop('cover_start')
    out['stack_mm'].update(cover_start=12,cover_top=148,servo_contact=133.5)
    out.update(scope='K17 unpowered trial. Use one lid with the K15 lower and the matched K14 drive.',
        source=ref(K15/'register.json'),model=data('final/views')['model'],plate=ref(D/'holder/verified.json'),upper_only=ref(D/'upper/verified.json'),
        checks=[ref(D/(k+'.json'))for k in ['installed',*SPEC]])
    return out

def order(job):
    with ZipFile(ROOT/job['files'][1]['path']) as z:
        g=z.read('Metadata/plate_1.gcode')
    assert sha(g)==job['gcode_sha256']
    blocks=g.decode().split('; CHANGE_LAYER\n')
    for layer,x,y in [(26,16.5,19),(77,35,87.65),(77,35,119.65)]:
        for s in (-1,1):
            bx,by=job['paths']['order'][0]['center_mm']
            cx,cy=bx+s*x,by+69.75-y
            for n in (layer,layer+1,layer+2):
                over=False
                moves=[]
                p={}
                for l in blocks[n].splitlines():
                    if l.startswith('; FEATURE: '):over=l.startswith('; FEATURE: Overhang wall')
                    if not re.match('^G[0123] ',l):continue
                    before=p.copy()
                    v={k:float(t)for k,t in re.findall(r'\b([XYE])([-.0-9]+)',l.split(';')[0])}
                    p.update(v)
                    if over and v.get('E',0)>0 and ('X'in v or 'Y'in v):
                        if abs(p['X']-cx)<6.6 and abs(p['Y']-cy)<6.6:
                            moves.append([abs(p[k]-before[k])for k in 'XY'])
                assert moves and len(moves)<30
                if n==layer:assert any(dx<.01 and dy>6 for dx,dy in moves)
                elif n==layer+1:assert any(dy<.01 and dx>4 for dx,dy in moves)
                else:assert max(math.hypot(*v)for v in moves)<1

def run():
    assert __debug__
    src=data('final/views')
    assert src['files']==selected() and src['runtime']==BASE['runtime'] and src['prior']==BASE['model']
    assert src['views']==BASE['views'] and len(src['views'])==29
    for k in ('left','right','singles'):assert src[k]==roles(k)
    doc=native(src['model'])
    expected=updated()
    for k in ('views','body_features','document','assembly','body_appearances'):assert doc[k]==expected[k]
    reopen=data('final/reopen')
    assert reopen['views_match'] and reopen['unchanged'] and reopen['reopen']['error_count']==0
    assert reopen['model']==src['model'] and reopen['reopen']['named_views']==29 and reopen['reopen']['feature_count']==51
    for k in ['lid','web']:
        f=data(k+'/build')
        m=f['parts']['lid']['mesh']
        assert f['status']=='replayed' and f['runtime']==BASE['runtime']
        assert m['connected_components']==1 and m['nonmanifold_edge_count']==m['boundary_edge_count']==0
    verify_installed(data('installed'),src)
    for k in SPEC:groups(k,data(k))
    plate=data('holder/verified')['job']
    assert plate['filaments'][0]['support_g']==0 and plate['settings']==load(K16/'lands-plate/verified.json')['job']['settings']
    assert [o['stl']for o in plate['paths']['order']]==[data('web/build')['parts']['lid']['stl'],parts()['frame-coupon']['stl']]
    order(plate)
    top=data('upper/verified')['job']
    assert top['settings']==plate['settings'] and top['filaments'][0]['support_g']==0
    assert top['paths']['order'][0]['stl']==plate['paths']['order'][0]['stl']
    assert top['paths']['order'][0]['pose']==plate['paths']['order'][0]['pose']=='assembly Z up'
    assert all(o['max_source_error_mm']<.0001 for j in [plate,top] for o in j['paths']['order'])
    order(top)
    detail=data('detail/views')
    assert detail['files']['cap']==src['files']['cap'] and detail['prior']==src['model']
    assert detail['poses'][1]['bbox_min'][2]==0 and detail['poses'][1]['bbox_max'][2]==25
    assert data('detail/reopen')['reopen']['error_count']==0
    assert data('register')==register()
    checked=set()
    for path in D.rglob('*.json'):
        for v in references(load(path)):
            assert ref(ROOT/v['path'])['sha256']==v['sha256'] and (ROOT/v['path']).stat().st_size==v['bytes']
            checked.add(v['path'])
    for k in SPEC:
        r=deepcopy(data(k))
        r['groups'][0]['native_boolean_ledger'].pop()
        try:groups(k,r)
        except AssertionError:pass
        else:raise AssertionError('accepted missing probe '+k)
    print(len(checked),'source and artifact files. 51 controls and 179 pairs. 167 service and seat checks. 4 rejection checks.')
if __name__=='__main__':
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',register())
    run()
