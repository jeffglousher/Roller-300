"""Conservative +Z sweep supplements K26 outboard evidence, no firmware or machine calls."""
import json
from pathlib import Path

from verify import replay, place_copy, check_bounds
from adapter import STUDY as S, D, k

P = k.load(D/'adapter/views.json')


def run():
    assert __debug__
    report = D/'study/lid-first.json'
    refs = [k.ref(Path(__file__)), k.ref(D / 'verify.py'), k.ref(D/'adapter/views.json'),
            k.ref(D/'study/views.json'), S['model'], S['source'], S['seat'], P['part']['step']]
    for f in refs:
        k.read(f)
    assert k.runtime_receipt() == S['runtime'] == P['runtime']
    study = k.native(S['model'])
    with k.NativeCadClient(timeout_seconds=180) as c:
        c.call('cad_new_project', {})
        a = k.Maker(c)
        # Every column is filled to at least Z=240. Each contains its moving part
        # at Z0 and at every vertical offset to +75, including the lead gauge.
        body = a.box('Case and seat', [-10, 15.5, 93], [20, 32.75, 147])
        a.combine(body, a.box('Foot', [-10, 31.2, 86.8], [20, 2.6, 153.2]))
        turn = a.box('Full adapter spin and rise', [-12.05, 48, 110.95], [24.1, 19.1, 129.05])
        lead = a.box('Lead tail rise', [6.7, 2, 110], [3, 20.9, 130])
        # Entire K20 lid from installed height to +75, with the tighter
        # clamp zone separated from the coupling shield and bearing roof.
        cap_path = a.box('Clamp sweep', [-23, 12, 133.5], [46, 14, 96.5])
        a.combine(cap_path, a.box('Shield sweep', [-26, 25, 144], [52, 57, 86]))
        a.combine(cap_path, a.box('Bearing roof sweep', [-42, 80.6, 123], [84, 46.9, 107]))
        seated_lead = a.box('Tail', [6.7, 2, 110], [3, 20.9, 8])
        a.combine(seated_lead, a.box('Rise', [6.7, 2, 110], [3, 8, 50]))
        # Load exact K26 STEP and vendor placements from saved K27.
        idx = {}
        for key in ('bed', 'lid', 'x330'):
            raw = next(t for t in study['body_features'] if t['type'] == 'import_step'
                       and t['body_id'] == S['parts'][key])
            a.call('solid_import_step', {z: raw[z] for z in ('file_name', 'data_base64')})
            idx[key] = a.added()
        xf = next(t for t in study['body_features'] if t['type'] == 'move_copy'
                  and S['parts']['x330'] in t['body_ids'])
        a.call('solid_move_copy', dict(body_ids=[idx['x330']], copy=False, rotation=xf['rotation'],
                                     translation=xf['translation'], pivot=xf['pivot']))
        idx['seat'] = a.import_step('seat', k.ROOT / S['seat']['path'])
        idx['adapter'] = a.import_step('adapter', k.ROOT / P['part']['step']['path'])
        poses = {v['id']: v for v in a.bodies()}
        for name, i in idx.items():
            want = P['poses']['1'] if name == 'adapter' else S['poses'][str(S['parts'][name])]
            check_bounds(poses[i], want)
        src = json.loads(c.call('cad_project_model', {})['value'])
        doc = json.loads(json.dumps(src))
        probes = []
        extra = set()

        def probe(label, source, tool, nonempty=False, operation='intersect'):
            j = k.probe(doc, len(probes), source, tool)
            doc['body_features'][-1]['operation'] = operation
            probes.append((j, label, source, tool, nonempty, operation))

        for i in poses:
            probe('self', i, i, True)
        for obj, envelope in [('x330', body), ('seat', body), ('adapter', turn)]:
            probe(obj + ' outside opening bound', idx[obj], envelope, False, 'cut')
        probe('lid outside lift bound', idx['lid'], cap_path, False, 'cut')
        probe('tail outside lift bound', seated_lead, lead, False, 'cut')
        for sign in (1, -1):
            def turn_over(i):
                if sign == 1:
                    return i
                place_copy(doc, i, 40+i, mirror=True)
                extra.add(40+i)
                return 40+i
            cap = turn_over(idx['lid'])
            path = turn_over(cap_path)
            for name, i in [('servo', idx['x330']), ('PETG seat', idx['seat']),
                            ('adapter', idx['adapter']), ('seated lead', seated_lead)]:
                probe(('+Y ' if sign > 0 else '-Y ') + 'lid sweep vs ' + name, path, turn_over(i))
            for name, i in [('body', body), ('adapter', turn), ('lead', lead)]:
                j = turn_over(i)
                side = ('+Y ' if sign > 0 else '-Y ') + name
                probe(side + ' vs frame', j, idx['bed'])
                probe(side + ' vs installed lid', j, cap, True)
                if sign < 0:
                    probe(side + ' vs opposite bound', j, i)
        scene, met = replay(c, doc, poses)
        assert set(met) == set(poses) | extra | {p[0] for p in probes}
        rows = []
        for j, label, source, tool, want, op in probes:
            r = k.topology_receipt(scene[j], j)
            found = not r['empty_native_topology']
            assert (met[j]['triangle_count'] > 0) == (met[j]['vertex_count'] > 0) == found
            if source == tool:
                check_bounds(met[j], met[source])
            rows.append(dict(label=label, target=source, tool=tool, operation=op, expected=want,
                             nonempty=found, topology_sha256=r['full_topology_sha256'],
                             **r['native_topology_counts'], triangles=met[j]['triangle_count']))
        _, restored = replay(c, src, poses)
        assert set(restored) == set(poses)
    for f in refs:
        k.read(f)
    mismatches = [r['label'] for r in rows if r['expected'] != r['nonempty']]
    data = dict(inputs=refs, poses={str(i): row for i, row in poses.items()}, ids=idx, bounds=dict(body=body, adapter=turn, lead=lead, lid=cap_path, seated_lead=seated_lead),
                lift_mm=75, order='Remove lid vertically and park away, then lift drive. Reverse for assembly.', rows=rows, mismatches=mismatches, restored=True)
    print('Entry', len(rows), 'mismatches', mismatches, flush=True)
    if report.exists():
        assert data == k.load(report)
    else:
        with report.open('x', encoding='utf8', newline='\n') as out:
            json.dump(data, out, indent=1)
            out.write('\n')
    assert not mismatches


if __name__ == '__main__':
    run()
