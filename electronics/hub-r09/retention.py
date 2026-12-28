"""R09 cable management. Replay the seated hub in a private Limo process."""
import json
import math
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'hub-r06'))
from assembly_study import DEFAULT_EXECUTABLE, Maker, Mock, NativeCadClient, digest, load, read, ref, replay, save, view
from fit_check import occurrence_map


def reshape(a, ids, mock):
    back, rail, lid = (ids[key] for key in ('Back', 'Guide 1', 'Cover'))

    def box(target, name, xyz, size, op='join'):
        a.combine(target, a.box(name, xyz, size), op)

    # Fill the right side of the existing cap slot. Preserve the other side
    # for Pi power. The new opening takes the separate FC POWER plug.
    box(back, 'Rear divider', [-7, -5, 183], [2.4, 35, 20])
    box(back, 'FC feed opening', [-8, -1, 194.75], [5, 14, 7.5], 'cut')
    box(back, 'FC anchor', [-5, -1, 192.25], [17, 14, 2.5])
    for y in (1.5, 10.5):
        box(back, f'FC lacing {y}', [6.2, y-1, 191], [3.6, 2, 5], 'cut')

    # Lacing lands clear the upper controller envelope. The two T2 ends
    # pass up the outer edges. Excess length belongs between the lands.
    for name, x, y in [('J4', 18.5, 31), ('T2', 57.5, -26)]:
        box(back, name+' shelf', [-5, y-4, 209.5], [x+12.5, 8, 2.5])
        box(back, name+' rib', [-5, y-4, 211.5], [x-3, 2, 4])
        for side in (-1, 1):
            box(back, f'{name} lacing {side}', [x+4.5*side-1, y-1.8, 208.5], [2, 3.6, 5], 'cut')

    # Keep the tie behind the camera. There is only 0.3 mm between the
    # thermal envelope and the inside of its guide wall.
    box(rail, 'Depth cable land', [64, 35.8, 186], [13, 2.7, 13])
    for z in (188.5, 196.5):
        box(rail, f'Depth lacing {z}', [66.2, 34.8, z-1], [3.6, 5, 2], 'cut')
    # A single layer of four loose insulated wires crosses the edge here.
    # Both housings must be routed with the lid removed.
    box(lid, 'Depth edge recess', [56, 44, 169], [12, 1.5, 14], 'cut')

    # Adafruit 6574 rev B. Board axes -Y, -Z with components forward.
    # X1 centre 12.7,10.795. Both QT sockets have board Y = 8.89.
    a.move(ids['Depth PCB'],[-3,0,.715])
    lens = ids['Depth lens']
    a.move(lens,[-3,0,0])
    box(lens,'Sensor width',[88.8,-1.5,157.6],[1.6,3,6.4],'intersect')
    box(lens,'Sensor height',[88.8,-1.5,157.6],[1.6,3,6.4])
    for side in (-1,1):
        a.move(ids['Zone '+str(side)],[-4.8,-2.5*side,1.6*side])
        stop = ids['Depth stop '+str(side)]
        a.move(stop,[-4,0,0])
        box(stop,f'Depth board seat {side}',[86.5,10 if side==1 else -14,152.9],[2.2,4,.915])
        mock.box('Depth SH '+str(side),[88.8,7 if side==1 else -12.7,159.205],
                 [2.9,5.7,7],(207,218,225))
    mock.box('Depth plug',[88.8,12.7,158.705],[3,8,8],(242,164,48))
    box(ids['Face'],'Depth window clearance',[91,-7,153.1],[5,14,15.4],'cut')


def outline_distance(p, q):
    return max(max(a-d, c-b) for a,b,c,d in zip(
        p['bbox_min'],p['bbox_max'],q['bbox_min'],q['bbox_max']))


def build(dest):
    source = HERE/'installed/assembly.json'
    baseline = load(source)
    assert digest(DEFAULT_EXECUTABLE) == baseline['application']
    read(baseline['model'])
    for item in baseline['inputs']:
        read(item)
    ids = baseline['parts'].copy()
    prints = ['Back','Guide 1','Cover','Face','Depth stop 1','Depth stop -1']
    changed = prints+['Depth PCB','Depth lens','Zone 1','Zone -1','Depth SH 1','Depth SH -1','Depth plug']
    assert not dest.exists() and dest.parent == HERE
    with tempfile.TemporaryDirectory(dir=HERE) as tmp, NativeCadClient(timeout_seconds=160) as cad:
        folder = Path(tmp)
        replay(cad,HERE/'installed/Dock.limo')
        model = folder/'Harness.limo'
        a = Maker(cad)
        a.ids = {b['id'] for b in a.bodies()}
        assert a.ids == set(ids.values())
        reshape(a, ids, Mock(cad,a,ids))
        assert a.ids == set(ids.values())
        keys = changed[:2]+['Pi','PCB','Rear bridge','Serial 2','Power GH6','Pro','GH cable',
                            'QT cable','Servo leads','Flight processor','OTG end','Depth PCB','Depth plug','Depth SH 1']
        view(cad,'14 Separate leads',[ids[k] for k in keys], [177,149,319],[46,0,192])
        view(cad,'15 Lacing lands',[ids['Back'],ids['Guide 1']], [155,137,289],[32,0,190])
        depth = ['Depth stop 1','Depth stop -1'] + changed[6:]
        view(cad,'16 Qwiic head',[ids[k] for k in depth], [162,47,191],[89,0,162])
        view(cad,'17 Qwiic route',[ids[k] for k in depth+['Guide 1','PCB','QT cable','Rod 81 22','Deck post 70 38']],
             [144,163,126],[70,20,175])
        cad.call('recall_named_view',dict(name='14 Separate leads'))
        cad.call('project_set_visibility',dict(hidden_body_ids=[i for k,i in ids.items() if k not in keys],
                 hidden_sketch_names=[s['name'] for s in json.loads(cad.call('cad_project_model',{})['value'])['sketches']],
                 hidden_datum_plane_ids=[]))
        doc = json.loads(a.save(model))
        cad.call('cad_new_project',{})
        replay(cad,model)
        poses = {b['id']:b for b in a.bodies()}
        assert poses.keys() == a.ids
        occ = occurrence_map(cad)
        contacts = []
        for first in changed:
            for other in ids:
                if other in changed and changed.index(other)<=changed.index(first):
                    continue
                i,j = ids[first],ids[other]
                if outline_distance(poses[i],poses[j])>0.51:
                    continue
                check = cad.call('assembly_interference_check', dict(
                    occurrence_ids=[occ[i],occ[j]],clearance_threshold_mm=1000))
                assert check['exact'] and len(check['pairs'])==1
                pair = check['pairs'][0]
                assert {pair['body_a'],pair['body_b']}=={i,j}
                assert not pair['interfering'],(first,other,pair)
                contacts.append([first,other,round(pair['minimum_clearance_mm'],4)])
        print(len(contacts),'native pairs clear',flush=True)
        for part in prints:
            a.output(folder,part.replace(' ',''),ids[part])
        # Point-to-point lower bound at the assumed wire exits, before
        # bend radii, strain relief, vibration travel and connector datums.
        route = [[18.8,37.7,194.6],[18.5,31,214.25],[57.5,-26,214.25],[57.5,-32.3,203.6]]
        length = sum(map(math.dist,route,route[1:]))
        assert 100 < length < 150
        qt = [[43,37.8,194.6],[47,38,197.4],[60,40,196],[68,40,192.5],[62,43,184],
              [62,44.25,181],[62,44.25,171],[62,43,168],[62,39,163],[68,30,162.705],
              [87,30,162.705],[90.25,26,162.705],[90.25,20.7,162.705]]
        qt_length = sum(map(math.dist,qt,qt[1:]))
        # ST Table 2. Extend both package edges by the collector half angle.
        grow = (94.9-90.4)*math.tan(math.radians(37))
        margins = [round(7-1.5-grow,3),round(7.7-3.2-grow,3)]
        assert min(margins)>0
        stats = dict(release=False, inputs=[ref(source),baseline['model'],ref(Path(__file__).resolve())],
                     application=baseline['application'], features=len(doc['document']['history']['features']),
                     changed=changed, ids=ids, body_count=len(poses), checked_pairs_mm=contacts,
                     t2_trial_points_mm=route, t2_minimum_wire_mm=round(length,2),
                     t2_trial_catalog_mm=150, depth_edge_gap_mm=2.5, wall_remaining_mm=1.5,
                     depth_wire_waypoints_mm=qt, depth_polyline_mm=round(qt_length,2), depth_trial_catalog_mm=160,
                     collector_axis_margins_mm=margins,
                     sensor_source_sha256='74c518143ef990b078f5b5067fec5650935575cd21e55c17f1ac6ab25885cb8f',
                     scope='Rigid parts only. Verify actual cable bends, wrong-port reach, insulation and service access.')
        assert sum(p.stat().st_size for p in folder.iterdir()) < 2*1024**2
        dest.mkdir()
        for f in folder.iterdir():
            assert f.suffix in ('.limo','.step')
            f.rename(dest/f.name)
        stats['model'] = ref(dest/model.name)
        stats['parts'] = [ref(f) for f in sorted(dest.glob('*.step'))]
        save(dest/'check.json',stats)
        print(stats['features'],'features, T2 minimum',stats['t2_minimum_wire_mm'],'mm')


if __name__=='__main__':
    assert __debug__ and len(sys.argv)==2
    build((HERE/sys.argv[1]).resolve())
