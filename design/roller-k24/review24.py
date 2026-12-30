"""K24 review of both installed wheel center coupons in the shared K21 frame."""
import plate24
from review23 import *
K23=D
D=plate24.D
F=D/'review'
dest=F/'Roller-300-K24.limo'
source=K23/'review/views.json'
old=load(source)
active=sorted((set(two)-set(range(17,31)))|{35,52})
lids={32,33}
fix=set(range(36,48))
def model_check(doc,prior):
    assert len(doc['views'])==40 and doc['views'][:36]==prior['views']
    assert doc['body_features'][:-1]==prior['body_features']
    assert doc['document']['history']['features'][:-1]==prior['document']['history']['features']
    assert doc['body_appearances'][:-1]==prior['body_appearances']
    assert doc['views'][36]['visible_body_ids']==active and len(active)==37
    flip=doc['body_features'][-1]
    assert len(doc['body_features'])==52 and flip['body_ids']==[35] and flip['result_body_ids']==[52]
    assert base64.b64decode(doc['body_features'][34]['data_base64'])==read(K['files']['wheel-center'])
    for k in ['type','copy','rotation','pivot','translation']:
        assert flip[k]==doc['body_features'][5][k]==doc['body_features'][50][k]
    assert doc['views'][39]['visible_body_ids']==[31]

def build():
    assert runtime_receipt()==old['runtime']==K['runtime']
    doc=native(old['model'])
    assert len(doc['views'])==36 and len(doc['body_features'])==51
    F.mkdir()
    with NativeCadClient(timeout_seconds=240)as c:
        out=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not out['scene']['errors'] and len(out['document']['features'])==51
        a=Maker(c)
        a.ids=set(range(1,52))
        c.call('solid_move_copy',dict(body_ids=[35],rotation=[0.,0.,1.,0.],copy=True,
              pivot=dict(x=0.,y=0.,z=123.),translation=dict(x=0.,y=0.,z=0.)))
        assert a.added()==52
        c.call('set_body_appearance',dict(body_id=52,color=dict(r=32,g=147,b=155,a=255),color_name='Center',
            material_name='PETG',filament_type='PETG',brand='Roller',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        primary='37 Twin coupon bench'
        view(c,primary,active,[-413,246,310],[0,0,116])
        view(c,'38 Both lids lifted',active,[-468,-210,346],[0,0,148],
             {i:[0,0,68 if i in lids else 104] for i in sorted(lids|fix)})
        view(c,'39 Bearings and drives',sorted(set(active)-lids-fix),[345,144,429],[0,0,116])
        view(c,'40 One production frame',[31],[-296,172,296],[0,0,110])
        c.call('recall_named_view',dict(name=primary))
        saved=json.loads(a.save(dest))
        model_check(saved,doc)
        assert c.call('cad_interface',dict(action='summary'))['scene_errors']==0
        p={str(v['id']):v for v in a.bodies()}
        assert p.pop('52') and p==old['poses']
        p={str(v['id']):v for v in a.bodies()}
        read(old['model'])
        save(F/'views.json',dict(model=ref(dest),script=ref(Path(__file__)),source=ref(source),
             runtime=K['runtime'],features=52,poses=p,views=[v['name']for v in saved['views']],active=active))
        print('Native',len(p),len(saved['views']),p['52'])
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--capture']:show(dest,F,[(36,'twin'),(37,'lifted'),(38,'open'),(39,'frame')])
    elif not sys.argv[1:]:build()
    else:raise ValueError(sys.argv[1:])
