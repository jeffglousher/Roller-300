"""Package native CAD print placements with the existing qualified slicer settings.

This changes manufacturing metadata only. Native vertices, triangle order and
print transforms are copied exactly; no CAD geometry or staged project is edited.
The output is an unsliced Bambu project until Bambu Studio exports toolpaths.
"""
from pathlib import Path
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile

CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
NS = {'c': CORE}
ET.register_namespace('', CORE)
IDENTITY = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]


def placed_normal_meshes(project, include_support_blockers=False):
    """Return ordered normal-part triangles in manufacturing coordinates."""
    with zipfile.ZipFile(project) as archive:
        roots = {name: ET.fromstring(archive.read(name)) for name in archive.namelist() if name.endswith('.model')}
        config = ET.fromstring(archive.read('Metadata/model_settings.config')) if 'Metadata/model_settings.config' in archive.namelist() else None
    allowed = {} if config is None else {obj.get('id'): {part.get('id') for part in obj.findall('part') if part.get('subtype') == 'normal_part' or include_support_blockers and part.get('subtype') == 'support_blocker'} for obj in config.findall('object')}
    production_path = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path'

    def transform(point, matrix):
        return [sum(point[j] * matrix[3 * j + i] for j in range(3)) + matrix[9 + i] for i in range(3)]

    def visit(file, object_id, transforms, allowed_parts=None):
        obj = roots[file].find(f"c:resources/c:object[@id='{object_id}']", NS)
        assert obj is not None
        mesh = obj.find('c:mesh', NS)
        if mesh is not None:
            vertices = [[float(vertex.get(axis)) for axis in ('x', 'y', 'z')] for vertex in mesh.findall('c:vertices/c:vertex', NS)]
            for matrix in transforms:
                vertices = [transform(vertex, matrix) for vertex in vertices]
            triangles = [[vertices[int(face.get(key))] for key in ('v1', 'v2', 'v3')] for face in mesh.findall('c:triangles/c:triangle', NS)]
            yield triangles
        for component in obj.findall('c:components/c:component', NS):
            if allowed_parts is not None and component.get('objectid') not in allowed_parts:
                continue
            target_file = component.get(production_path, file).lstrip('/')
            matrix = [float(value) for value in component.get('transform', ' '.join(map(str, IDENTITY))).split()]
            yield from visit(target_file, component.get('objectid'), [matrix, *transforms])

    root = roots['3D/3dmodel.model']
    assert root.get('unit') == 'millimeter'
    result = []
    for item in root.findall('c:build/c:item', NS):
        matrix = [float(value) for value in item.get('transform', ' '.join(map(str, IDENTITY))).split()]
        result.extend(visit('3D/3dmodel.model', item.get('objectid'), [matrix], allowed.get(item.get('objectid'))))
    return result


def verify_sliced_geometry(native, sliced):
    expected, actual = placed_normal_meshes(native), placed_normal_meshes(sliced)
    assert len(expected) == len(actual), 'Normal part count changed during slicer export'
    records = []
    for index, (before, after) in enumerate(zip(expected, actual)):
        assert len(before) == len(after), 'Normal mesh triangle count changed during slicer export'
        maximum_error = max(abs(a - b) for t0, t1 in zip(before, after) for p0, p1 in zip(t0, t1) for a, b in zip(p0, p1))
        assert maximum_error <= 1e-4, f'Normal geometry or print placement changed by {maximum_error}mm'
        bounds = [[min(point[axis] for triangle in after for point in triangle), max(point[axis] for triangle in after for point in triangle)] for axis in range(3)]
        records.append({'part_index': index, 'triangles': len(before), 'maximum_vertex_coordinate_difference_mm': maximum_error, 'placed_xyz_bounds_mm': bounds})
    return {'normal_parts': records, 'native_geometry_and_saved_print_placement_match_within_mm': 1e-4, 'support_blockers_excluded_from_normal_part_comparison': True, 'passed': True}


def prepare(native, settings_project, output, title, support=True, board_cell_blockers=False, blocker_regions=None):
    native, settings_project, output = map(Path, (native, settings_project, output))
    with zipfile.ZipFile(settings_project) as archive:
        settings = json.loads(archive.read('Metadata/project_settings.config'))
    settings['enable_support'] = '1' if support else '0'
    settings['print_settings_id'] = 'Roller-300 PETG fit - 0.20mm X2D'
    with zipfile.ZipFile(native) as archive:
        original = {name: archive.read(name) for name in archive.namelist()}
    root = ET.fromstring(original['3D/3dmodel.model'])
    resources = root.find('c:resources', NS)
    assert resources is not None
    native_meshes = {
        obj.attrib['id']: ET.tostring(obj.find('c:mesh', NS))
        for obj in resources.findall('c:object', NS)
        if obj.find('c:mesh', NS) is not None
    }
    native_build = [dict(item.attrib) for item in root.findall('c:build/c:item', NS)]
    blocker_ids = {}
    recipes = list(blocker_regions or [])
    if board_cell_blockers:
        proof = json.loads(Path('design/interior-refit-2026-10-10/cassette-geometry-equivalence.json').read_text())
        cells = proof['retained_cell_transfer']['final_anchor_cell_preservation']['checks']
        cells = [cell for cell in cells if cell['kind'] == 'removed']
        assert len(cells) == 8
        builds = root.findall('c:build/c:item', NS)
        assert len(builds) == 1, 'Board-cell blocker recipe applies only to the single P08 cassette'
        recipes.extend({'build_index': 0, 'name': 'Keep ' + cell['cell'] + ' nut pocket and mouth free of supports', 'min': cell['box_min_mm'], 'max': cell['box_max_mm']} for cell in cells)
    if recipes:
        builds = root.findall('c:build/c:item', NS)
        next_id = max(int(obj.get('id')) for obj in resources) + 1
        triangles = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
        for recipe in recipes:
            owner = resources.find(f"c:object[@id='{builds[recipe['build_index']].attrib['objectid']}']", NS)
            assert owner is not None
            components = owner.find('c:components', NS)
            assert components is not None
            low, high = recipe['min'], recipe['max']
            x0, y0, z0 = low[0] - .4, low[1] - .4, low[2] - .1
            x1, y1, z1 = high[0] + .4, high[1] + .4, high[2] + .1
            obj = ET.SubElement(resources, f'{{{CORE}}}object', {'id': str(next_id), 'type': 'model', 'name': recipe['name']})
            mesh = ET.SubElement(obj, f'{{{CORE}}}mesh')
            vertices = ET.SubElement(mesh, f'{{{CORE}}}vertices')
            for x, y, z in [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]:
                ET.SubElement(vertices, f'{{{CORE}}}vertex', {'x': str(x), 'y': str(y), 'z': str(z)})
            faces = ET.SubElement(mesh, f'{{{CORE}}}triangles')
            for a, b, c in triangles:
                ET.SubElement(faces, f'{{{CORE}}}triangle', {'v1': str(a), 'v2': str(b), 'v3': str(c)})
            ET.SubElement(components, f'{{{CORE}}}component', {'objectid': str(next_id), 'transform': '1 0 0 0 1 0 0 0 1 0 0 0'})
            blocker_ids[str(next_id)] = obj.get('name')
            next_id += 1
    for metadata in root.findall('c:metadata', NS):
        if metadata.get('name') == 'Application':
            metadata.text = 'BambuStudio-' + settings['version']
        if metadata.get('name') == 'Title':
            metadata.text = title
    ET.SubElement(root, f'{{{CORE}}}metadata', {'name': 'BambuStudio:3mfVersion'}).text = '1'
    config = ET.Element('config')
    for item_index, item in enumerate(root.findall('c:build/c:item', NS)):
        obj_id = item.attrib['objectid']
        obj = resources.find(f"c:object[@id='{obj_id}']", NS)
        assert obj is not None
        obj_config = ET.SubElement(config, 'object', {'id': obj_id})
        ET.SubElement(obj_config, 'metadata', {'key': 'name', 'value': f'{title} {item_index + 1}'})
        ET.SubElement(obj_config, 'metadata', {'key': 'extruder', 'value': '1'})
        components = obj.findall('c:components/c:component', NS)
        for component in components:
            part_id = component.attrib['objectid']
            mesh_obj = resources.find(f"c:object[@id='{part_id}']", NS)
            assert mesh_obj is not None and mesh_obj.find('c:mesh', NS) is not None
            triangles = mesh_obj.findall('c:mesh/c:triangles/c:triangle', NS)
            part = ET.SubElement(obj_config, 'part', {'id': part_id, 'subtype': 'support_blocker' if part_id in blocker_ids else 'normal_part'})
            ET.SubElement(part, 'metadata', {'key': 'name', 'value': mesh_obj.get('name', title)})
            ET.SubElement(part, 'metadata', {'key': 'source_file', 'value': native.name})
            ET.SubElement(part, 'mesh_stat', {'face_count': str(len(triangles)), 'edges_fixed': '0', 'degenerate_facets': '0', 'facets_removed': '0', 'facets_reversed': '0', 'backwards_edges': '0'})
    plate = ET.SubElement(config, 'plate')
    for key, value in [('plater_id', '1'), ('plater_name', title), ('locked', 'false'), ('filament_map_mode', 'Auto For Flush'), ('filament_maps', '1')]:
        ET.SubElement(plate, 'metadata', {'key': key, 'value': value})
    for item_index, item in enumerate(root.findall('c:build/c:item', NS)):
        instance = ET.SubElement(plate, 'model_instance')
        for key, value in [('object_id', item.attrib['objectid']), ('instance_id', '0'), ('identify_id', str(8 + item_index * 4))]:
            ET.SubElement(instance, 'metadata', {'key': key, 'value': value})
    ET.SubElement(config, 'assemble')
    root_after = ET.fromstring(ET.tostring(root))
    assert [dict(item.attrib) for item in root_after.findall('c:build/c:item', NS)] == native_build
    for obj in root_after.findall('c:resources/c:object', NS):
        mesh = obj.find('c:mesh', NS)
        if mesh is not None and obj.attrib['id'] in native_meshes:
            assert ET.tostring(mesh) == native_meshes[obj.attrib['id']]
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in original.items():
            archive.writestr(name, ET.tostring(root, encoding='utf-8', xml_declaration=True) if name == '3D/3dmodel.model' else data)
        archive.writestr('Metadata/project_settings.config', json.dumps(settings, indent=2) + '\n')
        archive.writestr('Metadata/model_settings.config', ET.tostring(config, encoding='utf-8', xml_declaration=True))
    with zipfile.ZipFile(output) as archive:
        assert archive.testzip() is None
    return {'native': native.as_posix(), 'native_sha256': hashlib.sha256(native.read_bytes()).hexdigest(), 'project': output.as_posix(), 'project_sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'native_vertices_triangles_transforms_preserved': True, 'support_blocker_count': len(blocker_ids), 'sliced': False, 'support': support}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native')
    parser.add_argument('output')
    parser.add_argument('--settings-project', default='first-prints/receiving-fit-gate-2026-10-06/Roller-300-small-fit-gate.3mf')
    parser.add_argument('--title', required=True)
    parser.add_argument('--no-support', action='store_true')
    parser.add_argument('--block-board-cells', action='store_true')
    parser.add_argument('--blocker-regions', help='JSON list of native-coordinate support blocker boxes, each with build_index/name/min/max')
    args = parser.parse_args()
    blockers = json.loads(Path(args.blocker_regions).read_text()) if args.blocker_regions else None
    print(json.dumps(prepare(args.native, args.settings_project, args.output, args.title, not args.no_support, args.block_board_cells, blockers), indent=2))
