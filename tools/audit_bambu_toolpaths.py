"""Inspect positive-extrusion Bambu G-code paths without changing toolpaths.

Arc moves are sampled at <=2 degree steps. Region results inspect centerlines,
not bead width, print tolerance, force, or physical fit. Use them to catch lost
thin features and support inside functional cavities before printing coupons.
"""
import math
import re
import zipfile


def extrusion_segments(project):
    with zipfile.ZipFile(project) as archive:
        gcode = archive.read('Metadata/plate_1.gcode').decode('utf-8')
    pos = {key: 0.0 for key in 'XYZE'}
    relative_e, feature = True, ''
    for line in gcode.splitlines():
        assert not re.match(r'^G91(?:\s|$)', line), 'Relative XYZ G91 is not supported by this manufacturing-path audit'
        if line.startswith('; FEATURE: '):
            feature = line[11:]
        if line == 'M83':
            relative_e = True
        if line == 'M82':
            relative_e = False
        values = {key: float(value) for key, value in re.findall(r'([XYZEFIJK])(-?\d*\.?\d+)', line)}
        if line.startswith('G92 '):
            pos.update({key: value for key, value in values.items() if key in pos})
        if not re.match(r'G[0123] ', line):
            continue
        start, end = dict(pos), dict(pos)
        end.update({key: value for key, value in values.items() if key in 'XYZ'})
        extrusion = values.get('E', 0) if relative_e else values.get('E', pos['E']) - pos['E']
        end['E'] = pos['E'] + values.get('E', 0) if relative_e else values.get('E', pos['E'])
        pos = end
        if extrusion <= 0 or not any(key in values for key in 'XY'):
            continue
        if line.startswith(('G2 ', 'G3 ')):
            assert 'I' in values or 'J' in values, 'Positive-extrusion arc requires I/J center coordinates; R-only arcs are not supported'
        points = [[start[key] for key in 'XYZ'], [end[key] for key in 'XYZ']]
        arc_chord_error_bound = 0.0
        if line.startswith(('G2 ', 'G3 ')) and ('I' in values or 'J' in values):
            cx, cy = start['X'] + values.get('I', 0), start['Y'] + values.get('J', 0)
            radius = math.hypot(start['X'] - cx, start['Y'] - cy)
            a0 = math.atan2(start['Y'] - cy, start['X'] - cx)
            a1 = math.atan2(end['Y'] - cy, end['X'] - cx)
            sweep = (a1 - a0) % (2 * math.pi)
            if line.startswith('G2 '):
                sweep = -((a0 - a1) % (2 * math.pi))
            if abs(sweep) < 1e-12:
                sweep = -2 * math.pi if line.startswith('G2 ') else 2 * math.pi
            count = max(1, math.ceil(abs(sweep) / math.radians(2)))
            # Bound the difference between each sampled chord and its arc.
            # Include rounded endpoint-radius mismatch rather than assuming
            # perfectly equal radii in the exported decimal G-code.
            radial_error = abs(math.hypot(end['X'] - cx, end['Y'] - cy) - radius)
            arc_chord_error_bound = radius * (1 - math.cos(abs(sweep) / count / 2)) + radial_error
            points = [[cx + radius * math.cos(a0 + sweep * i / count), cy + radius * math.sin(a0 + sweep * i / count), start['Z'] + (end['Z'] - start['Z']) * i / count] for i in range(count + 1)]
            points[0], points[-1] = [start[key] for key in 'XYZ'], [end[key] for key in 'XYZ']
        for a, b in zip(points, points[1:]):
            yield {'a': a, 'b': b, 'feature': feature, 'extrusion': extrusion / (len(points) - 1),
                   'arc_chord_error_bound_mm': arc_chord_error_bound}


def intersects_box(a, b, low, high):
    t0, t1 = 0.0, 1.0
    for axis in range(3):
        delta = b[axis] - a[axis]
        if abs(delta) < 1e-12:
            if a[axis] < low[axis] or a[axis] > high[axis]:
                return False
            continue
        near, far = (low[axis] - a[axis]) / delta, (high[axis] - a[axis]) / delta
        if near > far:
            near, far = far, near
        t0, t1 = max(t0, near), min(t1, far)
        if t0 > t1:
            return False
    return True


def inspect_regions(project, regions):
    records = [{'name': region['name'], 'box_min_mm': region['min'], 'box_max_mm': region['max'], 'support_segments': 0, 'part_segments': 0, 'part_layers_mm': set(), 'features': set()} for region in regions]
    counts = {}
    for segment in extrusion_segments(project):
        feature = segment['feature']
        counts[feature] = counts.get(feature, 0) + 1
        if feature in ('Custom', 'Brim', ''):
            continue
        for record in records:
            if not intersects_box(segment['a'], segment['b'], record['box_min_mm'], record['box_max_mm']):
                continue
            if feature.startswith('Support'):
                record['support_segments'] += 1
            else:
                record['part_segments'] += 1
                record['part_layers_mm'].add(round(segment['b'][2], 3))
                record['features'].add(feature)
    for record in records:
        record['part_layers_mm'] = sorted(record['part_layers_mm'])
        record['features'] = sorted(record['features'])
    return {'positive_extrusion_features': counts, 'regions': records, 'method': 'Positive-extrusion centerline intersects specified closed boxes; G2/G3 arcs sampled at <=2degree steps.', 'physical_fit': False}
