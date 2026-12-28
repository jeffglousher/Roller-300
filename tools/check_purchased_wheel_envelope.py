"""Native screening gauge for a purchased wheel's dimensioned body band.

The filled annulus is deliberately more occupied than the illustrated ribbed
body. Undimensioned hub projections, discs and a new drive adapter are absent.
No vendor fit, strength, wheel selection or source-model change is qualified.
"""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient
from check_battery_corridors import check, digest, occurrences, EXCLUSIONS


DRAWING = 'design/vendor/purchased-wheel/ampflow-10w-drawing.gif'
OUTPUT = 'design/purchased-wheel-envelope-review.json'
DIAMETER = 254.508  #10.00+.020 inches; drawing's two-decimal general tolerance
BODY_WIDTH = 38.608  #1.50+.020 inches; excludes undimensioned hub projections
AXIAL_TRAVEL = .2
BORE = 19.05  #Deliberately small3/4-inch planning hole, NOT a drawing fit limit
CENTERS = [130, 132, 134, -130, -132, -134]
SIDES = {'left': {'replaced': [13, 14], 'hub': 4, 'shaft': 1},
         'right': {'replaced': [30, 31], 'hub': 21, 'shaft': 18}}


def cylinder(client, name, diameter, width):
    before = {b['id'] for b in client.call('cad_compare_solids', {})['bodies']}
    client.call('sketch_begin', {'name': name, 'plane': {'type': 'origin_plane', 'plane': 'xz'}})
    client.call('sketch_add_circle_locked', {
        'mode': 'center_diameter', 'anchor': {'x': 0, 'y': 123},
        'edge_hint': {'x': diameter / 2, 'y': 123}, 'diameter_mm': diameter,
    })
    client.call('sketch_finish', {})
    client.call('solid_extrude', {
        'sketch_name': name, 'profile_indices': [0], 'operation': 'new_body',
        'extent': {'type': 'symmetric', 'distance': width},
        'taper_angle_deg': 0, 'flip': False, 'target_body_ids': [],
    })
    comparison = client.call('cad_compare_solids', {})
    added = {b['id'] for b in comparison['bodies']} - before
    if comparison['error_count'] != 0 or len(added) != 1:
        raise RuntimeError('Expected one native cylinder')
    return added.pop()


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / 'Roller-300.nbcad'
    source_hash = digest(source)
    params = json.loads((root / 'parameters.json').read_text(encoding='utf-8'))
    prior = json.loads((root / 'design/battery-corridor-review.json').read_text(encoding='utf-8'))
    if source_hash != params['native_model']['source_sha256'] or source_hash != prior['source_sha256']:
        raise RuntimeError('Source binding changed')
    if (params['assembly_parts']['L wheel metal hub'] != SIDES['left']['hub']
            or params['assembly_parts']['R wheel metal hub'] != SIDES['right']['hub']):
        raise RuntimeError('Hub identities differ')
    with zipfile.ZipFile(source) as archive:
        model_text = archive.read('model.json').decode('utf-8')
    report = {
        'schema_version': 1, 'record_kind': 'Native conservative purchased-wheel body-band screening',
        'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'revision': 'S31',
        'source': 'Roller-300.nbcad', 'source_sha256': source_hash,
        'source_parameters_sha256': digest(root / 'parameters.json'),
        'drawing': DRAWING, 'drawing_sha256': digest(root / DRAWING),
        'verification_tool': 'tools/check_purchased_wheel_envelope.py',
        'verification_tool_sha256': digest(Path(__file__)),
        'shared_query_tool_sha256': digest(root / 'tools/check_battery_corridors.py'),
        'owner': 'Roller-300', 'output_budget_bytes': 768 * 1024,
        'output_release_condition': 'Replace when source, drawing or gauge definition changes; retain while referenced',
        'gauge': {
            'outer_diameter_mm': DIAMETER, 'dimensioned_body_width_max_mm': BODY_WIDTH,
            'filled_axial_sweep_width_mm': BODY_WIDTH + 2 * AXIAL_TRAVEL,
            'axial_translation_interval_mm': [-AXIAL_TRAVEL, AXIAL_TRAVEL],
            'planning_bore_mm': BORE, 'axis': 'Y', 'center_xz_mm': [0, 123],
            'drawing_tolerance_basis': 'Apply printed.XX +/-.020 to10.00 and1.50 only. Printed.XXX +.001 is retained literally; no minus bound is inferred for the bore/keyway.',
            'bore_basis': 'Deliberately conservative3/4-inch planning hole, not an accepted manufacturer fit interval',
            'shape_basis': 'Filled annulus over the dimensioned body band, containing illustrated recesses/ribs inside that band. Hub projections beyond the band are not included.',
        },
        'excluded_body_ids': {str(k): v for k, v in EXCLUSIONS.items()},
        'replacement_scope': 'For each side exclude its current printed wheel and provisional tread allocation; retain the opposite side and every other physical body, including the current metal wheel hub.',
        'contact_policy': 'Exact noninterference, literally zero reported overlap and at least0.01mm separation. This is a nominal noncontact screen, not practical PETG, runout, deflection or tool clearance.',
        'width_scope': 'Mirrored band span is arithmetic only. Uncut shafts still require302.4mm conservative envelope before undimensioned hub, retention and adapter projections.',
        'physical_fit_qualified': False, 'complete_vendor_wheel_fit_qualified': False,
        'adapter_authored': False, 'wheel_selected': False, 'strength_qualified': False,
        'not_included': ['Undimensioned hub projections', 'Retaining discs/spacer/end screw', 'New positive-drive adapter', 'Tyre deformation and loaded rolling radius', 'Hands and actual driver handles', 'Ground contact and actual loaded axle height'],
        'trials': [], 'canonical_saved_file_unchanged': False,
    }
    with NativeCadClient(timeout_seconds=180) as client:
        report['native_executable'] = str(client._process.args[0])
        report['native_executable_sha256'] = digest(Path(client._process.args[0]))
        print('Loading unchanged S31 into one owned native helper', flush=True)
        loaded = client.call('cad_load_project_model', {'model_json': model_text})
        if loaded['scene']['errors'] or len(loaded['document']['features']) != 2818:
            raise RuntimeError('Source replay differs')
        report.update(source_features=2818, source_errors=0, source_named_views=len(json.loads(model_text)['views']))
        metrics = client.call('cad_compare_solids', {})
        baseline = occurrences(client, {b['id'] for b in metrics['bodies']})
        if baseline != prior['source_occurrences']:
            raise RuntimeError('Native source occurrence roster differs')
        report['source_occurrences'] = baseline
        report['source_body_bboxes'] = metrics['bodies']
        width = BODY_WIDTH + 2 * AXIAL_TRAVEL
        gauge = cylinder(client, 'HOLD purchased wheel full body-band gauge', DIAMETER, width)
        bore = cylinder(client, 'HOLD conservative planning bore', BORE, width + 2)
        client.call('solid_combine', {'target_body_id': gauge, 'tool_body_ids': [bore], 'operation': 'cut', 'keep_tools': False})
        previous_center = 0
        for center in CENTERS:
            side = 'left' if center > 0 else 'right'
            spec = SIDES[side]
            exclusions = EXCLUSIONS.keys() | set(spec['replaced'])
            fixed = [r for r in baseline if r['body_id'] not in exclusions]
            client.call('solid_move_copy', {
                'body_ids': [gauge], 'translation': {'x': 0, 'y': center - previous_center, 'z': 0},
                'pivot': {'x': 0, 'y': 0, 'z': 0}, 'copy': False,
            })
            previous_center = center
            moving = occurrences(client, {gauge})[0]
            metrics = client.call('cad_compare_solids', {})
            bbox = next(b for b in metrics['bodies'] if b['id'] == gauge)
            expected_min = [-DIAMETER / 2, center - width / 2, 123 - DIAMETER / 2]
            expected_max = [DIAMETER / 2, center + width / 2, 123 + DIAMETER / 2]
            if metrics['error_count'] != 0 or any(
                    abs(actual - expected) > .001
                    for key, expected in [('bbox_min', expected_min), ('bbox_max', expected_max)]
                    for actual, expected in zip(bbox[key], expected)):
                raise RuntimeError('Gauge replay or full XYZ bounds differ')
            scope = check(client, moving, fixed, set())
            shaft = next(r['pair'] for r in scope['pairs'] if r['stationary']['body_id'] == spec['shaft'])
            if (shaft['interfering'] or shaft['overlap_volume_mm3'] != 0
                    or not math.isclose(shaft['minimum_clearance_mm'], BORE / 2 - 4, abs_tol=.001)):
                raise RuntimeError('Native shaft clearance does not verify the planning bore cut')
            nonhub = [r for r in scope['pairs'] if r['stationary']['body_id'] != spec['hub']]
            passed = all(r['no_penetration_and_contact_policy_pass'] for r in nonhub)
            result = {
                'side': side, 'center_y_mm': center,
                'excluded_replaced_body_ids': spec['replaced'], 'retained_current_hub_body_id': spec['hub'],
                'axial_sweep_limits_mm': [center - width / 2, center + width / 2],
                'mirrored_body_band_width_envelope_mm': 2 * (abs(center) + width / 2),
                'native_gauge_bbox': bbox, 'all_retained_scope': scope,
                'current_hub_excluded_summary': {
                    'basis': 'Derived from the same retained exact native pair rows by excluding only this side\'s current wheel hub; no current shaft-retention/drive interface is qualified after that exclusion',
                    'excluded_body_ids': [spec['hub']], 'pass': passed, 'pair_count': len(nonhub),
                    'blocking_body_ids': [r['stationary']['body_id'] for r in nonhub if not r['no_penetration_and_contact_policy_pass']],
                    'minimum_clearance_mm': min(r['pair']['minimum_clearance_mm'] for r in nonhub),
                },
            }
            report['trials'].append(result)
            print(json.dumps({'side': side, 'center_y_mm': center, 'all_blockers': scope['blocking_body_ids'], 'without_current_hub_pass': passed,
                              'nonhub_blockers': result['current_hub_excluded_summary']['blocking_body_ids'],
                              'mirrored_body_band_width_envelope_mm': result['mirrored_body_band_width_envelope_mm']}), flush=True)
    if digest(source) != source_hash:
        raise RuntimeError('Canonical file changed during study')
    report['canonical_saved_file_unchanged'] = True
    data = (json.dumps(report, indent=2) + '\n').encode('utf-8')
    if len(data) > report['output_budget_bytes']:
        raise RuntimeError('Output budget exceeded')
    (root / OUTPUT).write_bytes(data)
    print(json.dumps({'output': OUTPUT, 'bytes': len(data), 'source_unchanged': True}), flush=True)


if __name__ == '__main__':
    main()
