"""Assemble in a derived native document. Keep the nine incoming review views intact."""
from check import catalog
from common import *

COLORS={'spine':(35,57,80),'bridge':(255,162,46),'servo':(49,62,77),'donor':(245,119,51),
        'carrier':(41,144,148),'receiver':(255,182,49),'hub':(33,76,112),
        'wheel':(32,147,155),'rim-ring':(254,174,57),'tread':(42,55,70),
        'inner':(213,107,52),'outer':(145,199,208),'cap':(105,191,185)}
def decorate(c,key,k):
    key=key.split('.')[0]
    rgb=COLORS.get(key,(176,186,198))
    kind='REFERENCE' if key not in COLORS or key=='servo' else 'TPU' if key=='tread' else 'PETG'
    c.call('set_body_appearance',dict(body_id=k,color=dict(zip('rgba',(*rgb,255))),material_name=kind,
       brand='Review',color_name='Modular',filament_type=kind,filament_id=None,density_g_cm3=None,diameter_mm=1.75))

def main(folder):
    folder.mkdir()
    data=catalog()
    r=dict(status='working',runtime=runtime_receipt(),sources=sources(),source=ref(CUP),inputs=data,
           script=ref(Path(__file__)),release=False)
    def checkpoint():save(folder/'assembly.json',r)
    checkpoint()
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            original=replay(c,CUP)
            a=Maker(c)
            a.ids={b['id']for b in a.bodies()}
            def add(name):
                read(data[name])
                return a.import_ref('Modular '+name,ROOT/data[name]['path'])
            def copy(k,delta=[0,0,0],quat=[0,0,0,1]):
                c.call('solid_move_copy',dict(body_ids=[k],copy=True,translation=dict(zip('xyz',delta)),
                       rotation=quat,pivot=dict(x=0,y=0,z=123)))
                return a.added()
            spine=add('spine')
            # New view subjects get their own appearance to preserve the old review.
            left={k:add(k)for k in ['servo','donor','bridge','receiver','carrier','cap','bearing1','bearing2',
                                                  'inner','outer','hub','axle','tread','rim-ring']}
            for k,n in [('lug',6),('trim',6),('capbolt',3)]:
                body=add(k)
                for j in range(n):
                    left[k+'.'+str(j)]=a.pattern(body,j*math.tau/n) if j else body
            for k,translations in [('ear',[(0,0,0),(10,0,0),(0,0,-49),(10,0,-49)]),
                                   ('hold',[(0,0,0),(-28,0,0),(0,61,0),(-28,61,0)])]:
                body=add(k)
                for j,delta in enumerate(translations):
                    left[k+'.'+str(j)]=copy(body,delta) if j else body
            print('First module',len(left),flush=True)
            right={k:copy(v,quat=[0,0,1,0]) if k!='servo' else add('opposite') for k,v in left.items()}
            decorate(c,'spine',spine)
            for m in (left,right):
                for key,k in m.items():decorate(c,key,k)
            print('Adding matched wheels',flush=True)
            left['wheel']=add('wheel')
            right['wheel']=copy(left['wheel'],quat=[0,0,1,0])
            for m in (left,right):decorate(c,'wheel',m['wheel'])
            r.update(left=left,right=right,spine=spine)
            checkpoint()
            print('Named views',flush=True)
            def subset(m,labels):
                return [b for key,b in m.items() if key.split('.')[0] in labels.split()]
            def minus(m,labels):return [k for k in m.values() if k not in subset(m,labels)]
            allids=[spine,*left.values(),*right.values()]
            bare='tread rim-ring trim wheel lug'
            links='servo bridge donor ear'
            motor=subset(left,links)
            cart=[v for k,v in left.items()if k.split('.')[0] not in (links+' hold').split()]
            view(c,'10 Modular drive - both sides',allids,[425,320,323],[0,0,123])
            view(c,'11 Chassis and independent drives',[spine]+minus(left,bare)+minus(right,bare),[290,170,242],[0,0,108])
            view(c,'12 Wheel off - fasteners and shoulder',[spine]+minus(left,bare),[181,209,223],[0,74,114])
            view(c,'13 Service - wheel and carrier out 64 mm',[v for v in allids if v not in [left['hold.2'],left['hold.3']]], [480,201,313],[0,36,115],
                 {k:[0,64,0] for k in cart})
            view(c,'14 Service - motor out 110 mm',[spine]+motor+minus(right,bare),[292,159,239],[0,22,111],
                 {k:[0,110,0] for k in motor})
            order={'receiver':-85,'cap':-63,'bearing1':-45,'inner':-33,'outer':-33,'bearing2':-18,
                   'hub':41,'axle':118,'capbolt':72}
            view(c,'15 Cartridge loading order',subset(left,'carrier '+' '.join(order)),[295,253,231],[0,110,113],
                 {v:[0,order[k.split('.')[0]],0]for k,v in left.items()if k.split('.')[0] in order})
            view(c,'16 Wheel trim and tread',subset(left,bare+' hub'),[365,545,352],[0,205,123],
                 {v:[0,{'wheel':37,'tread':87,'rim-ring':123,'trim':147,'lug':65}.get(k.split('.')[0],0),0] for k,v in left.items() if v in subset(left,bare)})
            view(c,'17 Underside restraints',[spine]+minus(left,bare)+minus(right,bare),[260,124,-90],[0,0,92])
            view(c,'18 Motor module',motor,[106,126,163],[0,31,107])
            c.call('recall_named_view',dict(name='10 Modular drive - both sides'))
            c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-set(allids)),hidden_sketch_names=[s['name']for s in original['sketches']],hidden_datum_plane_ids=[]))
            model=folder/'Roller-300-M2.limo'
            d=json.loads(a.save(model))
            assert d['views'][:9]==original['views'] and len(d['views'])==18
            r.update(model=ref(model),features=len(d['document']['history']['features']),views=[v['name'] for v in d['views']])
            checkpoint()
            c.call('cad_new_project',{})
            replay(c,model)
            poses={v['id']:v for v in a.bodies() if v['id'] in allids}
            assert len(poses)==len(allids) and all(v['triangle_count'] for v in poses.values())
            r['poses']=poses
            r['width']=max(v['bbox_max'][1]for v in poses.values())-min(v['bbox_min'][1]for v in poses.values())
            print(r['width'],r['features'],flush=True)
        assert sources()==r['sources'] and ref(CUP)==r['source'] and runtime_receipt()==r['runtime']
        for v in data.values():read(v)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:1000])
        raise
    finally:checkpoint()

if __name__=='__main__':main(HERE/sys.argv[1])
