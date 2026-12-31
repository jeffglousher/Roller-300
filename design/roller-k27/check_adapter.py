"""Check loose access, seated adapter and nominal shift endpoints with installed Limo-CAD."""
import base64
import json
import math
from pathlib import Path

from verify import mesh_review, replay, place_copy, check_bounds
from adapter import D, STUDY, CENTERS, k

DIR = D / 'adapter'
PART = k.load(DIR / 'views.json')
B = PART['part']['body']


def inspect(c, doc, m, pairs, extra):
    baseline = {int(i): v for i, v in m['poses'].items()}
    probes = []
    for j, (label, a, b, want, op) in enumerate(pairs):
        i = k.probe(doc, j, a, b)
        doc['body_features'][-1]['operation'] = op
        probes.append((label, a, b, want, i, op))
    scene, met = replay(c, doc, baseline)
    assert set(met) == set(baseline) | set(extra) | {r[4] for r in probes}
    rows = []
    for label, a, b, want, i, op in probes:
        result = k.topology_receipt(scene[i], i)
        found = not result['empty_native_topology']
        assert (met[i]['triangle_count'] > 0) == (met[i]['vertex_count'] > 0) == found
        if a == b:
            check_bounds(met[i], met[a])
        rows.append(dict(label=label, a=a, b=b, op=op, expected=want, nonempty=found,
                         triangles=met[i]['triangle_count'], **result['native_topology_counts'],
                         topology_sha256=result['full_topology_sha256']))
    _, restored = replay(c, k.native(m['model']), baseline)
    assert set(restored) == set(baseline)
    print(len(rows), 'unexpected', [r['label'] for r in rows if r['nonempty'] != r['expected']], flush=True)
    return rows


def test(label, a, b, want=False):
    return (label, a, b, want, 'intersect')


def access(c):
    doc = k.native(PART['model'])
    pairs = [test('adapter self', B, B, True)]
    extra = []
    for j, (tool, (x, z)) in enumerate(zip(PART['tools'], CENTERS, strict=True)):
        metrics = PART['poses'][str(tool)]
        for edge, sign in [('bbox_min', -1), ('bbox_max', 1)]:
            assert math.dist(metrics[edge], [x + sign*2.2, 48 if sign < 0 else 110, z + sign*2.2]) < .001
        offset = 70 + j
        place_copy(doc, tool, offset, x=.4)
        extra.append(offset)
        pairs += [test('tool self', tool, tool, True), test('tool access', tool, B),
                  test('tool displaced 0.40', offset, B, True)]
    return inspect(c, doc, PART, pairs, extra)


def install(c):
    doc = k.native(STUDY['model'])
    h = doc['document']['history']
    n = len(h['features']) + 1
    h['features'].append(dict(id=n, name='Adapter', kind='import_step', suppressed=False,
                              status=dict(state='ok')))
    h['rollback_index'] = n
    raw = k.read(PART['part']['step'])
    doc['body_features'].append(dict(type='import_step', feature_id=n, name='Adapter', body_id=30,
        file_name='adapter.step', data_base64=base64.b64encode(raw).decode()))
    ids = STUDY['parts']
    pairs = []
    extra = {30}
    for rev in (False, True):
        a = 31 if rev else 30
        sign = -1 if rev else 1
        hand = '-Y ' if rev else '+Y '
        local = dict(ids)
        if rev:
            place_copy(doc, 30, a, mirror=True)
            extra.add(a)
            for name, i in ids.items():
                if name not in ('bed', 'motor'):
                    local[name] = 40 + i
                    place_copy(doc, i, local[name], mirror=True)
                    extra.add(local[name])
        pairs += [test(hand + 'self', a, a, True),
                  (hand + 'outside gauge', a, local['gauge'], False, 'cut')]
        for name, i in local.items():
            if name not in ('motor', 'gauge'):
                pairs.append(test(hand + name, a, i))
        # Hub and seated TPU move together. Adapter stays fixed to the motor.
        for pos, dy in enumerate((-.30, .30)):
            for j, name in enumerate(('TPU', 'hub')):
                idx = 70 + int(rev)*4 + pos*2 + j
                place_copy(doc, local[name], idx, y=sign*dy)
                extra.add(idx)
                pairs.append(test(hand + name + ' shift ' + str(dy), a, idx))
        # Clock the bare adapter 45 degrees to align its holes with the horn.
        # The wheel train must follow it. This check is against the servo alone.
        aligned = 80 + int(rev)
        place_copy(doc, a, aligned)
        angle = sign*math.pi/8
        doc['body_features'][-1]['rotation'] = [0., math.sin(angle), 0., math.cos(angle)]
        extra.add(aligned)
        pairs.append(test(hand + 'clocked face', aligned, local['x330']))
        wrong = 85 + int(rev)
        place_copy(doc, aligned, wrong, y=-.5*sign)
        extra.add(wrong)
        pairs.append(test(hand + 'face sunk 0.5 mm', wrong, local['x330'], True))
    return inspect(c, doc, STUDY, pairs, extra)


def run():
    assert __debug__
    path = DIR / 'checks.json'
    assert PART['source'] == STUDY['model'] and PART['runtime'] == STUDY['runtime'] == k.runtime_receipt()
    refs = [k.ref(DIR/'views.json'), k.ref(D/'study/views.json'), PART['model'], PART['maker'],
            PART['part']['step'], PART['part']['stl'], STUDY['model'], STUDY['source'],
            k.ref(Path(__file__)), k.ref(D/'verify.py')]
    for r in refs:
        k.read(r)
    mesh = mesh_review(k.read(PART['part']['stl']))
    assert mesh == PART['part']['mesh'] and mesh['connected_components'] == 1
    assert not mesh['boundary_edge_count'] and not mesh['nonmanifold_edge_count']
    with k.NativeCadClient(timeout_seconds=200) as c:
        loose = access(c)
        installed = install(c)
    for r in refs:
        k.read(r)
    assert k.runtime_receipt() == PART['runtime']
    ok = all(v['nonempty'] == v['expected'] for v in loose + installed)
    data = dict(ok=ok, sources=refs, access=loose, installed=installed, restored=True,
                scope='Loose tool bounds and discrete installed poses. No threads or flexible contact.')
    if path.exists():
        assert data == k.load(path)
    else:
        with path.open('x', encoding='utf8', newline='\n') as out:
            json.dump(data, out, indent=1)
            out.write('\n')
    assert ok


if __name__ == '__main__':
    run()
