"""Read source-bound S31 corridors and check E04/K9 paths in an isolated Limo process."""
import json
import math
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_battery_corridors import NativeCadClient, box, query, digest, occurrences


def read(path):
    return json.loads((ROOT / path).read_bytes())


def upper(origin, size):
    return [a + b for a, b in zip(origin, size)]


def clearance(a, b):
    return math.sqrt(sum(max(0, r-v, u-s)**2 for r, s, u, v in zip(*a, *b)))


def contained(origin, size, trial, lift):
    label = 'continuous_lift_hood_removed' if lift else 'static_with_hood'
    extent = trial.get('sweep_size_mm', [32, 65, 165]) if lift else trial['size_mm']
    record = trial[label]
    assert record['pass'] and not record['blocking_body_ids']
    assert all(r['exact'] and r['no_penetration_and_contact_policy_pass'] for r in record['pairs'])
    return all(m <= lo <= hi <= n for m, lo, hi, n in zip(
        trial['origin_mm'], origin, upper(origin, size), upper(trial['origin_mm'], extent)))


def native_box(client, name, origin, size):
    # Avoid translated sketch corner ambiguity by moving the finished solid.
    b = box(client, name, [0, 0, 0], size)
    client.call('solid_move_copy', dict(body_ids=[b['body_id']], translation=dict(zip('xyz', origin)),
                rotation=[0, 0, 0, 1], pivot=dict(x=0,y=0,z=0), copy=False))
    return b


def run():
    assert __debug__
    rear = 'electronics/power/board/mount/fit.json'
    s31 = 'design/positioning-allowance-review.json'
    prior = 'design/battery-corridor-review.json'
    p, a, c = map(read, (rear, s31, prior))
    assert a['revision'] == c['revision'] == 'S31'
    assert digest(ROOT / 'Roller-300.nbcad') == a['source_sha256'] == c['source_sha256']
    assert digest(ROOT / prior) == a['prior_body_evidence_sha256']
    for src in p['sources'] + [p['model']]:
        assert digest(ROOT / src['path']) == src['sha256'], src['path']
    t0, t1 = c['trials'][0], a['trials'][0]
    assert t0['id'] == 'CURRENT_850_ALLOCATION' and t1['id'] == 'TATTU_1300_ALLOWANCE'
    assert t0['swept_volume_mm']['size'] == [32,65,165]
    assert p['old_battery'] == [t0['origin_mm'], upper(t0['origin_mm'], t0['size_mm'])]
    assert p['module_boxes']['Tray'] == [[-57,-50,130],[-47,50,190]]
    assert a['replacement_holder_excluded_body_ids'] == [664,689]
    k = read('design/roller-k9/review/views.json')
    drive = [k['poses'][str(v)] for side in ('left','right','singles') for n,v in k[side].items()
             if n not in ('frame-coupon','wheel-center','frame')]
    assert drive
    files = [rear, s31, prior, 'Roller-300.nbcad', p['model']['path'],
             'tools/check_battery_corridors.py', 'tools/native_cad_client.py', 'electronics/low-power/fit.py']
    hashes = {f:digest(ROOT/f) for f in files}
    report = dict(source=hashes, release=False, physical_test=False, units='mm',
                  omitted='new cradle, grip, loom, latch, pack variation, shell on rear path, later prototypes',
                  trials=[])
    with zipfile.ZipFile(ROOT / p['model']['path']) as z:
        data = z.read('model.json').decode()
    with NativeCadClient(timeout_seconds=180) as client:
        report['native_sha256'] = digest(Path(client._process.args[0]))
        loaded = client.call('cad_load_project_model', {'model_json':data})
        assert not loaded['scene']['errors']
        bodies = {r['id']: r for r in client.call('cad_compare_solids', {})['bodies']}
        assert set(bodies) == set(p['parts'].values())
        by_id = {r['body_id']:r for r in occurrences(client, set(bodies))}
        targets = {n:i for n,i in p['parts'].items() if n not in ('Pack','Battery cradle')}
        # Original pack and holder in Rear.limo are solid proxies. Test no new cradle.
        for label, dims, proof in [('58x30x25 body', [30,58,25], t0),
                                   ('62x34x27 reserve', [34,62,27], t1),
                                   ('81x38x27 study', [38,81,27], t1),
                                   ('81x42x27 limit', [42,81,27], t1)]:
            for path in ['seated', 'up 140', 'rear 100']:
                x,y,z = dims
                back = 100 if path=='rear 100' else 0
                lift = 140 if path=='up 140' else 0
                origin = [-44-x/2-back,-y/2,102]
                size = [x+back,y,z+lift]
                if not back:
                    assert contained(origin, size, proof, lift)
                candidate = native_box(client, 'Gauge '+str(len(report['trials'])), origin, size)
                bounds = [origin, upper(origin,size)]
                trial = dict(gauge=label, path=path, bounds=bounds,
                             S31_contained_in=proof['id'] if not back else None,
                             K9_other_min_box_gap=round(min(clearance(bounds,[r['bbox_min'],r['bbox_max']])
                                                           for r in drive),4),
                             native={}, box_cleared_over_6mm=[], blockers=[])
                for n,i in targets.items():
                    bb = [bodies[i]['bbox_min'], bodies[i]['bbox_max']]
                    if n not in ('K9 frame','R09 perimeter','Tray','E04') and clearance(bounds,bb)>6:
                        trial['box_cleared_over_6mm'].append(n)
                        continue
                    pair = query(client,candidate,by_id[i])['pair']
                    gap = pair['minimum_clearance_mm']
                    trial['native'][n] = dict(gap=round(gap,4),overlap_mm3=round(pair['overlap_volume_mm3'],4))
                    if pair['interfering'] or pair['overlap_volume_mm3'] != 0 or gap < .01:
                        trial['blockers'].append(n)
                if trial['K9_other_min_box_gap'] <= 0:
                    trial['blockers'].append('K9 drive bounding box')
                print(label,path,trial['blockers'],trial['native']['Tray'],trial['native']['K9 frame'],flush=True)
                report['trials'].append(trial)
    assert all(digest(ROOT / f)==sha for f,sha in hashes.items())
    return report


if __name__ == '__main__':
    result = run()
    dest = HERE / 'fit.json'
    raw = json.dumps(result,indent=2)+'\n'
    assert len(raw)<65536
    if '--write' in sys.argv:
        dest.write_text(raw,encoding='utf8')
    assert result == json.loads(dest.read_bytes())
