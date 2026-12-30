"""Production mechanical package with reference bodies for pack, straps and wall dock."""
from fixtures21 import *
import copy
def builds():
    return [D/k/'build.json' for k in ('core','lower','fixtures')]
def selected21():
    return BASE['files']|{k:v['step']for p in builds()for k,v in load(p)['parts'].items()}
def run():
    f=D/'review'
    f.mkdir()
    dest=f/'Roller-300-K21.limo'
    assert runtime_receipt()==BASE['runtime'] and all(load(p)['status']=='replayed'for p in builds())
    files=selected21()
    doc=native(BASE['model'])
    def data(k):return base64.b64encode(read(files[k])).decode()
    for k,i in [('frame',31),('frame-coupon',34)]:
        feature=doc['body_features'][i-1]
        assert feature['body_id']==i and base64.b64decode(feature['data_base64'])==read(BASE['files'][k])
        feature.update(file_name='K21 '+k+'.step',data_base64=data(k))
    adds={k:i for i,k in enumerate([k for k in files if k not in BASE['files']],52)}
    n=51+len(adds)
    dock={adds[k]for k in ('base','back','stop-L','stop-R')}
    move={adds[k]for k in ('shoe','pack','band-96','band-54')}
    clamps={adds[k]for k in adds if k.startswith('shoe-fix')}
    charge=adds['boot']
    battery=set(adds.values())-dock
    drive=set(doc['views'][0]['visible_body_ids'])
    compact=drive-set(range(17,31))
    r=dict(runtime=BASE['runtime'],prior=BASE['model'],files=files,script=ref(Path(__file__)),
           inputs=[ref(p)for p in builds()],features=n,added=adds,installed=sorted(drive|battery),
           docked=sorted(drive|battery|dock),**{k:BASE[k]for k in ('left','right','singles')})
    with NativeCadClient(timeout_seconds=240)as c:
        resp=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not resp['scene']['errors'] and len(resp['document']['features'])==51
        a=Maker(c)
        a.ids=set(range(1,52))
        for k,i in adds.items():
            assert a.import_ref(k,ROOT/files[k]['path'])==i
            rgb={'pack':(246,166,51),'cradle':(47,155,163),'shoe':(48,101,181),'boot':(148,96,204),
                 'base':(51,66,82),'back':(91,110,137),'stop-L':(57,198,155),'stop-R':(57,198,155)}.get(k,(44,54,70)if k.startswith('band')else(191,198,206))
            mat='PETG'if k in ('shoe','cradle')else'REFERENCE'
            a.call('set_body_appearance',dict(body_id=i,color=dict(zip('rgba',(*rgb,255))),color_name=k,material_name=mat,filament_type=mat,brand='Roller',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        def add(name,ids,pos,at,offsets=None):view(c,name,sorted(ids),pos,at,offsets)
        add('30 Battery and drive',compact|battery,[-279,365,267],[-30,0,90])
        add('31 Charging face',drive|battery,[-515,230,221],[-8,0,117])
        add('32 Rear extraction',(compact|battery)-clamps-{charge},[-342,502,291],[-120,0,97],{i:[-170,0,0]for i in move})
        add('33 Wall at level',compact|battery|dock,[-55,505,94],[-55,0,94])
        add('34 Lower fixings',battery|{31},[-203,270,-267],[-30,0,73])
        add('35 Removal order',battery-{charge}-clamps|{31},[212,346,202],[-36,0,91],
            {31:[0,0,85],**{i:[0,0,40]for i in move}})
        add('36 Tray out',move|clamps,[-202,251,202],[-58,0,60])
        add('37 Flat bed and posts',{31,adds['cradle']}|{adds[k]for k in adds if k.startswith('post')},[211,276,-163],[0,0,76],{31:[0,0,45]})
        add('38 Plug access',battery|{1,2,31,32,33},[315,-147,91],[0,0,86])
        c.call('recall_named_view',dict(name='30 Battery and drive'))
        written=json.loads(a.save(dest))
        assert written['views'][:29]==doc['views'] and len(written['views'])==38
        assert written['body_features'][:51]==doc['body_features']
        for k,i in adds.items():assert written['body_features'][i-1]['data_base64']==data(k)
        assert len(written['document']['history']['features'])==n
        assert c.call('cad_interface',dict(action='summary'))['scene_errors']==0
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==n and all(v['triangle_count'] for v in poses.values())
        assert all(poses[k]==v for k,v in BASE['poses'].items()if int(k)not in (31,34))
        r.update(model=ref(dest),poses=poses,views=[v['name']for v in written['views']])
        save(f/'views.json',r)
    print(n,'features',len(r['views']),'views',flush=True)
def capture():
    f=D/'review'
    show(f/'Roller-300-K21.limo',f,[(29,'installed'),(30,'wheel'),(31,'extract'),(32,'dock'),(33,'below'),(37,'plug')])
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--capture']:capture()
    else:run()
