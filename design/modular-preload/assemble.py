"""Keep the M3 review intact and append the M4 fit assembly and service views."""
from accepted import *

def assemble(folder):
    folder.mkdir()
    out=folder/'views.json'
    model=folder/'Roller-300-M4.limo'
    r=job(__file__)|dict(previous=ref(WORK/'M3/views.json'),first=ref(HERE/'M2/assembly.json'))
    old=json.loads(read(r['previous']))
    base=json.loads(read(r['first']))
    def update(k):return old['substitutions'].get(str(k),k)
    def kept(m):
        return {k:update(v)for k,v in base[m].items()if k.split('.')[0] not in 'wheel hub lug trim tread rim-ring carrier receiver'.split()}
    left,right=kept('left'),kept('right')
    spine=update(base['spine'])
    try:
        with NativeCadClient(timeout_seconds=280)as c:
            orig=replay(c,ROOT/r['m3']['path'])
            assert old['model']==r['m3'] and len(orig['views'])==28
            before=set(orig['views'][18]['visible_body_ids'])
            assert set(left.values())|set(right.values())|{spine} <= before
            a=Maker(c)
            a.ids={v['id']for v in a.bodies()}
            def add(key):
                v=r['files'][key]
                read(v)
                return a.import_ref('M4 '+key,ROOT/v['path'])
            def pair(key,b):
                left[key]=b
                c.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=0,y=0,z=0),
                       rotation=[0,0,1,0],pivot=dict(x=0,y=0,z=123)))
                right[key]=a.added()
                for k in [b,right[key]]:
                    if key in ('cushion','liner'):
                        rgb=(217,74,112)if key=='cushion' else (147,110,228)
                        c.call('set_body_appearance',dict(body_id=k,color=dict(zip('rgba',(*rgb,255))),
                            material_name='TPU contact envelope',brand='Review',color_name=key,
                            filament_type='TPU',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
                    else:decorate(c,key,k)
            for k in ['receiver','carrier','cushion','liner','tread','rim-ring']:
                pair(k,add(k+'_contact' if k in ('cushion','liner','tread')else k))
            pin=add('trim')
            for i in range(6):
                pair('trim.'+str(i),a.pattern(pin,i*math.pi/3)if i else pin)
            print('Wheel',flush=True)
            pair('wheel',add('wheel'))
            allids=[spine,*left.values(),*right.values()]
            assert len(set(allids))==len(allids)==67
            r.update(left=left,right=right,spine=spine)
            save(out,r)
            def select(m,keys,exclude=False):
                return [b for k,b in m.items()if (k.split('.')[0] in keys.split())!=exclude]
            def detail(label,order,eye,at):
                ids,offsets=[],{}
                for k,b in left.items():
                    key=k.split('.')[0]
                    if key in order:
                        ids.append(b)
                        if order[key]:offsets[b]=[0,order[key],0]
                view(c,label,ids,eye,at,offsets)
            home='29 M4 direct drive - assembled'
            view(c,home,allids,[425,320,323],[0,0,123])
            outside='tread rim-ring trim wheel axle'
            view(c,'30 M4 independent drives',[spine]+select(left,outside,True)+select(right,outside,True),[305,163,248],[0,0,110])
            detail('31 M4 coupling - two removable sleeves',
                dict(servo=-35,donor=-28,cushion=-13,receiver=0,liner=19),[96,-75,190],[0,44,123])
            detail('32 M4 bearing cartridge',dict(receiver=-91,liner=-73,cap=-60,bearing1=-44,
                    inner=-33,outer=-33,bearing2=-18,carrier=0,capbolt=72),[301,259,238],[0,87,120])
            detail('33 M4 integral wheel and keyed tread',dict(wheel=0,tread=61,**{'rim-ring':96},trim=127),
                    [358,510,342],[0,172,123])
            cart=select(left,'servo donor bridge ear hold',True)
            view(c,'34 M4 cartridge released 64 mm',[k for k in allids if k not in [left['hold.2'],left['hold.3']]],
                 [485,280,326],[0,31,120],{k:[0,64,0]for k in cart})
            motor=select(left,'servo donor bridge ear')
            view(c,'35 M4 motor released 110 mm',[spine]+motor+select(right,outside,True),
                 [260,170,255],[0,29,103],{k:[0,110,0]for k in motor})
            view(c,'36 M4 restraints',[spine]+select(left,outside,True)+select(right,outside,True),
                 [250,110,-100],[0,0,95])
            detail('37 M4 hub side',dict(wheel=0,liner=-18,receiver=-37,cushion=-52),
                 [230,-392,246],[0,105,123])
            detail('38 M4 input installed',dict(donor=0,cushion=0,receiver=0,liner=0,axle=0),[129,-45,211],[0,85,123])
            c.call('recall_named_view',dict(name=home))
            c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-set(allids)),hidden_sketch_names=[s['name']for s in orig['sketches']],hidden_datum_plane_ids=[]))
            doc=json.loads(a.save(model))
            assert doc['views'][:28]==orig['views'] and len(doc['views'])==38
            r.update(features=len(doc['document']['history']['features']),views=[v['name'] for v in doc['views']],model=ref(model))
            save(out,r)
            print('Replaying',r['features'],flush=True)
            c.call('cad_new_project',{})
            replay(c,model)
            poses={b['id']:b for b in a.bodies()if b['id'] in allids}
            assert len(poses)==67 and all(b['triangle_count']>0 for b in poses.values())
            r['poses']=poses
            r['width']=max(b['bbox_max'][1]for b in poses.values())-min(b['bbox_min'][1]for b in poses.values())
            assert abs(r['width']-296.6)<.001
        confirm(r)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(out,r)

if __name__=='__main__':
    folder=OUT/sys.argv[1]
    if not folder.exists():assemble(folder)
    assert load(folder/'views.json')['status']=='replayed'
    show(folder/'Roller-300-M4.limo',folder,[(28,'assembly'),(30,'sleeves'),(36,'wheel'),(33,'service')])
