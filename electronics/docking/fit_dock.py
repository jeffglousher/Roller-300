"""Static axis-aligned gauges in K10 and the separate retained S31 shell. No CAD saves."""
from pathlib import Path
import base64
import json
import math
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/'low-power'))
from fit import NativeCadClient, read, digest, native_box, clearance, occurrences, query, upper

# XYZ dimensions in each candidate's proposed orientation. The two gauges test one
# allocation, not alternate battery installations. Reserve 2 mm on each face.
PRODUCTS = {
    'LFP-3S9V1100': (30, 66, 58),
    'CU-JAS587': (25, 70, 59),
    'LF-H1P2S3R1WR': (29, 110, 66),
    '01DQ0047-06': (26.2, 85.05, 75.6),
    'BLF-1203AB': (27, 110, 75),
    'BLF-1203W': (39, 75, 72),
    'A1335': (34.53, 134.4, 55),
    'A110B': (44, 147, 50),
    'Shargeek 140': (30.5, 158, 65),
    'A1653': (25, 77, 36.8)
}


def test():
    if not __debug__:
        raise RuntimeError('Run without optimization')
    files = ['design/roller-k10/review/views.json','design/roller-k10-review/installed.json',
             'electronics/power/board/mount/fit.json','electronics/hub-r09/installed/assembly.json',
             'electronics/low-power/shell.json','electronics/low-power/fit.py',
             'tools/check_battery_corridors.py','tools/native_cad_client.py','electronics/docking/fit_dock.py']
    k,installed,p,h,ref = map(read,files[:5])
    assert installed['model']==k['model']
    for src in [k['model'],k['files']['frame'],p['model'],h['model'],*p['sources']]:
        assert digest(ROOT/src['path'])==src['sha256'],src['path']
        files.append(src['path'])
    assert read('design/roller-k9/review/views.json')['files']['frame']==k['files']['frame']
    shell='design/indoor-wheel-2026-10-17/native/source-s31-frame.step'
    assert ref['step_sha256']==digest(ROOT/shell) and ref['s31']==digest(ROOT/'Roller-300.nbcad')
    files += [shell,'Roller-300.nbcad']
    hashes={f:digest(ROOT/f) for f in files}

    def bounds(d,i,dx=0):
        return [[x+dx,y,z] for x,y,z in (d['poses'][str(i)][v] for v in ['bbox_min','bbox_max'])]
    drive={side+'.'+n:bounds(k,i) for side in ('left','right') for n,i in k[side].items()}
    e04=p['module_boxes']
    hub={n:bounds(h,i,-33) for n,i in h['parts'].items()}
    wheels=[v for n,v in drive.items() if n.endswith('.wheel')]
    inside=min(abs(c[1]) for w in wheels for c in w)
    assert 108 < inside < 109
    report=dict(release=False,physical_test=False,units='mm',sources=hashes,
                K10_wheel_inner_y_abs=inside, cases=[])
    cases=[]
    for name,(w,l,t) in PRODUCTS.items():
        # First screen was behind the entire frame. Move inboard to reduce pitch
        # moment and radial demand. Use the same datum with the gauges inflated.
        for suffix,edge in [(' aft',-46.5),(' inset',-25)]:
            cases.append((name+suffix,[edge-w-4,-l/2-2,125-t],[w+4,l+4,t+4]))
    # Conservative 3S common rectangular reserve covering the first two products.
    cases.extend([('3S reserve',[-59,-57,59],[34,114,70]),
                  ('3S reserve aft',[-80.5,-57,59],[34,114,70]),
                  ('3.52 display at 45 deg',[-38,-101,168],[86.5,51,51]),
                  ('3.52 display horizontal',[-38,-107,168],[86.5,57,15]),
                  ('front dock volume',[68,-27,99],[20,54,22]),
                  ('dock approach',[88,-30,96],[70,60,28])])
    with NativeCadClient(timeout_seconds=150) as c:
        report['native_executable_sha256']=digest(Path(c._process.args[0]))
        solids={}
        for title,path in [('K10',k['files']['frame']['path']),('S31',shell)]:
            c.call('solid_import_step',dict(file_name=Path(path).name,
                   data_base64=base64.b64encode((ROOT/path).read_bytes()).decode()))
            metrics=c.call('cad_compare_solids',{})['bodies']
            item,=[b for b in metrics if b['id'] not in [r['body_id'] for r in solids.values()]]
            solids[title],=occurrences(c,{item['id']})
            if title=='K10':
                actual=[item['bbox_min'],item['bbox_max']]
                expected=bounds(k,k['singles']['frame'])
                assert max(abs(a-b) for a,b in zip(sum(actual,[]),sum(expected,[])))<.01
        for i,(name,start,size) in enumerate(cases):
            gauge=native_box(c,'Study envelope '+str(i),start,size)
            region=[start,upper(start,size)]
            row=dict(name=name,xyz=region,size=size)
            for part,body in solids.items():
                pair=query(c,gauge,body)['pair']
                row[part]=dict(gap=round(pair['minimum_clearance_mm'],4),
                               overlap=round(pair['overlap_volume_mm3'],4),
                               clear=not pair['interfering'] and pair['overlap_volume_mm3']==0
                                     and pair['minimum_clearance_mm']>.01)
            for group,boxes in [('K10_drive',drive),('R09',hub),('E04',e04)]:
                distance,label=min((clearance(region,v),n) for n,v in boxes.items())
                row[group]=[round(distance,4),label]
            row['K10_screen']=row['K10']['clear'] and all(row[v][0]>.01 for v in ['K10_drive','R09','E04'])
            row['max_radius_around_axle']=round(max(math.hypot(x,z-123)
                for x in (region[0][0],region[1][0]) for z in (region[0][2],region[1][2])),3)
            report['cases'].append(row)
            print(name,row['K10_screen'],row['K10']['gap'],row['K10_drive'],row['E04'],row['S31']['clear'],flush=True)
    assert all(digest(ROOT/file)==sha for file,sha in hashes.items())
    return report


if __name__=='__main__':
    data=test()
    out=HERE/'fit.json'
    if '--write' in sys.argv:
        out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    assert json.loads(out.read_bytes())==data
