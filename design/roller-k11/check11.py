"""Verify retained K11 data without launching a CAD or printer process."""
import base64
import csv
import re
import copy
import importlib.util
import zipfile
from collections import Counter
from k11 import D, K10, ROOT, load, save, sha, ref, read, selected, selected10, parts, sys, json, math
sys.path.insert(0, str(K10.parent/'roller-k10-review'))
spec=importlib.util.spec_from_file_location('k10_review',K10.parent/'roller-k10-review/check.py')
review=importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
topology,references=review.topology,review.references
from scan import candidates
from print11 import JOBS, stock

# Fixed order, operations, expected non-empty results and independent controls.
# Includes positive controls, intentional intersections and subtractive deltas.
SPEC = {
 'travel': [
 (34, '166d2c90ac104ce63f11e864489468f9f9810259bf2b909a0723b4eccaff5ac3',
  [*range(11),*range(26,34)], [27,28,29])],
 'paths': [
 (42, '2b6824ba8b1c68e82f61bddc7b86eafc5dccac88f37f4690936b88f9f6fb9cbd',
  [*range(10),11,16,22,29,34,39,40], []),
 (26, '7aa956c65af09f96b099791bf2c08abbca545496c715b3348a88e5c0b4d32803',
  [0,1,2,3,4,6,10,11,12,13,15,17,19,21,24], [12])],
 'stops': [
 (63, '9cf2d50694be705fc1e5efc2410c00f77fee006fc979de6bcd75957374fb13d5',
  [*range(7),22,23,27,28,29,30,46,50,51,52,53,59,61,62], [22,23,46,59]),
 (19, 'ac1069998dfda5f9b49a8122d2e17fb4bd8d245377f9a4959b34d743fee1cb5b',
  [0,1,2,3,10,17,18], [])],
 'mating': [
 (21, '5cd07c6a1b013dcb97334a5acf874a55c1fef00a2bbb27dbc5b98b97ea8aaf9b',
  [0,1,2,3,4,9,11,13,15,16,17,18,20], [10,12,14]),
 (11, 'c4f46a8eece55c97288281528f3a5ccbc492e8148dedda7bab30e06f501d644e',
  [0,1,2,3,4,5,10], [])]
}

def report(name):
    return load(D/(name+'.json'))

def native(model):
    with zipfile.ZipFile(ROOT/model['path']) as z:
        return json.loads(z.read('model.json'))

def check_groups(name, r, src):
    assert r['unexpected']==[] and r['runtime']==src['runtime']
    expected=selected()
    if name=='travel':
        assert r['status']=='completed' and r['script']==ref(D/'travel11.py')
    elif name=='mating':
        reg=load(K10/'register.json')['printed']
        expected.update({'raw-donor':reg['donor-servo-adapter']['step'],'raw-inner':reg['short-inner']['step']})
    else:
        assert r['status']=='completed' and r['base']==ref(D/'k11.py')
        expected.update({'prior-frame':selected10()['frame'],'prior-hub':selected10()['receiver']})
    assert r['files']==expected
    for g,(n,digest,hits,exceptions) in zip(r['groups'],SPEC[name],strict=True):
        rows=g['native_boolean_ledger']
        assert len(rows)==len(g['expect_empty'])==n
        assert sha(json.dumps([(v['label'],v['operation']) for v in rows],ensure_ascii=True).encode())==digest
        assert g['controls']==sorted(set(hits)^set(exceptions))
        for i,row in enumerate(rows):
            empty=i not in hits
            assert row['id']==i and g['expect_empty'][row['label']] is empty
            topology(row,row['scratch_body_id'],empty,row['result_metrics'])

def installed(r,src):
    assert r['model']==src['model'] and r['runtime']==src['runtime']
    assert r['source']==ref(D/'release/review/views.json') and r['source_metrics_preserved'] is True
    assert (r['features'],r['views'])==(55,29)
    labels={str(i):f'{side}/{k}' for side in ('left','right') for k,i in src[side].items()}
    assert r['included']==labels|{'31':'frame'}
    ids=sorted(map(int,r['included']))
    bounds={int(i):v for i,v in src['poses'].items()}
    assert set(bounds)==set(range(1,56)) and len(ids)==r['self_controls']==53
    assert set(bounds)-set(ids)=={38,39}
    assert len(r['trial'])==21 and r['trial']==sorted(native(src['model'])['views'][2]['visible_body_ids'])
    width=max(bounds[i]['bbox_max'][1]for i in ids)-min(bounds[i]['bbox_min'][1]for i in ids)
    assert r['width_mm']==round(width,4)==296.6 and r['padding_mm']==.501
    pairs=candidates(ids,bounds,.501)
    crop=candidates(r['trial'],bounds,.501)
    assert r['all_pairs']==math.comb(len(ids),2) and r['excluded_by_bounds']==r['all_pairs']-len(pairs)
    assert len(pairs)==r['candidates']==162 and len(crop)==r['trial_candidates']==51
    assert len(crop-pairs)==r['trial_extra']==23
    jobs=[(i,i) for i in sorted(bounds)]+sorted(pairs|crop)
    assert len(r['operations'])==len(jobs)
    assert r['nonempty']==[[1,3],[2,4]]
    for j,(row,(a,b)) in enumerate(zip(r['operations'],jobs,strict=True)):
        assert (row['body_a'],row['body_b'],row['scratch'],row['block'])==(a,b,56+j%55,j//55*55)
        topology(row,row['scratch'],a!=b and [a,b] not in r['nonempty'],row['metrics'])
        if a==b:
            assert all(math.dist(row['metrics'][k],bounds[a][k])<.01 for k in ('bbox_min','bbox_max'))
    warnings=r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings)=={3:1,4:1,17:5,18:5,31:12,38:6}

def register():
    old=load(K10/'register.json')
    sources=stock()
    choices=selected()
    data=dict(scope='K11 one unpowered drive. Trial quantities only.',model=report('release/review/views')['model'],
              plates=ref(D/'plates/verified.json'),hardware={},installed={},gauges={},bench_tool={})
    for k,v in old['hardware'].items():
        data['hardware'][k]=dict(quantity=v['trial'],description=v['description'])
    jobs={k:j for j,layout in JOBS.items() for k,x,y in layout}
    for k,v in old['printed'].items():
        if not v['trial']:continue
        part=sources[k]
        data['installed'][k]=dict(quantity=1,role=v['role'],installed=choices[v['role']],
            free_step=part['step'],stl=part['stl'],pose=part['pose'],supply=jobs.get(k,'K10 AMS after inspection'),
            material='TPU for AMS' if k in ('cushion','liner') else 'PETG Basic')
    for k in ['strap-end','nut-slot','tool']:
        part=sources[k]
        table='bench_tool' if k=='tool' else 'gauges'
        data[table][k]=dict(quantity=1,pose=part['pose'],stl=part['stl'],free_step=part['step'],
                           supply=jobs.get(k,'K10 AMS after inspection'),material='PETG Basic')
    assert set(data['installed'])-jobs.keys()=={'nut','short-inner','wheel-center','liner'}
    assert len(data['installed'])==12 and set(jobs)-set(data['installed'])==set(data['gauges'])
    return data

def check_slots():
    # Only the side-load groups are relevant. K11 frame additions lie at
    # 48.49..56.91 and cannot reach the Y19/95/117 fastener sweeps.
    path=K10.parent/'roller-kit/mounting.json'
    assert sha(path.read_bytes())=='eeef31c6a30806c04a4b1a9a92ca1f53ea7dd77a6309f1da2af3be2c59f16f0e'
    r=load(path)
    assert r['status']=='screen passed' and r['preserved'] and not r['unexpected']
    read(r['script'])
    old=selected10()
    for k in 'servo frame frame-coupon strap saddle servo-keeper keeper-in keeper-out bearing1 bearing2'.split():
        assert r['files'][k]==old[k]
        read(old[k])
    for g,(name,n) in zip(r['groups'][2:],[('strap',41),('saddle',73)],strict=True):
        assert g['name']=='Side load '+name and len(g['native_boolean_ledger'])==n
        for i,row in enumerate(g['native_boolean_ledger']):
            assert row['id']==i and g['expect_empty'][row['label']]==(i not in g['controls'])
            topology(row,row['scratch_body_id'],i not in g['controls'],row['result_metrics'])

def check_model(src):
    old=load(K10/'review/views.json')
    assert src['files']==selected() and src['prior']==old['model']
    assert src['runtime']==old['runtime']==report('final/build')['runtime']
    assert src['features']==55 and len(src['views'])==29
    prior=native(old['model'])
    doc=native(src['model'])
    assert doc['views']==prior['views'] and doc['document']==prior['document']
    for k in ('left','right','singles','views'):assert src[k]==old[k]
    for k,v in parts().items():
        i=(src['left']|src['singles'])[k]
        f=prior['body_features'][i-1]
        assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(old['files'][k])
        f.update(file_name='K11 '+k+'.step',data_base64=base64.b64encode(read(v['step'])).decode())
        if k!='cushion_contact':
            mesh=v['mesh']
            assert mesh['connected_components']==1 and mesh['boundary_edge_count']==mesh['nonmanifold_edge_count']==0
    assert doc['body_features']==prior['body_features']
    assert all(v==old['poses'][i] for i,v in src['poses'].items() if int(i) not in (5,6,7,8,31,38))
    for k,n in [('review',29),('section',4),('detail',9)]:
        info=report('release/'+k+'/views')
        opened=report('release/'+k+('/detail' if k=='detail' else '/reopen'))
        assert opened['model']==info['model'] and opened['runtime']==info['runtime']==src['runtime']
        assert n==len(info['views']) and info['views']==[v['name'] for v in native(info['model'])['views']]
        if k!='detail':
            assert opened['views_match'] and opened['unchanged'] and opened['reopen']['error_count']==0
            assert opened['reopen']['feature_count']==info['features'] and opened['reopen']['named_views']==n

def check_plates(r):
    assert list(r['plates'])==list(JOBS) and r['seconds']==31177 and round(r['grams'],3)==211.790
    assert r['changes']==1 and round(r['estimated_USD'],2)==2.99
    for k,layout in JOBS.items():
        p=r['plates'][k]
        assert p['settings']['enable_support']=='0' and p['settings']['print_sequence']=='by object'
        assert all(x['support_g']==0 for x in p['filaments'])
        for (name,x,y),row in zip(layout,p['paths']['order'],strict=True):
            assert (name,x,y)==(row['name'],*row['center_mm']) and row['stl']==stock()[name]['stl']
            assert row['max_source_error_mm']<1e-4

def reject(func,record,edit):
    bad=copy.deepcopy(record)
    edit(bad)
    try:func(bad)
    except AssertionError:return
    raise AssertionError('mutation accepted')

def check_print_set(folder, jobs, expected_jobs, min_rows):
    """Verify the individual project/slice pairs and bench sheets without a second ZIP."""
    assert len(jobs) == expected_jobs
    card = (folder / 'PRINT.md').read_text(encoding='utf8')
    links = re.findall(r'\]\(([^)]+\.3mf)\)', card)
    assert [(folder / path).resolve() for path in links] == [
        ROOT / job['files'][0]['path'] for job in jobs.values()
    ], 'Job links must open every editable project in assembly order'
    for name, job in jobs.items():
        stem = 'K20-' + name if folder.name == 'roller-k20' and not name.startswith('0') else name
        for suffix, source in zip(('.3mf', '.gcode.3mf'), job['files'][:2], strict=True):
            assert source['path'].endswith('/' + stem + suffix), source['path']
            read(source)  # Check the recorded size and SHA-256, including reused earlier jobs.

    with (folder / 'measurements.csv').open(encoding='utf8', newline='') as stream:
        rows = list(csv.reader(stream))
    assert len(rows) > min_rows and all(len(r) == 7 and not any(r[3:]) for r in rows[1:])
    for page in ('PRINT.md', 'README.md', 'review.html'):
        text = card if page == 'PRINT.md' else (folder / page).read_text(encoding='utf8')
        for target in re.findall(r'(?:\]\(|(?:src|href)=")([^)"\n]+)', text):
            if not target.startswith(('https://', 'http://', '#')):
                assert (folder / target.split('#')[0]).is_file(), target


def check_rejected_drafts():
    rejects=D/'rejected-do-not-print.zip'
    assert sha(rejects.read_bytes())=='cc1a6440565b253bede785c488e69f9033106ab51653cad7e46e6f874defb82e'
    with zipfile.ZipFile(rejects) as z:
        assert len(z.namelist())==46 and z.testzip() is None
        assert json.loads(z.read('service.json'))['unexpected']==['L donor/frame','R donor/frame']
        assert json.loads(z.read('chassis.json'))['status']=='incomplete'

def main():
    if not __debug__:raise RuntimeError('Checks need normal Python, without -O')
    src=report('release/review/views')
    check_model(src)
    check_slots()
    for path,digest in report('final/build')['sources'].items():assert sha((ROOT/path).read_bytes())==digest
    for name in SPEC:check_groups(name,report(name),src)
    r=report('installed')
    installed(r,src)
    p=report('plates/verified')
    check_plates(p)
    if sys.argv[1:]==['--register']:
        assert not (D/'register.json').exists()
        save(D/'register.json',register())
    assert register()==report('register')
    receipts=set()
    for name in [*SPEC,'installed','final/build','plates/verified','register',
                 'release/review/views','release/review/reopen','release/section/views','release/section/reopen',
                 'release/section/detail','release/detail/views','release/detail/detail']:
        for rec in references(report(name)):
            read({k:rec[k] for k in ('path','bytes','sha256')})
            receipts.add(rec['path'])
    for edit in [lambda d:d['operations'].pop(),lambda d:d['nonempty'].clear(),
                 lambda d:d['operations'][54].update(empty_native_topology=True),
                 lambda d:d.update(source_metrics_preserved=False),lambda d:d['trial'].pop()]:
        reject(lambda d:installed(d,src),r,edit)
    for edit in [lambda d:d['groups'][0]['controls'].pop(),
                 lambda d:d['groups'][0]['expect_empty'].update({'L 0.61 frame':True}),
                 lambda d:d['groups'][1]['native_boolean_ledger'][1].update(operation='cut')]:
        reject(lambda d:check_groups('stops',d,src),report('stops'),edit)
    reject(check_plates,p,lambda d:d['plates']['04-Integrated-frame']['settings'].update(enable_support='1'))
    check_print_set(D, p['plates'], expected_jobs=4, min_rows=25)
    check_rejected_drafts()
    print(len(receipts),'files verified. 55 controls, 185 installed candidates, 2 spline flags, 216 other operations. 9 mutations rejected.')

if __name__=='__main__':main()
