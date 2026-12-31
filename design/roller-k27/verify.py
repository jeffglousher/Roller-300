"""Replay the saved K27 native study. Only probes in memory change the model."""
import base64
import copy
import json
from itertools import combinations
from pathlib import Path

from layout import BASE, D, MODEL, REVIEW, VENDOR, k
from design_organic_wheel import mesh_review


def replay(c, d, baseline):
    raw = json.dumps(d, separators=(',', ':'))
    result = c.call('cad_load_project_model', {'model_json': raw})
    assert not result['scene']['errors'], str(result['scene']['errors'])[:240]
    assert len(result['document']['features']) == len(d['document']['history']['features'])
    saved = json.loads(c.call('cad_project_model', {})['value'])
    assert saved['body_features'] == d['body_features']
    assert saved['document']['history'] == d['document']['history']
    assert saved['views'] == d['views']
    scene = {v['id']: v for v in result['scene']['bodies']}
    comp = c.call('cad_compare_solids', {})
    assert not comp['error_count']
    met = {v['id']: v for v in comp['bodies']}
    assert set(scene) == set(met) >= set(baseline)
    for i, row in baseline.items():
        assert all(met[i][key] == x for key, x in row.items() if key != 'name'), i
    return scene, met


def place_copy(doc, src, dest, mirror=False, x=0., y=0.):
    h = doc['document']['history']
    n = h['rollback_index'] + 1
    assert n == len(h['features']) + 1
    label = f'Copy{dest}'
    h['features'].append(dict(id=n, name=label, kind='move_copy', suppressed=False,
                              status=dict(state='ok')))
    h['rollback_index'] = n
    doc['body_features'].append(dict(
        type='move_copy', feature_id=n, name=label, body_ids=[src], copy=True,
        result_body_ids=[dest], pivot=dict(x=0., y=0., z=123.),
        rotation=[0., 0., 1., 0.] if mirror else [0., 0., 0., 1.],
        translation=dict(x=x, y=y, z=0.)))


def check_bounds(row, original, mirror=False):
    for edge, other in [('bbox_min', 'bbox_max'), ('bbox_max', 'bbox_min')]:
        want = list(original[edge])
        if mirror:
            want[:2] = [-v for v in original[other][:2]]
        assert max(abs(a-b) for a, b in zip(row[edge], want)) < .001, (row['id'], want)


def common(c, original, poses, ids, hand):
    doc = copy.deepcopy(original)
    reverse = hand == '-Y'
    mirror = {n: i + 50 for n, i in ids.items() if n != 'bed'}
    if reverse:
        for n, i in mirror.items():
            place_copy(doc, ids[n], i, mirror=True)
    here = {**ids, **(mirror if reverse else {})}
    sign = -1. if reverse else 1.
    place_copy(doc, here['seat'], 80, y=.4*sign)
    place_copy(doc, here['lead'], 81, x=-.9*sign)
    probes = {}

    def test(a, b, purpose, nonempty=False):
        j = k.probe(doc, len(probes), a, b)
        probes[j] = (a, b, purpose, nonempty)

    for n, i in here.items():
        test(i, i, 'self ' + n, True)
    test(80, here['bed'], 'seat offset 0.40 mm outboard', True)
    test(81, here['x330'], 'lead shifted 0.90 mm towards axis in X', True)
    for a, b in combinations(ids, 2):
        if a in BASE and b in BASE:
            continue
        if 'motor' in (a, b) and a not in BASE and b not in BASE:
            continue   # Mutually exclusive input options
        test(here[a], here[b], a + ' / ' + b)
    if reverse:
        for n in ('x330', 'motor', 'lead'):
            test(here[n], ids[n], n + ' / opposite ' + n)

    scene, met = replay(c, doc, poses)
    assert set(met) == set(poses) | set(here.values()) | {80, 81} | set(probes)
    for n, i in here.items():
        check_bounds(met[i], poses[ids[n]], reverse and n != 'bed')
    rows = []
    for j, (a, b, label, expected) in probes.items():
        r = k.topology_receipt(scene[j], j)
        found = not r['empty_native_topology']
        assert (met[j]['triangle_count'] > 0) == (met[j]['vertex_count'] > 0) == found
        if a == b:
            check_bounds(met[j], met[a])
        rows.append(dict(label=label, operands=[a, b], id=j,
                         expected_nonempty=expected, nonempty=found,
                         triangles=met[j]['triangle_count'], **r['native_topology_counts'],
                         topology_sha256=r['full_topology_sha256']))
    print(hand, len(rows), 'mismatches', [r['label'] for r in rows
          if r['nonempty'] != r['expected_nonempty']], flush=True)
    return dict(ids=here, rows=rows)


def run():
    assert __debug__
    folder = D / 'study'
    path = folder / 'checks.json'
    m = k.load(folder / 'views.json')
    assert m['source'] == REVIEW['model']
    assert k.ref(folder / MODEL) == m['model'] and k.runtime_receipt() == m['runtime']
    for key in ('source', 'model', 'maker', 'seat'):
        k.read(m[key])
    doc = k.native(m['model'])
    ids = m['parts']
    assert [r['name'] for r in doc['views']] == m['views']
    assert len(doc['document']['history']['features']) == m['features']
    imports = {r['body_id']: r['data_base64'] for r in doc['body_features'] if r['type'] == 'import_step'}
    source = k.native(m['source'])['body_features']
    for name, i in BASE.items():
        assert source[i-1]['body_id'] == i and imports[ids[name]] == source[i-1]['data_base64']
    for name, (_, digest) in VENDOR.items():
        assert k.sha(base64.b64decode(imports[ids[name]])) == digest
    mesh = folder / 'keyed-seat.stl'
    stl = mesh_review(mesh.read_bytes())
    assert stl['connected_components'] == 1 and stl['boundary_edge_count'] == stl['nonmanifold_edge_count'] == 0
    poses = {int(i): row for i, row in m['poses'].items()}
    assert set(poses) == set(ids.values())
    assert stl['triangle_count'] == poses[ids['seat']]['triangle_count']
    for edge in ('bbox_min', 'bbox_max'):
        assert stl[edge + '_mm'] == poses[ids['seat']][edge]
    with k.NativeCadClient(timeout_seconds=250) as c:
        sides = {hand: common(c, doc, poses, ids, hand) for hand in ('+Y', '-Y')}
        _, restored = replay(c, doc, poses)
        assert set(restored) == set(poses)
    for key in ('source', 'model', 'maker', 'seat'):
        k.read(m[key])
    assert k.runtime_receipt() == m['runtime']
    rows = [r for side in sides.values() for r in side['rows']]
    ok = all(r['nonempty'] == r['expected_nonempty'] for r in rows)
    data = dict(scope='Nominal static packaging only', ok=ok, reference=k.ref(folder/'views.json'),
                verifier=k.ref(Path(__file__).resolve()), mesh=k.ref(mesh), mesh_review=stl,
                sides=sides, restored=True, sources_unchanged=True)
    if not path.exists():
        with path.open('x', encoding='utf8', newline='\n') as out:
            json.dump(data, out, indent=1)
            out.write('\n')
    else:
        assert data == k.load(path), 'Evidence differs from retained record'
    assert ok, 'Unexpected Common result'
    print('Static packaging only.', len(rows), 'checks including', sum(r['expected_nonempty'] for r in rows), 'positive controls')


if __name__ == '__main__':
    run()
