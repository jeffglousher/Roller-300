"""Study provisional service-space allowances using the installed native CAD.

This does not select equipment, alter S31, or cut service openings. The added
space is a design trial, not a measured hand, wire or manufacturing envelope.
"""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from check_battery_corridors import box, check, digest, occurrences, EXCLUSIONS


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / 'Roller-300.nbcad'
    previous_path = root / 'design/battery-corridor-review.json'
    previous = json.loads(previous_path.read_text(encoding='utf-8'))
    source_hash = digest(source)
    if source_hash != previous['source_sha256']:
        raise RuntimeError('Battery study is not bound to the current source')
    report = {
        'schema_version': 1,
        'record_kind': 'Native component positioning allowance study',
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'revision': 'S31', 'source': 'Roller-300.nbcad', 'source_sha256': source_hash,
        'prior_body_evidence': 'design/battery-corridor-review.json',
        'prior_body_evidence_sha256': digest(previous_path),
        'verification_tool': 'tools/check_positioning_allowances.py',
        'verification_tool_sha256': digest(Path(__file__)),
        'shared_query_tool_sha256': digest(root / 'tools/check_battery_corridors.py'),
        'output_owner': 'Roller-300', 'output_budget_bytes': 512 * 1024,
        'output_release_condition': 'Replace when the source or positioning trial changes; retain while referenced',
        'method': 'Exact native filled prisms cover continuous vertical translation; all retained active obstacles are queried individually.',
        'allowance_basis': 'Provisional design trial: batteries have 2mm on each horizontal side and 3mm above, with no downward allowance at the support plane. The front distributor has 2mm on all six faces. These are not received tolerances, finger dimensions or complete wiring envelopes.',
        'contact_policy': 'Require exact noninterference, literally zero overlap and at least0.01mm separation. No support contacts are excluded in these replacement-holder trials.',
        'excluded_body_ids': dict(EXCLUSIONS),
        'replacement_holder_excluded_body_ids': [664, 689],
        'canonical_saved_file_unchanged': False,
        'equipment_selected': False, 'physical_fit_qualified': False,
        'hatch_geometry_authored': False, 'strength_qualified': False,
        'trials': [],
    }
    with zipfile.ZipFile(source) as archive:
        model = archive.read('model.json').decode('utf-8')
    with NativeCadClient(timeout_seconds=180) as client:
        report['native_executable'] = str(client._process.args[0])
        report['native_executable_sha256'] = digest(Path(client._process.args[0]))
        print('Loading unchanged S31 into one owned native helper', flush=True)
        loaded = client.call('cad_load_project_model', {'model_json': model})
        if loaded['scene']['errors']:
            raise RuntimeError('Native source replay errors')
        metrics = client.call('cad_compare_solids', {})
        baseline = occurrences(client, {b['id'] for b in metrics['bodies']})
        if {r['body_id'] for r in baseline} != {r['body_id'] for r in previous['source_occurrences']}:
            raise RuntimeError('Active source roster changed')
        report['source_features'] = len(loaded['document']['features'])
        report['source_body_bboxes'] = metrics['bodies']
        report['source_occurrences'] = baseline
        obstacles = [r for r in baseline if r['body_id'] not in set(EXCLUSIONS) | {664, 689}]
        planning = [r for r in baseline if r['body_id'] in range(825, 830)]
        trials = [
            ('TATTU_1300_ALLOWANCE', [-65, -40.5, 102], [42, 81, 27], 140),
            ('GENS_2200_OFFSET_ALLOWANCE', [-64, -59.5, 102], [40, 116, 28], 140),
            ('FRONT_DISTRIBUTOR_ALLOWANCE', [23, -15, 169], [25, 30, 9], 80),
        ]
        # Keep the same larger *body* used in the prior distributor study.
        larger = box(client, 'HOLD offset2200 source body', [-62, -57.5, 102], [36, 112, 25])
        for name, origin, size, lift in trials:
            body = box(client, 'HOLD ' + name, origin, size)
            sweep_size = [size[0], size[1], size[2] + lift]
            sweep = box(client, 'HOLD complete corridor ' + name, origin, sweep_size)
            stationary = obstacles + ([larger] if name.startswith('FRONT') else [])
            result = {
                'id': name, 'origin_mm': origin, 'size_mm': size,
                'sweep_size_mm': sweep_size, 'z_translation_range_mm': [0, lift],
                'static_with_hood': check(client, body, stationary, set()),
                'continuous_lift_hood_removed': check(client, sweep, [r for r in stationary if r['body_id'] != 461], set()),
                'secondary_unselected_planning_lift': check(client, sweep, planning, set()),
            }
            report['trials'].append(result)
            print(json.dumps({'trial': name, 'static_pass': result['static_with_hood']['pass'],
                              'lift_pass': result['continuous_lift_hood_removed']['pass'],
                              'lift_blockers': result['continuous_lift_hood_removed']['blocking_body_ids'],
                              'minimum_lift_clearance_mm': result['continuous_lift_hood_removed']['minimum_clearance_mm']}), flush=True)
    if digest(source) != source_hash:
        raise RuntimeError('Canonical file changed during inspection')
    report['canonical_saved_file_unchanged'] = True
    data = (json.dumps(report, indent=2) + '\n').encode('utf-8')
    if len(data) > report['output_budget_bytes']:
        raise RuntimeError('Study exceeds output budget')
    target = root / 'design/positioning-allowance-review.json'
    target.write_bytes(data)
    print(json.dumps({'output': str(target), 'bytes': len(data), 'source_unchanged': True}), flush=True)


if __name__ == '__main__':
    main()
