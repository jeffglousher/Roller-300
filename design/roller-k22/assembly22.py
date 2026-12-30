"""K22 carrier and both drives, bench and charging arrangements kept separate."""
from carrier22 import *
def run():
    f=D/'review'
    f.mkdir()
    dest=f/'Roller-300-K22.limo'
    assert runtime_receipt()==K['runtime']
    src=files()
    doc=native(BASE['model'])
    old=native(K['model'])
    assert doc['views']==old['views'][:29]
    for k,i in [('frame',31),('frame-coupon',34)]:
        feature=old['body_features'][i-1]
        assert feature['body_id']==i and base64.b64decode(feature['data_base64'])==read(src[k])
        doc['body_features'][i-1]=feature
    assert doc['body_features']==old['body_features'][:51]
    add={k:i for i,k in enumerate([k for k in src if k not in BASE['files']],52)}
    n=51+len(add)
    def group(*keys):return {add[k]for k in keys}
    dock=group('base','back','stop-L','stop-R')
    gate=group('gate','gate-left','gate-right')
    tray=group('carrier')
    ties=group('band-96','band-54')
    pack=group('pack')
    plug=group('boot')
    posts={add[k]for k in add if k.startswith('post')}
    standard=tray|posts|pack|ties|plug
    bench=tray|ties|gate|pack
    drive=set(doc['views'][0]['visible_body_ids'])
    compact=drive-set(range(17,31))
    r=dict(runtime=K['runtime'],prior=K['model'],files=src,script=ref(Path(__file__)),
           inputs=[ref(K21/'review/views.json'),ref(K21/'guard/build.json'),ref(D/'carrier/build.json'),ref(D/'bands/build.json')],
           features=n,added=add,installed=sorted(drive|standard),docked=sorted(drive|standard|dock),
           bench=sorted(drive|bench|posts),**{k:K[k]for k in ('left','right','singles')})
    with NativeCadClient(timeout_seconds=240)as c:
        resp=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not resp['scene']['errors'] and len(resp['document']['features'])==51
        a=Maker(c)
        a.ids=set(range(1,52))
        for k,i in add.items():
            assert a.import_ref(k,ROOT/src[k]['path'])==i
            rgb={'pack':(246,166,51),'carrier':(47,155,163),'gate':(212,81,69),'boot':(148,96,204),
                 'base':(51,66,82),'back':(91,110,137),'stop-L':(57,198,155),'stop-R':(57,198,155)}.get(k,(44,54,70)if k.startswith('band')else(191,198,206))
            mat='PETG'if k in ('carrier','gate')else'REFERENCE'
            a.call('set_body_appearance',dict(body_id=i,color=dict(zip('rgba',(*rgb,255))),color_name=k,material_name=mat,filament_type=mat,brand='Roller',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        def put(name,ids,pos,at,offsets=None):view(c,name,sorted(ids),pos,at,offsets)
        put('30 Battery and drive',compact|standard,[-279,365,267],[-30,0,90])
        put('31 Charging face',drive|standard,[-515,230,221],[-8,0,117])
        put('32 Rear extraction',compact|tray|pack|posts,[-342,502,291],[-120,0,97],{add['pack']:[-170,0,0]})
        put('33 Wall at level',compact|standard|dock,[-55,505,94],[-55,0,94])
        put('34 Lower fixings',standard|{31},[-203,270,-267],[-30,0,73])
        put('35 Removal order',tray|pack|posts|{31},[212,346,202],[-36,0,91],{add['pack']:[-94,0,0]})
        put('36 Carrier alone',tray,[-306,196,215],[-60,0,50])
        put('37 Flat bed and posts',{31}|tray|posts,[211,276,-163],[0,0,76],{31:[0,0,45]})
        put('38 Plug access',standard|{1,2,31,32,33},[315,-147,91],[0,0,86])
        put('39 Inert dummy and bench gate',bench,[-306,196,215],[-60,0,50])
        put('40 Straps from below',bench,[-171,-163,-290],[-60,0,50])
        put('41 Battery only moves',tray|pack,[-230,340,238],[-130,0,56],{add['pack']:[-170,0,0]})
        put('42 Release from above',compact|bench|posts,[-327,108,405],[-25,0,75])
        c.call('recall_named_view',dict(name='36 Carrier alone'))
        written=json.loads(a.save(dest))
        assert written['views'][:29]==doc['views'] and len(written['views'])==42
        assert written['body_features'][:51]==doc['body_features']
        for k,i in add.items():assert base64.b64decode(written['body_features'][i-1]['data_base64'])==read(src[k])
        assert len(written['document']['history']['features'])==n
        assert c.call('cad_interface',dict(action='summary'))['scene_errors']==0
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==n and all(v['triangle_count'] for v in poses.values())
        assert all(poses[str(i)]==K['poses'][str(i)]for i in range(1,52))
        r.update(model=ref(dest),poses=poses,views=[v['name']for v in written['views']])
        save(f/'views.json',r)
    print(n,'features',len(r['views']),'views',flush=True)
def capture():
    f=D/'review'
    show(f/'Roller-300-K22.limo',f,[(35,'carrier'),(38,'bench'),(31,'pull'),(39,'bottom'),(41,'access'),(29,'installed')])
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--capture']:capture()
    else:run()
