"""Audit the unpowered six-screw study, including geometry lineage and failure controls."""
from assembly19 import *
from check11 import references,topology,candidates
from collections import Counter
from copy import deepcopy
from zipfile import ZipFile
import re

def data(k):return load(D/(k+'.json'))
SPEC={
'access':['e3bd76582957f7f2f2ca51e02abb972e3f5d30f2447ceb3ad6cd4e8b0c61104d','81d142212745eacac51ea8bfbba26c5d49896664a1dad468c30532c8d1c4da0b'],
'travel':['e915280534643a512976c96e7ecf9bf4b27f9bbc1aa7a8c483bf2c8f8ff8bfe2'],
'joint':['c96e7720050f2c013994bd31a61c26a36aed26bde86d7e7454b92f77c697a355'],
'neighbours':['8e6a2063032d0dcc7d3c97687e95862666dce069fc98c06f531ae619cad7094a'],
'seat':['b0c110ce2bef09a1d322b8a7742b3403c6530b1cef61da1dbe2fded39899b005'],
}

def groups(k,r):
    assert r['status']=='completed' and not r['findings'] and 'error'not in r and r['runtime']==BASE['runtime']
    assert r['model']==data('final/views')['model'] and r['files']==selected()|dict(top=BASE['files']['cap'])
    assert r['source']==ref(D/'proof19.py')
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

def order(job):
    with ZipFile(ROOT/job['files'][1]['path']) as z:
        g=z.read('Metadata/plate_1.gcode')
    assert sha(g)==job['gcode_sha256']
    blocks=g.decode().split('; CHANGE_LAYER\n')
    for layer,x,y in [(56,16.5,19),(107,35,87.65),(107,35,119.65)]:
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

def first_layer(job):
    with ZipFile(ROOT/job['files'][1]['path'])as z:
        stage=z.read('Metadata/plate_1.gcode').decode().split('; CHANGE_LAYER\n')[1]
    assert '; Z_HEIGHT: 0.2\n' in stage
    bx,by=job['paths']['order'][0]['center_mm']
    # Count straight bottom-skin extrusions crossing the lid centerline.
    # A continuous pass from servo to outer bearing is required on layer one.
    role=None
    xy={}
    lines=[]
    for l in stage.splitlines():
        if l.startswith('; FEATURE: '):role=l.split(': ')[1].strip()
        if not l.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        cmd={k:float(t) for k,t in re.findall(r'\b([XYE])([-.0-9]+)',l.split(';')[0])}
        prev=xy.copy()
        xy.update({k:v for k,v in cmd.items() if k in 'XY'})
        if role!='Bottom surface' or cmd.get('E',0)<=0 or len(prev)!=2 or not l.startswith('G1 '):continue
        x1,x2=prev['X']-bx,xy['X']-bx
        if x1*x2>0 or x1==x2:continue
        y=69.75+by-(prev['Y']+x1/(x1-x2)*(xy['Y']-prev['Y']))
        lines.append(y)
    lines.sort()
    assert min(lines)<15 and max(lines)>124 and max(b-a for a,b in zip(lines,lines[1:]))<.75
    return dict(crossings=len(lines),start=round(lines[0],4),end=round(lines[-1],4),
                largest_spacing=round(max(b-a for a,b in zip(lines,lines[1:])),4))

def register():
    v=load(K18/'register.json')
    v.update(scope='K19 unpowered single drive. Use the K18 guided lower. Legacy tray excluded.',
             model=data('final/views')['model'],source=ref(K18/'register.json'),plate=ref(D/'holder/verified.json'),
             upper_only=ref(D/'upper/verified.json'),interface=ref(D/'interface/interface.json'),
             checks=[ref(D/(k+'.json')) for k in ['installed',*SPEC,'interface/compare']])
    v['stack_mm'].update(cover_top=154,minimum_crown_thickness=3.4)
    a=stock()['lid']
    v['installed']['cap'].update(supply='K19-holder or K19-upper',installed=a['step'],free_step=a['step'],stl=a['stl'],pose=a['pose'])
    v['installed']['frame-coupon']['supply']='K19-holder or reuse exact K18 half'
    assert all(a['installed']==selected()[a['role']] for a in v['installed'].values())
    return v

def exchange():
    refdata=data('interface/interface')
    assert refdata['model']==data('final/views')['model']
    assert refdata['source_solids']==3 and refdata['lid_top']==154 and len(refdata['tool_approaches'])==12
    assert refdata['overall_bounds']==[-41.5,-127.5,54,41.5,127.5,154]
    cert=data('interface/compare')
    assert cert['parent']==ref(D/'interface/interface.json') and cert['step']==refdata['step']
    assert cert['model']==refdata['model']
    for k,n in [('edges',1132),('faces',430)]:
        row=cert[k]
        assert row['match'] and row['total']==n and row['source_hash']==row['output_hash']
    assert data('interface/rejected')['status']=='failed'
    for k in ['left','right']:
        tray,=[o for o in data('neighbours')['groups'][0]['native_boolean_ledger']if o['label']=='tray '+k]
        assert not tray['empty_native_topology']
        assert [tray['result_metrics'][b][2]for b in ('bbox_min','bbox_max')]==[150.,154.]
    assert {k for k,v in selected().items() if BASE['files'][k]!=v}=={'cap'}

def run():
    assert __debug__
    exchange()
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
    assert data('roof/build')['status']=='replayed'
    for part in stock().values():
        m=part['mesh']
        assert m['connected_components']==1 and m['nonmanifold_edge_count']==m['boundary_edge_count']==0
    verify_installed(data('installed'),src)
    for k in SPEC:groups(k,data(k))
    first=[]
    for key,keys in [('holder',('lid','frame-coupon')),('upper',('lid',))]:
        plate=data(key+'/verified')['job']
        assert plate['filaments'][0]['support_g']==plate['filaments'][0]['prime_tower_g']==0
        assert plate['settings']==load(K18/'holder/verified.json')['job']['settings']
        assert [o['stl']for o in plate['paths']['order']]==[stock()[k]['stl'] for k in keys]
        assert all(o['max_source_error_mm']<.0001 for o in plate['paths']['order'])
        assert plate['paths']['order'][0]['layers']==155 and plate['paths']['order'][0]['pose']=='assembly Z up'
        assert not data(key+'/K19-'+key)['sliced_plates'][0]['warning_message']
        order(plate)
        first.append(first_layer(plate))
    assert first[0]==first[1]
    print('Lid first layer in both jobs',first[0])
    assert data('detail/views')['files']==selected() and data('detail/reopen')['reopen']['error_count']==0
    assert data('detail/reopen')['model']==data('detail/views')['model']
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
    n=sum(len(g['native_boolean_ledger']) for k in SPEC for g in data(k)['groups'])
    print(len(checked),'source and artifact files. 51 controls and 179 pairs.',n,'fit checks.',len(SPEC),'rejection tests.')
if __name__=='__main__':
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',register())
    run()
