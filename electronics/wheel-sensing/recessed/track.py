"""Directly coloured K23 full wheel. Never save or slice the source assembly in place."""
from pathlib import Path
import json, sys, math, struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'design/modular-drive'))
from common import (Maker,NativeCadClient,ROOT,ref,read,load,save,view,replay,find_base64,
                    mesh_review,compact_native_stl,runtime_receipt)
K23=ROOT/'design/roller-k23'
# World (radius, outboard Y). The root starts on the bed and grows to the
# track with two 45 degree tapers. The inboard face clears the original spokes.
SUPPORT=[(93,127.5),(101,127.5),(101,128.9),(97.6,132.3),
         (97.6,140.3),(96.4,140.3),(96.4,132.3),(93,128.9)]
WHITE=[(93,127.5),(101,127.5),(101,128.3),(93,128.3)]
def arc(a,name,points,angle):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,p in enumerate(points):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',points[(i+1)%len(points)]))})
    a.call('sketch_finish',{})
    a.call('solid_revolve',dict(sketch_name=name,profile_indices=[0],axis_origin=dict(x=0,y=0),
          axis_direction=dict(x=0,y=1),angle_deg=angle,flip=False,operation='new_body',target_body_ids=[]))
    return a.placed(a.added(),[0,0,123])


def build(folder):
    sys.path.insert(0,str(K23))
    import plate23
    wheel=plate23.items()['wheel']
    read(wheel['step'])
    read(wheel['stl'])
    r=dict(code=ref(Path(__file__).resolve()),wheel=wheel['step'],shape=wheel['stl'],
           runtime=runtime_receipt(),release=False,materials={},copies=24)
    with NativeCadClient(timeout_seconds=240) as c:
        a=Maker(c)
        main=a.import_ref('K23 wheel',ROOT/wheel['step']['path'])
        assert a.ids=={main}
        web=arc(a,'Continuous rib and recessed face',SUPPORT,360)
        a.combine(main,web,'join')
        assert a.ids=={main}
        print('joined',flush=True)
        s=arc(a,'Axial white sector',WHITE,7.5)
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
            view(c,name,bodies,eye,[0,127.5,123])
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
    read(wheel['step'])

if __name__=='__main__':
    dest=HERE/sys.argv[1]
    assert __debug__ and dest.resolve().parent==HERE and dest.name=='wheel'
    dest.mkdir()
    build(dest)




