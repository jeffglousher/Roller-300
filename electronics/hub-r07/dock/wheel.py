"""One derivative of M4. Never save or slice the source assembly in place."""
from pathlib import Path
import json, sys, math, struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'design/modular-drive'))
from common import (Maker,NativeCadClient,ROOT,ref,read,load,save,view,replay,find_base64,
                    mesh_review,compact_native_stl,runtime_receipt)
M4=ROOT/'design/modular-preload'
def build(folder):
    source=load(M4/'wheel-d/build.json')
    meta=load(M4/'M4/views.json')
    assert source['parts']['wheel']['step']==meta['files']['wheel']
    read(source['model'])
    read(meta['files']['wheel'])
    assert source['runtime']==runtime_receipt()
    r=dict(code=ref(Path(__file__).resolve()),source=source['model'],wheel=meta['files']['wheel'],
           runtime=source['runtime'],release=False,materials={},copies=24)
    with NativeCadClient(timeout_seconds=220) as c:
        replay(c,ROOT/source['model']['path'])
        a=Maker(c)
        a.ids={k['id']for k in a.bodies()}
        main=source['parts']['wheel']['body']
        assert a.ids=={main}
        name='Inlay section'
        # Whole flat inboard lip with its existing 45 degree outer chamfer.
        points=[(116,108.4),(122.2,108.4),(121.5,109.1),(116,109.1)]
        a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
        a.call('sketch_set_grid_snap',dict(enabled=False))
        for i,p in enumerate(points):
            a.call('sketch_add_line_locked',dict(**{'from':dict(zip('xy',p))},to_hint=dict(zip('xy',points[(i+1)%4]))))
        a.call('sketch_finish',{})
        a.call('solid_revolve',dict(sketch_name=name,profile_indices=[0],axis_origin=dict(x=0,y=0),
          axis_direction=dict(x=0,y=1),angle_deg=7.5,flip=False,operation='new_body',target_body_ids=[]))
        s=a.placed(a.added(),[0,0,123])
        marks=[s]+[a.pattern(s,i*math.pi/12) for i in range(1,24)]
        print('sectors',len(marks),flush=True)
        a.call('solid_combine',dict(target_body_id=main,tool_body_ids=marks,operation='cut',keep_tools=True))
        print('partitioned',flush=True)
        assert {b['id']for b in a.bodies()}=={main,*marks}
        for b in [main]+marks:
            rgb=(48,60,73) if b==main else (255,253,238)
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                material_name='PETG',brand='Trial',color_name='Dark' if b==main else 'White',
                filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        r['materials']={'body':[main],'marks':marks}
        for name,eye,bodies in [('Inboard',[118,-326,254],[main]+marks),
                                 ('Optical track',[0,-326,123],[main]+marks),
                                 ('Light regions',[0,-326,123],marks)]:
            view(c,name,bodies,eye,[0,111,123])
        c.call('recall_named_view',dict(name='Optical track'))
        c.call('project_set_visibility',dict(hidden_body_ids=[],
            hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],
            hidden_datum_plane_ids=[]))
        model=folder/'Track.limo'
        doc=json.loads(a.save(model))
        r['model']=ref(model)
        r['features']=len(doc['document']['history']['features'])
        c.call('cad_new_project',{})
        replay(c,model)
        assert len(a.bodies())==25
        print('replay',r['features'],flush=True)
        save(folder/'wheel.json',r)
        r['meshes']={}
        for name,ids in r['materials'].items():
            _,native=find_base64(a.call('solid_export_stl',dict(body_ids=ids,scope='definition',
                                                   linear_deflection=.03,angular_deflection=.15)))
            stl=compact_native_stl(native)[0]
            info=mesh_review(stl)
            print(name,info,flush=True)
            assert info['connected_components']==len(ids) and not info['boundary_edge_count'] and not info['nonmanifold_edge_count']
            p=folder/(name+'.stl')
            p.write_bytes(stl)
            r['meshes'][name]=dict(file=ref(p),checks=info)
        save(folder/'wheel.json',r)
    read(source['model'])

if __name__=='__main__':
    dest=HERE/sys.argv[1]
    assert __debug__ and dest.resolve().parent==HERE and dest.name==sys.argv[1]
    dest.mkdir()
    build(dest)
