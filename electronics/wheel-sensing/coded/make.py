"""One axial reader. Build only isolated, new Limo projects from the K23 wheel."""
from pathlib import Path
import sys, json, math
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'recessed'))
from track import (arc, SUPPORT, WHITE, Maker, NativeCadClient, K23, ROOT, ref,
                   read, load, save, view, replay, find_base64, mesh_review,
                   compact_native_stl, runtime_receipt)
sys.path.insert(0,str(K23))
import plate23
pattern=D/'pattern.txt'
widths=[(4.5,7.,11.)[int(i)] for i in pattern.read_text().strip()]
assert len(widths)==48 and sum(widths)==360 and sum(widths[::2])==180

def build(name):
    assert __debug__ and name in ('wheel','coupon')
    folder=D/name
    folder.mkdir()
    full=name=='wheel'
    wheel=plate23.items()['wheel']
    sizes=widths if full else widths[:8]
    r=dict(code=ref(Path(__file__).resolve()),base=ref(D.parent/'recessed/track.py'),
           pattern=ref(pattern),angles_deg=sizes,runtime=runtime_receipt(),release=False)
    if full:
        read(wheel['step'])
        read(wheel['stl'])
        r.update(wheel=wheel['step'],shape=wheel['stl'])
    with NativeCadClient(timeout_seconds=220) as c:
        a=Maker(c)
        if full:
            main=a.import_ref('K23 wheel',ROOT/wheel['step']['path'])
            web=arc(a,'Recessed encoder rib',SUPPORT,360)
            a.combine(main,web,'join')
        else:
            main=arc(a,'Witness for first eight sectors',SUPPORT,sum(sizes))
        assert a.ids=={main}
        seeds={}
        marks=[]
        for i in range(0,len(sizes),2):
            alpha=math.radians(sum(sizes[:i]))
            w=sizes[i]
            if w in seeds:
                seed,start=seeds[w]
                mark=a.pattern(seed,alpha-start)
            else:
                mark=arc(a,'Light '+str(int(w*10))+' tenths deg',WHITE,w)
                if alpha:
                    a.call('solid_move_copy',dict(body_ids=[mark],copy=False,
                           translation=dict(x=0,y=0,z=0),rotation=[0,math.sin(alpha/2),0,math.cos(alpha/2)],
                           pivot=dict(x=0,y=0,z=123)))
                seeds[w]=(mark,alpha)
            marks.append(mark)
        a.call('solid_combine',dict(target_body_id=main,tool_body_ids=marks,operation='cut',keep_tools=True))
        print(name,'partitioned',len(marks),flush=True)
        assert {b['id']for b in a.bodies()}=={main,*marks}
        for b in [main]+marks:
            rgb=(48,60,73) if b==main else (255,253,238)
            a.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                material_name='PETG',brand='Trial',color_name='Dark' if b==main else 'White',
                filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        r['materials']={'body':[main],'marks':marks}
        if full:
            view(c,'Inboard',[main]+marks,[118,-326,254],[0,127.5,123])
            view(c,'Coded ring',[main]+marks,[0,-326,123],[0,127.5,123])
        else:
            view(c,'Witness',[main]+marks,[103,-27,96],[79,128,84])
        c.call('recall_named_view',dict(name='Coded ring' if full else 'Witness'))
        c.call('project_set_visibility',dict(hidden_body_ids=[],
            hidden_sketch_names=[s['name'] for s in json.loads(c.call('cad_project_model',{})['value'])['sketches']],
            hidden_datum_plane_ids=[]))
        model=folder/('Track.limo' if full else 'Trial.limo')
        doc=json.loads(a.save(model))
        r['model']=ref(model)
        r['features']=len(doc['document']['history']['features'])
        c.call('cad_new_project',{})
        replay(c,model)
        assert len(a.bodies())==len(marks)+1
        print('replay',r['features'],flush=True)
        r['meshes']={}
        for label,ids in r['materials'].items():
            _,native=find_base64(a.call('solid_export_stl',dict(body_ids=ids,scope='definition',
                                                   linear_deflection=.03,angular_deflection=.15)))
            stl=compact_native_stl(native)[0]
            info=mesh_review(stl)
            print(label,info['connected_components'],flush=True)
            assert info['connected_components']==len(ids) and not info['boundary_edge_count'] and not info['nonmanifold_edge_count']
            p=folder/(label+'.stl')
            p.write_bytes(stl)
            r['meshes'][label]=dict(file=ref(p),checks=info)
        save(folder/'wheel.json',r)
    if full:read(wheel['step'])

if __name__=='__main__':
    for name in sys.argv[1:]:build(name)
