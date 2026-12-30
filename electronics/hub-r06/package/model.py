"""Build one common tray on the preserved R06 datums in a private Limo session."""
from pathlib import Path
import sys
import json
import tempfile
import zipfile
from itertools import combinations

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from assembly_study import (HERE, ROOT, NativeCadClient, Maker, Mock, load, read, ref, save,
                            replay, view, cylinder_z, DEFAULT_EXECUTABLE, digest, metal, yellow)
from fit_check import occurrence_map, overlap


class TrayMaker(Maker):
    def call(self, name, args):
        result = super().call(name, args)
        if name == "sketch_begin":
            super().call("sketch_set_grid_snap", dict(enabled=False))
        return result


EXCLUDE = {'P08', 'Pixracer', 'FCstack', 'FCarrow', 'TowerL', 'TowerR', 'SeatL', 'SeatR',
           'MarkerL', 'MarkerR'}


def make_tray(a, params):
    body = a.box('Common tray web', [-16, -58, 147], [40, 115, 3])
    holes = []
    def add(name, xyz, dims):
        a.combine(body, a.box(name + str(xyz[1]), xyz, dims))
    for y in (-29, 29):
        add('Rear dock tab', [-24, y-5, 147], [9, 10, 3])
        add('Front dock arm', [23, y-5, 147], [24, 10, 3])
        add('Fork pedestal', [39, y-4, 149], [8, 8, 15])
        holes += [('Dock', 3.4, -20, y), ('Dock', 3.4, 30, y), ('Fork', 3, 43, y)]
    for key, outer, bore in [('Pi', 6.2, 2.9), ('Pix', 7.4, 3.4)]:
        for i, (x, y) in enumerate(params[key+'_support_points_xy_mm']):
            a.combine(body, cylinder_z(a, key+' seat '+str(i), outer, 149,
                                       params[key+'_mount_z_mm'], x, y))
            holes.append((key, bore, x, y))
    for i, (name, diameter, x, y) in enumerate(holes):
        a.zhole(body, name+' clearance '+str(i), diameter, x, y, 146, 165)
    for n, (x,y,w,h) in enumerate([(-9,-46,26,42), (-6,23,20,27)]):
        a.combine(body, a.box('Open bay '+str(n), [x,y,146], [w,h,5]), 'cut')
    return body, holes


def build(folder):
    meta = load(HERE/'layout.json')
    assert digest(DEFAULT_EXECUTABLE) == meta['application']
    read(meta['model'])
    for row in meta['sources']:
        read(row)
    assert EXCLUDE.issubset(meta['ids'])
    common = {k:i for k,i in meta['ids'].items() if k not in EXCLUDE}
    params = load(ROOT/'parameters.json')['electronics_carrier']
    r = dict(source=ref(Path(__file__).resolve()), original=meta['model'], runtime=meta['application'],
             released=False, inputs=[ref(HERE/'layout.json'), ref(ROOT/'parameters.json'),
             ref(ROOT/'design/modular-fit/M3/views.json')], parts=common)
    with NativeCadClient(timeout_seconds=210) as c:
        old = replay(c,HERE/'R06.limo')
        a = TrayMaker(c)
        a.ids = set(meta['ids'].values())
        paint = Mock(c, a, common)
        print('Making common tray', flush=True)
        tray, holes = make_tray(a,params)
        r['holes'] = holes
        paint.add('Tray',tray,(45,118,169))
        # Retain the surveyed axes. These two plates are mutually exclusive fit gauges.
        for key, edge, bore, colour in [('Original',36,3.25,(57,70,86)),('Pro',36.6,4.1,(115,65,143))]:
            fc=a.box(key+' outline gauge',[4-edge/2,37-edge/2,158],[edge,edge,1.6])
            for j,(x,y) in enumerate(params['Pix_support_points_xy_mm']):
                a.zhole(fc,key+' hole '+str(j),bore,x,y,157,161)
            paint.add(key,fc,colour)
        paint.box('TopAllowance',[-8,25,159.6],[24,24,7.4],(49,51,63))
        paint.box('BottomAllowance',[-6,21,153.5],[20,32,4.5],metal)
        # Clearance volumes only. Header orientation and exits need physical confirmation.
        paint.box('ServoExit',[-34,26.5,160],[20,21,9],(210,148,71))
        paint.box('T2Exit',[22.3,38,159.6],[13,11,5],(71,177,177))
        paint.box('PowerExit',[-8,8.7,153.5],[10,10,4.5],(203,103,64))
        paint.box('FillLeft',[53,17,169.25],[4,4,2],yellow)
        paint.box('FillRight',[53,-49,169.25],[4,4,2],yellow)
        def active(exclude):
            return [i for k,i in common.items() if k!=exclude]
        pro = active('Original')
        for name, group in [('06 Pro installed',pro),('07 Original installed',active('Pro'))]:
            view(c,name,group,[-125,193,348],[21,0,160])
        view(c,'08 Shared tray',[tray],[128,164,345],[10,0,150])
        view(c,'09 Lift-off group',pro,[-145,214,325],[22,0,178],
             {i:[0,0,32] for i in pro if i!=tray})
        view(c,'10 Under tray',pro,[171,195,-64],[18,0,158])
        c.call('recall_named_view',dict(name='06 Pro installed'))
        c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-set(pro)),
               hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],
               hidden_datum_plane_ids=[]))
        path=folder/'Package.limo'
        d=json.loads(a.save(path))
        assert d['views'][:5]==old['views'] and len(d['views'])==10
        circles = {s['name']: list(e['center'].values()) for s in d['sketches']
                   for _, e in s['snapshot']['entities'] if e['type']=='circle'}
        for i,(label,_,x,y) in enumerate(holes):
            assert circles[label+' clearance '+str(i)] == [x,y]
        for i,xy in enumerate(params['Pix_support_points_xy_mm']):
            for prefix in ('Original hole ', 'Pro hole ', 'Pix seat '):
                assert circles[prefix+str(i)] == xy
        r.update(model=ref(path),features=len(d['document']['history']['features']))
        print('Reopening',r['model'],flush=True)
        c.call('cad_new_project',{})
        replay(c,path)
        poses={b['id']: b for b in a.bodies() if b['id'] in common.values()}
        assert set(poses)==set(common.values())
        r['poses']=poses
        occ=occurrence_map(c)
        r['pairs']=[]
        for u,w in combinations(common,2):
            if {u,w}=={'Original','Pro'} or (u in meta['ids'] and w in meta['ids']):
                continue
            i,j=common[u],common[w]
            wanted = 'Tray' in (u,w) or u.endswith('Exit') or w.endswith('Exit')
            p,q=poses[i],poses[j]
            gap=max(max(l-h,b-t) for l,t,b,h in zip(p['bbox_min'],p['bbox_max'],q['bbox_min'],q['bbox_max']))
            if not overlap(p,q) and not (wanted and gap<=6):
                continue
            result=c.call('assembly_interference_check',dict(
                occurrence_ids=[occ[i],occ[j]],clearance_threshold_mm=1000))
            assert result['exact'] and len(result['pairs'])==1
            pair=result['pairs'][0]
            assert {pair['body_a'], pair['body_b']}=={i,j}
            r['pairs'].append([u,w,pair['minimum_clearance_mm'],pair['interfering']])
            print(u,w,round(pair['minimum_clearance_mm'],3),pair['interfering'],flush=True)
        save(folder/'study.json',r)


def capture(folder):
    from render_bench import ReviewDesktop
    r=load(folder/'study.json')
    read(r['model'])
    path=folder/'Package.limo'
    with zipfile.ZipFile(path) as f:
        views=json.loads(f.read('model.json'))['views']
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        with ReviewDesktop(path,Path(scratch)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=190,expected_features=r['features'])
            d=json.loads(Path(ready.pop('native_published_model')).read_bytes())
            assert d['views']==views and ready['error_count']==0
            images={}
            for n,label in [(6,'installed'),(8,'tray'),(9,'lift')]:
                p=folder/(label+'.png')
                c.call('recall_named_view',dict(name=views[n-1]['name']))
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                resp=c.call('cad_interface',dict(action='capture',path=str(p),overwrite=False,session_id=ready['session_id']))
                assert resp['status']=='applied' and p.is_file()
                images[label]=ref(p)
                print(label,p.stat().st_size,flush=True)
            save(folder/'captures.json',dict(model=r['model'],images=images,errors=0))


if __name__=='__main__':
    assert __debug__
    folder=OUT/sys.argv[2]
    assert folder.resolve().parent==OUT and folder.name==sys.argv[2]
    if sys.argv[1]=='build':
        folder.mkdir()
        build(folder)
    elif sys.argv[1]=='capture':
        capture(folder)
