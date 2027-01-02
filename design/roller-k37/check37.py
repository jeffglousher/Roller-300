"""Check preserved K36 evidence and the incremental tire assembly and toolpaths."""
import base64
import math
import json
from zipfile import ZipFile
from tire37 import D,F,V,k,w,stock,profile,FREE,SEAT
from plate37 import P, PROJECT, SETTINGS, REQUIRED, pack
from check36 import check_fit, verify as verify36


def check():
    assert __debug__
    verify36()
    s = stock()
    assert s['free_section']==profile(FREE) and s['seated_section']==profile(SEAT)
    mesh = s['print_part']['mesh']
    assert mesh['connected_components']==1 and not mesh['boundary_edge_count'] and not mesh['nonmanifold_edge_count']
    assert abs(mesh['bbox_max_mm'][0]-123.6)<.001
    assert abs(mesh['bbox_max_mm'][1]-mesh['bbox_min_mm'][1]-13.2)<.001
    v = k.load(F/'views.json')
    opened = k.load(F/'reopen.json')
    fit = k.load(D/'fit.json')
    assert v['script']==k.ref(D/'review37.py') and fit['script']==k.ref(D/'fit37.py')
    assert fit['model']==v['model']==opened['model'] and fit['views']==k.ref(F/'views.json')
    assert v['source']==V['model'] and v['runtime']==opened['runtime']==fit['runtime']==V['runtime']
    assert opened['views_match'] and opened['unchanged'] and not opened['reopen']['error_count']
    d = k.native(v['model'])
    prev = k.native(V['model'])
    assert d['body_features'][:54]==prev['body_features'] and d['views'][:70]==prev['views']
    assert d['document']['history']['features'][:54]==prev['document']['history']['features']
    assert len(d['body_features'])==len(d['document']['history']['features'])==opened['reopen']['feature_count']==56
    assert len(d['views'])==opened['reopen']['named_views']==73
    assert [x['name'] for x in d['views']]==V['views']+v['views']
    assert set(d['views'][70]['visible_body_ids'])==set(v['active'])==set(V['active'])|{55,56}
    assert set(d['visibility']['hidden_body_ids'])==set(range(1,57))-set(v['active'])
    for view,cap in zip(d['views'][70:],opened['captures'],strict=True):
        assert view['name']==cap['view']
        k.read(cap['photo'])
    assert base64.b64decode(d['body_features'][54]['data_base64'])==k.read(v['contact'])
    assert v['contact']==fit['files']['seat']==s['contact']['step']
    assert fit['files']['free']==s['print_part']['step']
    assert fit['prior']==[k.ref(w.F/'scan.json'), k.ref(w.D/'service.json'), k.ref(w.D/'order.json')]
    for name in ('frame','cap','bare'):
        assert fit['files'][name]==k.load(w.D/'service.json')['files'][name]
    p = {int(i):m for i,m in v['metrics'].items()}
    assert {str(i):m for i,m in p.items() if i<=54}==V['metrics']
    assert set(p)==set(v['active']) and fit['restored']
    assert abs(max(m['bbox_max'][1] for m in p.values())-min(m['bbox_min'][1] for m in p.values())-295.8)<.001
    plan = {pair for pair in k.candidates(set(p),p,.501) if max(pair)>54}
    assert len(plan)==10 and {(53,55),(54,56)}<=plan
    plan |= {(i,i) for pair in plan for i in pair}
    for row in fit['rows']:
        a,b = row['pair']
        plan.remove((a,b))
        m = row['metrics']
        assert (a==b)==(not row['empty_native_topology'])==(row['native_topology_counts']['faces']>0)
        assert (a==b)==(m['triangle_count']>0)==(m['vertex_count']>0)
        if a==b:
            assert all(math.dist(p[a][key],m[key])<.01 for key in ('bbox_min','bbox_max'))
    assert not plan
    check_fit(fit,[(47,20)],[])
    g, = fit['groups']
    for side in ('near','far'):
        expect = g['expect_empty']
        assert not expect[side+' free ring needs stretch'] and expect[side+' nominal seated']
        for delta in (-.45,-.2,.2,.45):
            assert expect[side+' shift '+str(delta)]==(abs(delta)<.25)
    print('K37 replay, 75 added pairs, controls and tire service passed')
    a = k.load(P/'audit.json')
    for ref in a['files']:
        k.read(ref)
    assert k.ref(PROJECT) in a['files'] and a['engine']==pack.engine() and a['source']==s['print_part']['stl']
    assert a['source_error_mm']<.0001 and a['geometry']['passed'] and a['margin_mm']>4.39
    assert a['settings']==SETTINGS|REQUIRED
    with ZipFile(PROJECT) as z:
        assert z.testzip() is None and not any(n.endswith('.gcode') for n in z.namelist())
        cfg = json.loads(z.read(pack.CONF))
        assert all(cfg[n]==v for n,v in a['settings'].items())
    row, = k.load(P/'slice.json')['sliced_plates']
    assert not row['warning_message'] and not row['filament_change_times']
    assert row['filaments'][0]['total_used_g']==a['grams'] and abs(row['total_predication']-a['seconds'])<1
    assert abs(a['inertia']['deposited_g']-a['grams'])<.01
    paths = a['paths']
    assert paths['layers']==66 and paths['checked_loops']==sum(paths['paths_per_layer'])==218
    assert paths['paths_per_layer'][5:59]==[3]*54 and paths['max_uncovered_arc_per_loop_mm']<.1
    print('One relaxed TPU band, 66 layers, 218 perimeter paths passed')


if __name__=='__main__':
    check()
