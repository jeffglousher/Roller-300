"""Assembly and checks for the optional positive dummy gate. No dock in this setup."""
from guard21 import *
import plate21
def parts():
    return load(D/'guard/build.json')['parts']
def gateplate(build=False):
    parent=plate21.items
    plate21.items=lambda:parent()|parts()
    plate21.JOBS['gate']=[('gate',128,128)]
    plate21.run('gate',build)
def run():
    dest=D/'gate-check.json'
    assert not dest.exists() and runtime_receipt()==BASE['runtime']
    folder=D/'bench'
    folder.mkdir()
    r=dict(runtime=BASE['runtime'],files=selected21()|{k:m['step']for k,m in parts().items()},groups=[],
           source=ref(Path(__file__)),references=[ref(D/'guard/build.json'),ref(D/'slide.json'),ref(D/'hardware.json')],status='started')
    try:
        with NativeCadClient(timeout_seconds=230)as c:
            g=Proof(c,r,'Lift gate off before shoe removal. Station must be absent.',
              'gate gate-left gate-right pack cradle shoe base band-96 band-54')
            a=g.a
            g.clear('gate/pack gate/shoe gate/cradle gate/band-96 gate/band-54')
            for k in ('gate-left','gate-right'):
                for m in ('gate','pack','cradle','shoe'):g.check(k+'/'+m,k,m)
            g.check('dock excluded','gate','base',False,ctrl=True)
            for offset in (.79,.81):
                g.check('rear travel '+str(offset),g.transform('pack',x=-offset),'gate',offset<.8,ctrl=True)
            # Every section rises vertically after both screws are out. Bodies forward
            # of X-104, outside Y +/-41 or below the base plane cannot obstruct.
            v=a.box('Gate lift back',[-135,-41,37.2],[6.2,82,240])
            for s in (-1,1):
                a.combine(v,a.box('Side '+str(s),[-130,29 if s>0 else -41,37.2],[26,12,240]))
            g.positive('vertical',v)
            g.check('gate contained','gate',v,op='cut')
            for k in 'pack shoe cradle band-96 band-54'.split():g.check('lift '+k,v,k)
            for s in (-1,1):
                u=cylinder_z(a,'Key '+str(s),9,45.2,240,0,0)
                a.move(u,[-111,s*35.5,0])
                a.combine(u,cylinder_z(a,'Stem '+str(s),4,26,55,-111,s*35.5))
                g.check('key '+str(s),u,'gate')
            g.preserved()
            read(r['files']['frame'])
            a=Maker(c)
            c.call('cad_new_project',{})
            ids={}
            def add(k,col):
                i=a.import_ref(k,ROOT/r['files'][k]['path'])
                ids[k]=i
                a.call('set_body_appearance',dict(body_id=i,color=dict(zip('rgba',(*col,255))),color_name=k,
                   material_name='Reference',brand='Trial',filament_type='Review',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            for k,col in [('cradle',(47,155,163)),('shoe',(48,101,181)),('pack',(246,166,51)),('gate',(212,81,69)),
                          ('band-96',(44,54,70)),('band-54',(44,54,70))]:add(k,col)
            for k in ('gate-left','gate-right','shoe-fix2','shoe-fix3'):add(k,(191,198,206))
            view(c,'01 Dummy only',ids.values(),[-306,196,215],[-60,0,50])
            view(c,'02 Remove both rear screws',ids.values(),[-306,196,215],[-60,0,65],
                 {ids['gate']:[0,0,45],ids['gate-left']:[0,0,79],ids['gate-right']:[0,0,79]})
            c.call('recall_named_view',dict(name='01 Dummy only'))
            path=folder/'K21-bench.limo'
            d=json.loads(a.save(path))
            c.call('cad_new_project',{})
            replay(c,path)
            assert len(a.bodies())==len(ids)
            save(folder/'views.json',dict(ids=ids,features=len(d['document']['history']['features']),model=ref(path),source=r['source']))
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings' if r['findings']else'completed'
        print(r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:400]
        raise
    finally:save(dest,r)
    show(path,folder,[(0,'gate')])
if __name__=='__main__':
    assert __debug__
    gateplate(sys.argv[1:]==['--build'])
    if sys.argv[1:]==['--build']:run()
