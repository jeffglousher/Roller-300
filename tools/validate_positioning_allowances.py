"""Validate positioning evidence bindings and complete native obstacle coverage."""
from validate_battery_corridors import _check, _digest, _need, ACTIVE, EXCLUDED, PLANNING


def validate(root, proof, prior):
    try:
        _need(proof['source_sha256'] == prior['source_sha256'] == _digest(root / 'Roller-300.nbcad'), 'Positioning source differs')
        for key, expected in (
            ('verification_tool', 'tools/check_positioning_allowances.py'),
            ('prior_body_evidence', 'design/battery-corridor-review.json'),
        ):
            _need(proof[key] == expected and proof[key + '_sha256'] == _digest(root / expected), 'Positioning evidence/tool binding differs')
        _need(proof['shared_query_tool_sha256'] == _digest(root / 'tools/check_battery_corridors.py'), 'Shared native query tool differs')
        _need(proof['canonical_saved_file_unchanged'] is True and proof['source_features'] == 2818, 'Source state differs')
        for key in ('equipment_selected', 'physical_fit_qualified', 'hatch_geometry_authored', 'strength_qualified'):
            _need(proof[key] is False, 'Positioning study promotes unqualified scope')
        _need(proof['source_occurrences'] == prior['source_occurrences'] and proof['source_body_bboxes'] == prior['source_body_bboxes'], 'Source obstacle roster differs')
        _need(set(map(int, proof['excluded_body_ids'])) == EXCLUDED and proof['replacement_holder_excluded_body_ids'] == [664, 689], 'Study exclusions differ')
        roster = {r['body_id']: r for r in proof['source_occurrences']}
        _need(set(roster) == ACTIVE, 'Source active roster differs')
        obstacles = {k: v for k, v in roster.items() if k not in EXCLUDED | {664, 689}}
        planning = {k: roster[k] for k in PLANNING}
        expected = {
            'TATTU_1300_ALLOWANCE': ([-65, -40.5, 102], [42, 81, 27], 140),
            'GENS_2200_OFFSET_ALLOWANCE': ([-64, -59.5, 102], [40, 116, 28], 140),
            'FRONT_DISTRIBUTOR_ALLOWANCE': ([23, -15, 169], [25, 30, 9], 80),
        }
        _need(len(proof['trials']) == len(expected) and {t['id'] for t in proof['trials']} == set(expected), 'Positioning trials differ')
        for trial in proof['trials']:
            origin, size, lift = expected[trial['id']]
            _need(trial['origin_mm'] == origin and trial['size_mm'] == size and trial['sweep_size_mm'] == [*size[:2], size[2] + lift] and trial['z_translation_range_mm'] == [0, lift], 'Continuous service prism differs')
            fixed = dict(obstacles)
            if trial['id'].startswith('FRONT'):
                extras = [r['stationary'] for r in trial['static_with_hood']['pairs'] if r['stationary']['body_id'] not in ACTIVE]
                _need(len(extras) == 1, 'Front study needs exactly one retained replacement pack body')
                fixed[extras[0]['body_id']] = extras[0]
            _check(trial['static_with_hood'], fixed)
            moving = _check(trial['continuous_lift_hood_removed'], {k: v for k, v in fixed.items() if k != 461})
            _check(trial['secondary_unselected_planning_lift'], planning, moving)
    except (KeyError, TypeError, IndexError) as error:
        raise ValueError(f'Malformed positioning evidence: {error}') from error
