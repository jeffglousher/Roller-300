"""Read-only retained review checks. Run py -B design/roller-k10-review/check.py."""
import copy
import csv
import hashlib
import json
import math
import re
from collections import Counter
from scan import HERE, D, candidates, load, read, ref
from base10 import selected10


def topology(row, body, empty, metrics):
    assert row['empty_native_topology'] is empty and metrics['id'] == body
    assert re.fullmatch('[0-9a-f]{64}', row['full_topology_sha256'])
    counts = row['native_topology_counts']
    assert set(counts) == {'faces', 'edges'}
    data = row['raw_native_topology']
    if empty:
        assert counts == dict(faces=0, edges=0)
        assert data == dict(body_id=body, faces=[], edges=[])
        raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
        assert row['full_topology_sha256'] == hashlib.sha256(raw).hexdigest()
        assert metrics['triangle_count'] == metrics['vertex_count'] == 0
        assert metrics['bbox_min'] is None and metrics['bbox_max'] is None
    else:
        assert data is None and counts['faces'] > 0 and counts['edges'] > 0
        assert metrics['triangle_count'] > 0 and metrics['vertex_count'] > 0
        assert all(math.isfinite(a) and math.isfinite(b) and a < b for a,b in
                   zip(metrics['bbox_min'], metrics['bbox_max'], strict=True))


def installed(r, source):
    assert r['model'] == source['model'] and r['runtime'] == source['runtime']
    assert r['source'] == ref(D/'review/views.json') and r['source_metrics_preserved'] is True
    assert r['code'] == [ref(HERE/n) for n in ['installed.py','occurrences.py','scan.py']]
    assert (r['features'], r['views']) == (55,29)
    labels = {str(i):f'{side}/{k}' for side in ['left','right'] for k,i in source[side].items()}
    labels[str(source['singles']['frame'])] = 'frame'
    assert r['included'] == labels
    ids = sorted(map(int, labels))
    bounds = {int(k):v for k,v in source['poses'].items()}
    assert set(bounds)-set(ids) == {38,39} and len(ids) == r['self_controls'] == 53
    width = max(bounds[i]['bbox_max'][1] for i in ids)-min(bounds[i]['bbox_min'][1] for i in ids)
    assert round(width,4) == r['width_mm'] == 296.6
    assert r['padding_mm'] == .501 and r['all_pairs'] == math.comb(len(ids),2)
    pairs = candidates(ids, bounds, .501)
    assert len(pairs) == r['candidates'] == 162 and r['excluded_by_bounds'] == r['all_pairs']-162
    hits = [[1,3],[2,4]]
    assert r['nonempty'] == hits
    expected = [(i,i) for i in ids]+sorted(pairs)
    for j,(row,(a,b)) in enumerate(zip(r['operations'], expected, strict=True)):
        assert (row['body_a'],row['body_b']) == (a,b)
        assert row['block'] == j//54*54 and row['scratch'] == 56+j%54
        topology(row,row['scratch'],a != b and [a,b] not in hits,row['metrics'])
        if a == b:
            assert all(math.dist(row['metrics'][k],bounds[a][k]) < .01 for k in ['bbox_min','bbox_max'])
    warnings = r['summary_warnings']
    assert all(w['code']=='holes_overlap' and w['confirmed'] is False for w in warnings)
    assert Counter(w['body_id'] for w in warnings) == {3:1,4:1,17:5,18:5,31:12,38:6}


def interfaces(r, source):
    assert r['selected'] == ref(D/'review/views.json') and r['runtime'] == source['runtime']
    parts = selected10()
    keys = 'servo opposite donor receiver cushion_contact'.split()
    assert r['files'] == {k:parts[k] for k in keys}
    for value in r['files'].values():
        read(value)
    group, = r['groups']
    expected = {'positive '+k:False for k in keys+['spline extent','undersize mask']}
    for side in ['left ', 'right ']:
        expected.update({side+'adapter vs spline':False, side+'outside undersized mask':False,
                         side+'outside spline extent':True, side+'hub vs cushion installed':True,
                         side+'inward 0.34 mm':True, side+'inward 0.36 mm':False})
    assert group['expect_empty'] == expected and group['controls'] == list(range(19))
    for i,(row,label) in enumerate(zip(group['native_boolean_ledger'],expected,strict=True)):
        assert row['id'] == i and row['label'] == label
        assert row['operation'] == ('cut' if 'outside' in label else 'intersect')
        topology(row,row['scratch_body_id'],expected[label],row['result_metrics'])


def references(node):
    if isinstance(node,dict):
        if {'path','bytes','sha256'} <= node.keys():
            yield node
        for value in node.values():
            yield from references(value)
    elif isinstance(node,list):
        for value in node:
            yield from references(value)


def main():
    receipts = set()
    ledgers = ['review/views','register','drive-proof','stack-proof','lock-proof','push-proof',
               'bindings','print/plates','../roller-k10-ams/plates/verification','../roller-k10-ams/rings/build']
    for name in ledgers:
        for item in references(load(D/(name+'.json'))):
            expected = ref(D.parents[1]/item['path'])
            assert all(expected[k]==item[k] for k in ['bytes','sha256'])
            receipts.add(item['path'])
    assert len(receipts)==196
    for page in [HERE/'README.md', D.parents[1]/'K10-REVIEW.md']:
        for href in re.findall(r'\]\(([^)]+)\)', page.read_text(encoding='utf8')):
            assert (page.parent/href).is_file(), href
    source = load(D/'review/views.json')
    read(source['model'])
    first, second = load(HERE/'installed.json'), load(HERE/'interfaces.json')
    installed(first,source)
    interfaces(second,source)
    for name in ['captures','spline/views','spline/reopen','spline/detail','detail/views','detail/detail']:
        doc = load(HERE/(name+'.json'))
        assert doc['runtime'] == source['runtime']
        for k in ['model','source','script']:
            if k in doc:
                read(doc[k])
        for row in doc.get('captures',[]):
            read(row['photo'])
    assert load(HERE/'captures.json')['model'] == source['model']
    for path in re.findall(r'<img src="([^"]+)"',(HERE/'review.html').read_text(encoding='utf8')):
        assert (HERE/path).is_file()
    with (HERE/'measurements.csv').open(encoding='utf8',newline='') as f:
        assert all(len(row)==7 and row[-4:]==['']*4 for row in list(csv.reader(f))[1:])
    for check, original, mutate in [
        (installed,first,lambda r:r['operations'].pop()),
        (installed,first,lambda r:r['operations'].__setitem__(3,r['operations'][2])),
        (installed,first,lambda r:r['operations'][53].update(empty_native_topology=True)),
        (installed,first,lambda r:r['operations'][-1]['metrics'].update(vertex_count=1)),
        (installed,first,lambda r:r.update(source_metrics_preserved=False)),
        (interfaces,second,lambda r:r['groups'][0]['native_boolean_ledger'][-1].update(empty_native_topology=True)),
    ]:
        damaged = copy.deepcopy(original)
        mutate(damaged)
        try:
            check(damaged,source)
        except (AssertionError,ValueError):
            continue
        raise AssertionError('Invalid ledger accepted')
    print('K10 review verified: 196 files, 53 controls, 162 installed pairs, 2 flagged, 19 interface operations, 6 mutations rejected.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main()
