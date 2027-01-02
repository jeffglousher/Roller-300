"""Small concentric three-cycle optical witness. 0.80 mm white depth matches the four 0.20 mm wheel layers after slicing."""
from track import *
def arc(a,name,points,angle):
    a.call('sketch_begin',dict(name=name,plane=dict(type='origin_plane',plane='xy')))
    a.call('sketch_set_grid_snap',dict(enabled=False))
    for i,p in enumerate(points):
        a.call('sketch_add_line_locked',{'from':dict(zip('xy',p)),'to_hint':dict(zip('xy',points[(i+1)%len(points)]))})
    a.call('sketch_finish',{})
    a.call('solid_revolve',dict(sketch_name=name,profile_indices=[0],axis_origin=dict(x=0,y=0),
          axis_direction=dict(x=0,y=1),angle_deg=angle,flip=False,operation='new_body',target_body_ids=[]))
    return a.placed(a.added(),[0,0,123])

def sample(path):
    path.mkdir()
    r=dict(release=False,code=ref(Path(__file__).resolve()),wheel=ref(HERE/'track.py'),meshes={})
    with NativeCadClient(timeout_seconds=160) as c:
        a=Maker(c)
        b=arc(a,'Test sector',[(116,108.4),(122.2,108.4),(120.8,109.8),(120.8,111.0),(116,111.0)],45)
        s=arc(a,'Light stripe',[(116,108.4),(122.2,108.4),(121.5,109.2),(116,109.2)],7.5)
        marks=[s]+[a.pattern(s,i*math.pi/12) for i in (1,2)]
        a.call('solid_combine',dict(target_body_id=b,tool_body_ids=marks,operation='cut',keep_tools=True))
        for i in [b]+marks:
            rgb=(48,60,73) if i==b else (255,253,238)
            a.call('set_body_appearance',dict(body_id=i,color=dict(zip('rgba',(*rgb,255))),material_name='PETG',
                brand='Trial',color_name='Dark' if i==b else 'White',filament_type='PETG',filament_id=None,diameter_mm=1.75,density_g_cm3=None))
        view(c,'Coupon',[b]+marks,[112,-20,78],[111,109,78])
        c.call('recall_named_view',dict(name='Coupon'))
        c.call('project_set_visibility',dict(hidden_body_ids=[],hidden_sketch_names=['Test sector','Light stripe'],hidden_datum_plane_ids=[]))
        model=path/'Trial.limo'
        doc=json.loads(a.save(model))
        r.update(model=ref(model),features=len(doc['document']['history']['features']))
        c.call('cad_new_project',{})
        replay(c,model)
        assert len(a.bodies())==4
        for key,ids in [('body',[b]),('marks',marks)]:
            _,out=find_base64(a.call('solid_export_stl',dict(body_ids=ids,scope='definition',linear_deflection=.03,angular_deflection=.15)))
            raw=compact_native_stl(out)[0]
            info=mesh_review(raw)
            print(key,info['connected_components'])
            assert info['connected_components']==len(ids) and not info['boundary_edge_count'] and not info['nonmanifold_edge_count']
            p=path/(key+'.stl')
            p.write_bytes(raw)
            r['meshes'][key]=dict(file=ref(p),checks=info)
        save(path/'wheel.json',r)
if __name__=='__main__':
    assert __debug__
    sample(HERE/'coupon')


