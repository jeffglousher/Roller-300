"""Reconcile the recorded native checks with the selected parts and issued print projects."""
from register_m5 import *
from verify import proof, m3_checks
from paths_retry import surrounding
import re

def assert_source(d):
    assert d['preserved'] and not d['release'] and d['source']==source()
    assert d['runtime']==runtime_receipt()
    for v in [*d['source'].values(),d['script'],d['base']]:read(v)
    if 'files' in d:
        assert d['files']==selected()
        for item in d['files'].values():read(item)

def check_fit():
    total=controls=0
    for name,counts in [('seats',[16,88]),('pilot',[31,9]),('staged',[41])]:
        d=load(C/(name+'.json'))
        assert_source(d)
        proof(d,counts)
        total+=sum(counts)
        controls+=sum(len(g['controls'])for g in d['groups'])
        if name=='seats':
            read(d['runner'])
            a,b=[g['expect_empty']for g in d['groups']]
            for k in ('frame-coupon','wheel-center','after join'):
                assert a['extra '+k] and a['missing '+k]
            for hand in ('side +Y','negative Y'):
                for k in ('case','driver','receiver unit','bearing unit','tie'):assert b[hand+' '+k]
            assert b['upper float'] and not b['reject too low servo']
        elif name=='pilot':
            a,b=[g['expect_empty']for g in d['groups']]
            assert a['pilot vs bare tie'] and not a['locked rejects'] and not a['loose hardware blocks']
            assert a['counterbore at 1.90'] and not a['inward overtravel rejected']
            assert b['opposite center lowered'] and b['center lowered frame-coupon']
        else:
            a=d['groups'][0]['expect_empty']
            assert not a['retained center cannot leave'] and a['whole center fits'] and a['negative hand']
    # Preserve the invalid stage exactly as recorded. Require the collision,
    # including its axial extent, and reject every additional discrepancy.
    t=load(C/'travel.json')
    assert_source(t)
    assert t['status']=='findings' and t['unexpected']==['guide pass axle']
    assert t['references']=={k:dict(sha256=sha(raw))for k,raw in surrounding()}
    assert len(t['groups'])==4
    for i,(g,n)in enumerate(zip(t['groups'],(62,30,66,86))):
        rows=g['native_boolean_ledger']
        assert len(g['controls'])==[27,8,10,10][i]
        for imp in g['imports']:
            test,=[v for v in rows if v['label']=='positive '+imp['role']]
            assert test['id']in g['controls'] and test['source_body_id']==test['tool_body_id']==imp['body_id']
        if i==0:
            bad,=[v for v in rows if v['empty_native_topology']!=g['expect_empty'][v['label']]]
            assert bad['label']=='guide pass axle' and not bad['empty_native_topology']
            m=bad['result_metrics']
            assert m['triangle_count']>0 and abs(m['bbox_min'][1]-138)<.001 and abs(m['bbox_max'][1]-145.6)<.001
            # Compare the observed topology against the independently required
            # obstruction. No modification to the stored expectation or record.
            expected=dict(g['expect_empty'])
            expected[bad['label']]=False
            assert all(expected['encloses '+k]for k in ('wheel','wheel-center','trim','tread_contact','rim-ring'))
            assert not expected['shoulder intrusion'] and not expected['reject off-clock']
            m3_checks['ledger'](dict(g,expect_empty=expected),n,t['files'])
        else:
            m3_checks['ledger'](g,n,t['files']|t['references'])
            if i<3:assert not g['expect_empty']['reject displaced entry']
        total+=n
        controls+=len(g['controls'])
    fail=load(C/'guide.json')
    assert fail['status']=='incomplete' and 'inward overtravel rejected' in fail['error']
    print(total,'native operations including',controls,'controls, one rejected guide sequence. Separate staged exchange checked.')

def assembly():
    d=load(C/'M5/views.json')
    assert_source(d)
    e=load(C/'M5/reopen.json')
    assert d['status']=='replayed' and e['model']==d['model'] and e['runtime']==d['runtime']
    assert e['unchanged'] and e['views_match'] and e['reopen']['error_count']==0
    model=ROOT/d['model']['path']
    read(d['model'])
    with zipfile.ZipFile(model) as z:v=json.loads(z.read('model.json'))
    assert len(v['document']['history']['features'])==d['features']==59
    assert [row['name']for row in v['views']]==d['views']
    ids=[set(row['visible_body_ids'])for row in v['views']]
    assert list(map(len,ids))==[57,1,21,12,21,10,20,21,39,1]
    left,right,s=d['left'],d['right'],d['singles']
    assert set(left)==set(right) and len(left)==28
    assert ids[0]==set(left.values())|set(right.values())|{s['frame']}
    assert ids[1]=={s['frame']} and ids[-1]=={s['frame-coupon']}
    assert ids[2]=={i for k,i in left.items()if k.split('.')[0]not in ('wheel','trim','rim-ring','tread_contact')}|{s['frame-coupon'],s['wheel-center']}
    assert ids[2]==ids[4]==ids[7] and ids[6]==ids[2]-{left['axle']}
    assert {str(i)for i in ids[0]|ids[2]}==set(d['poses'])
    dims=[d['poses'][str(i)]for i in ids[0]]
    width=max(v['bbox_max'][1]for v in dims)-min(v['bbox_min'][1]for v in dims)
    assert abs(width-296.6)<.001
    assert len(e['captures'])==6
    for row in e['captures']:read(row['photo'])
    for name in ('integral','half','caps','cuts'):
        q=load(C/name/'build.json')
        assert q['status']=='replayed' and not q['release'] and q['runtime']==d['runtime']
        for item in [*q['inputs'],q['model']]:read(item)
        for part in q['parts'].values():
            read(part['step'])
            if 'stl'in part:
                read(part['stl'])
                m=part['mesh']
                assert m['connected_components']==1 and m['boundary_edge_count']==m['nonmanifold_edge_count']==0

def checks():
    assert __debug__
    assembly()
    check_fit()
    b=build()
    assert b==load(C/'register.json') and len(b['printed'])==15
    assert b['totals']['trial']==dict(pieces=11,seconds=32505,grams='225.85',PETG='222.59',TPU='3.26')
    assert b['totals']['vehicle']['grams']=='1069.04'
    assert b['baseline_g']==dict(P1_original='500.87',P1_same_profile='231.31')
    old=load(C/'p1-matched.json')['plates']
    matched=grams(old['spine'])+2*(sum(grams(v)for k,v in old.items()if k not in ('spine','stub'))+
            sum(Decimal(b['printed'][k]['grams'])for k in ('wheel','tread','rim-ring')))
    assert matched==Decimal('1014.31')
    for k in ('frame','frame-coupon','keeper-in','keeper-out','servo-keeper'):
        assert 'Overhang wall'not in b['printed'][k]['flags']
    for doc in C.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf8')):
            assert (C/link).is_file(),link
    if (C/'bindings.json').exists():
        for v in load(C/'bindings.json'):read(v)
    assert sum(i.stat().st_size for i in C.rglob('*')if i.is_file())<=16*1024**2
    print('M5 assembly, 10 views, 15 editable projects, 11 trial pieces and matched estimates verified. Physical release HOLD.')
if __name__=='__main__':checks()
