"""Source-bound, offline checks of the R07 dock revision and the M4 encoded rim."""
from pathlib import Path
import itertools,math,json,sys,struct,zipfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from validate import ROOT,require,boxes,overlap,rays,identity,measure_band
import materials
def get(name):
    return json.loads((HERE/name).read_bytes())
def check(row):
    require(identity(ROOT/row['path'])==row,row['path'])
def main():
    w=get('encoder/wheel.json')
    m=get('module/assembly.json')
    p=get('module/contacts.json')
    require(not w['release'] and not m['release'] and m['model']==p['model'],'models')
    c=get('coupon/wheel.json')
    for row in [*m['inputs'],w['source'],w['wheel'],w['code'],c['code'],c['wheel']]:
        check(row)
    for doc,folder,views in [(m,'module',9),(w,'encoder',4),(c,'coupon',1)]:
        check(doc['model'])
        with zipfile.ZipFile(ROOT/doc['model']['path']) as f:
            data=json.loads(f.read('model.json'))
            require(len(data['document']['history']['features'])==doc['features'] and len(data['views'])==views,folder)
        if doc is c:continue
        snap=get(folder+'/captures.json')
        require(snap['errors']==0 and snap['model']==doc['model'],folder)
        for row in snap['images'].values():check(row)
    desktop=get('../../../design/modular-preload/M4/desktop.json')
    check(desktop['assembly'])
    check(desktop['model'])
    ids=get('../../../design/modular-preload/M4/views.json')
    require(desktop['status']=='reopened' and desktop['reopen']['error_count']==0 and desktop['views_match']
            and ids['model']==desktop['model'] and ids['files']['wheel']==w['wheel'],'M4 reopen')
    machine=boxes(dict(ids={k:k for k in desktop['poses']},poses=desktop['poses']))
    require(len(machine)==67,'M4 bodies')
    local=boxes(dict(ids=m['parts'],poses=m['poses']))
    expected=set()
    for a,b in itertools.combinations(local,2):
        if {a,b}=={'Original','Pro'}: continue
        if max(max(l-h,bot-t) for l,t,bot,h in zip(*local[a],*local[b]))<=.51:
            expected.add((a,b))
    require({(a,b) for a,b,_,_ in p['pairs']}==expected and len(p['pairs'])==len(expected),'pair coverage')
    clashes={(a,b) for a,b,_,hit in p['pairs'] if hit}
    require(clashes=={('GH cable','PCB'),('QT cable','PCB')}|
            {(f'M2.5 stem {x} {s}',f'Nut gauge {x} {s}') for x in [73,87] for s in [-1,1]},'unexpected contact')
    # The cover is 226 high at the face and 230 at the small camera pocket.
    # A single box for its full width and height would falsely include air.
    gen=(HERE/'cradle.py').read_text('utf8')
    require('Camera rise",[72,-38.5,225],[18.5,77,5]' in gen and local['Cover'][1][2]==230,'roof shape')
    dock={k:[[x-33,y,z] for x,y,z in coords] for k,coords in local.items()}
    dock['Cover'][1][2]=226
    dock['Rise']=[[39,-38.5,225],[57.5,38.5,230]]
    radius=max(math.hypot(x,z-123) for a,b in dock.values() for x in (a[0],b[0]) for z in (a[2],b[2]))
    require(radius<123,'silhouette')
    box=[[-40,-47,147.8],[62.35,47,230]]
    require(not any(overlap(box,x) for x in machine.values()),'hardware envelope')
    # M4 journals share a solid with their much larger rims. Use triangle bounds
    # to refine the two broad-phase candidates from this combined body.
    wheel=ROOT/'design/modular-preload/wheel-d/wheel.stl'
    band=measure_band(wheel,108.4)
    require(get('../../../design/modular-preload/wheel-d/build.json')['parts']['wheel']['stl']==band['source'],'rim')
    triangles=[list(zip(*[iter(t)]*3)) for t in struct.iter_unpack('<12x9f2x',wheel.read_bytes()[84:])]
    down=(2,-1,(1,0))
    pos=(0,1,(1,2))
    lens=[37,0,147.8]
    for side,label in [(1,'left'),(-1,'right')]:
        key=str(ids[label]['wheel'])
        u=sorted([74*side,95*side])
        gauge=[[65,u[0],196],[95,u[1],226]]
        require([k for k,v in machine.items() if overlap(gauge,v)]==[key],'reader broad phase')
        del machine[key]
        bounds={}
        for index,tri in enumerate(triangles):
            pts=[(side*x,side*y,z) for x,y,z in tri]
            bounds[index]=[[fn(axis) for axis in zip(*pts)] for fn in (min,max)]
        require(not any(overlap(gauge,t) for t in bounds.values()),'reader to wheel')
        require(not rays('Floor lens',down,lens,[66,41],bounds),'wheel to floor')
        for name,origin,fov in [('thermal',[62.3,13,206],[56,42]),('depth',[62.35,0,160.8],[60,60])]:
            require(not rays(name,pos,origin,fov,bounds),name)
    all_bodies={**machine,**dock}
    rear=rays('Floor lens',down,lens,[66,41],all_bodies)
    require(all(all_bodies[k][1][0]<=32 for k in rear),'floor mask')
    require(not rays('Thermal lens',pos,[62.3,13,206],[56,42],all_bodies),'thermal')
    require(not rays('Depth',pos,[62.35,0,160.8],[60,60],all_bodies),'depth')
    result=dict(release=False,selected_M4=desktop['model'],standoff=band,M4_bodies=67,hub_bodies=len(local),
                checked_pairs=len(expected),expected_overlaps=[list(x) for x in sorted(clashes)],module_translation_mm=[-33,0,0],
                envelope_mm=box,nominal_max_radius_mm=round(radius,3),wheel_margin_mm=round(123-radius,3),
                floor_rear_candidates=rear,forward_half_mm=[191.96,55.26],
                thermal_proxy_xyz=[62.3,13,206],reader_clearance_mesh_triangles_per_side=len(triangles),
                note='Nominal static gauges only. No tolerance, cable, withdrawal, service or optical qualification.')
    file=HERE/'screen.json'
    if sys.argv[1:]==['--write']:
        file.write_text(json.dumps(result,indent=2)+'\n','utf8')
    require(get('screen.json')==result,'screen stale')
    print('PASS M4, dock, optics, reader gauges and native replay records.',len(expected),'pairs,',len(clashes),'known gauge overlaps.')
    materials.export()
    materials.export(coupon=True)
if __name__=='__main__':main()
