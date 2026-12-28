"""Isolated 6007 review experiment. Never writes the bench or electronics files."""
import math
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from screen import (sources, ROOT, HERE, MODEL, DONORS, CACHE, sha, runtime_receipt, Audit,
                    NativeCadClient, Layout, import_part)
from native_cad_client import find_base64
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
import orientation_review as slicer


def run(folder):
    folder.mkdir()
    r=dict(inputs=sources(),runtime=runtime_receipt(),script=sha(Path(__file__).read_bytes()),
           status='working',physical_release=False,authorization='review geometry only',
           native_boolean_ledger=[],controls=[],exports={},checks={},slices=[])
    def save():
        data=json.dumps(r,indent=1)
        assert len(data)<1024**2
        (folder/'trial.json').write_text(data+'\n',encoding='utf8')
    def ref(f):
        return dict(file=f.name,sha256=sha(f.read_bytes()),size=f.stat().st_size)
    save()
    try:
        with NativeCadClient(timeout_seconds=120) as c:
            with zipfile.ZipFile(MODEL) as z:
                raw=z.read('model.json').decode()
            source=json.loads(raw)
            replay=c.call('cad_load_project_model',{'model_json':raw})
            assert len(replay['document']['features'])==221 and not replay['scene']['errors']
            a=Layout(c)
            q=Audit(c,r)
            before=q.metrics()
            def sync():
                q.metrics()
                a.ids=set(q.ids)
            def check(label,x,y,op='intersect',expected=None):
                sync()
                assert label not in r['checks']
                row=q.boolean(x,y,op,label)
                if expected is not None:
                    assert row['empty_native_topology']==expected,label
                    r['controls'].append(row['id'])
                r['checks'][label]=row['id']
                print('empty' if row['empty_native_topology'] else 'SOLID',label,flush=True)
                save()
                return row['scratch_body_id']
            def control(name,x):
                return check('control '+name,x,x,expected=False)
            def copy(b,shift=0,mirror=False):
                sync()
                k=q.copy(b,mirror=mirror)
                if shift:
                    a.move(k,[0,shift,0])
                sync()
                return k
            def view(name,bodies,eye,target,offsets=None):
                args={'name':name,'visible_body_ids':bodies,
                      'camera':dict(position=eye,target=target,up=[0,0,1])}
                if offsets:
                    args['part_offsets']=[dict(body_id=k,translation=[0,v,0])for k,v in offsets.items()]
                c.call('upsert_named_view',args)
            def export(body,name,pose):
                _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[body],'scope':'definition',
                                                            'linear_deflection':.03,'angular_deflection':.15}))
                stl=compact_native_stl(stl)[0]
                m=mesh_review(stl)
                assert m['connected_components']==1 and not m['boundary_edge_count'] and not m['nonmanifold_edge_count'],m
                _,step=find_base64(c.call('solid_export_step',{'body_ids':[body]}))
                st,sp=folder/(name+'.stl'),folder/(name+'.step')
                st.write_bytes(stl)
                sp.write_bytes(step)
                r['exports'][name]=dict(stl=ref(st),step=ref(sp),orientation=pose,mesh=m)
                save()
            # These IDs belong only to this hash-locked document. Verify actual saved view bindings.
            assert source['views'][0]['visible_body_ids']==[1,3,10,33,34,35,36,37,38,39,52]
            assert source['views'][1]['visible_body_ids']==[1,10,52] and 53 in before
            sync()
            barrel=a.ring('One-ended 6007 cup',80,62.2,89,124.3)
            a.combine(barrel,a.ring('Integrated lip 3 mm',80,55.5,124.3,127.3))
            for i,t in enumerate((math.pi/3,math.pi,5*math.pi/3)):
                x,z=35.8*math.cos(t),123-35.8*math.sin(t)
                a.bore(barrel,'Through tie '+str(i),3.6,88.9,127.4,x,z)
                tool=a.cone('Recessed tie '+str(i),125.75,129.3,3.6,10.7)
                a.move(tool,[x,0,z-123])
                a.combine(barrel,tool,'cut')
            inner=a.ring('Inner spacer 7',41,35.3,103,110)
            outer=a.ring('Outer spacer 7',62,55.5,103,110)
            b2=copy(39,-4)
            hub=copy(3)
            a.combine(hub,a.ring('Longer inner-ring land',41,8,124,128.15))
            a.combine(hub,a.box('Open clearance under male hex',[-18,75,105],[36,3,36]),'cut')
            # Preserve legacy views, cap, receiver, both case references, bearing and adapter.
            hardware=[]
            for i in range(6):
                t=math.pi*i/3
                x,z=37*math.cos(t),123-37*math.sin(t)
                stem=a.ring('Wheel screw nominal '+str(i+1),4,0,129.3,145.3,(x,z))
                a.combine(stem,a.ring('Wheel button head '+str(i+1),7.6,0,145.3,147.5,(x,z)))
                hardware.append(stem)
            wheelset=[10,34,38,inner,outer,b2,barrel,hub]+hardware
            view('05 Existing interference - wheel screws and cap',[35]+hardware,[104,199,178],[0,131,123])
            view('06 Review only - single entry cup',[52,1]+wheelset,[154,276,250],[0,93,123])
            view('07 Review only - bearing loading order',wheelset,[155,233,214],[0,97,123],
                 {10:-115,34:-75,38:-55,inner:-40,outer:-40,b2:-22,barrel:6,hub:40,
                  **{k:75 for k in hardware}})
            view('08 Review only - pull one side outward',[53,52,1]+wheelset,[190,162,241],[0,83,123],
                 {k:64 for k in wheelset})
            view('09 Axial gap - cup and rotating wheel screws',[barrel]+hardware,[123,139,153],[0,121,123])
            c.call('recall_named_view',{'name':'07 Review only - bearing loading order'})
            model=folder/'Roller-300-mechanical-review.limo'
            doc=json.loads(a.save(model))
            assert doc['views'][:4]==source['views'] and len(doc['views'])==9
            r['model']=ref(model)|dict(features=len(doc['document']['history']['features']),
                                      views=[v['name'] for v in doc['views']],source_views_preserved=True)
            save()
            for b,name,orient in [(barrel,'one-ended-cup','outboard down'),(inner,'short-inner','inboard down'),
                                  (outer,'short-outer','inboard down'),(hub,'extended-land-hub','outboard down')]:
                export(b,name,orient)
            print('Saved trial native file and export meshes',flush=True)
            for name,b in [('cup',barrel),('hub',hub),('bearing',b2),('inboard',38),('spacer',inner),
                           ('outer',outer),('receiver',10),('front',34),('adapter',1)]:
                control(name,b)
            check('separate opposite cases',52,53,expected=True)
            for label,u,v in [('cup vs hub',barrel,hub),('cup vs inner',barrel,inner),('cup vs outer',barrel,outer),
                              ('cup vs front',barrel,34),('cup vs bearing 1',barrel,38),('cup vs bearing 2',barrel,b2),
                              ('hub vs bearing 1',hub,38),('hub vs bearing 2',hub,b2),('hub vs spacer',hub,inner),
                              ('hub vs receiver',hub,10),('inner vs outer',inner,outer),('bearing 1 vs outer',38,outer),
                              ('bearing 2 vs outer',b2,outer),('bearing 1 vs inner',38,inner),('bearing 2 vs inner',b2,inner)]:
                check(label,u,v)
            sync()
            tips=a.ring('Rotating shank full sweep R35 to R39',78,70,128.7,145.3)
            control('rotating shank',tips)
            check('old cap vs screw ring',35,tips,expected=False)
            check('new cup vs screw ring',barrel,tips)
            for dy in (-1,-1.5):
                check('new cup vs screw ring axial change '+str(dy),barrel,copy(tips,dy))
            check('hub 0.2 deeper vs receiver',copy(hub,-.2),10)
            sync()
            seats=a.ring('Continuous 62 bearing from inboard with cap absent',62,35,65,124)
            control('bearing entry',seats)
            check('cup vs through bearing and outer spacer insertion envelope',barrel,seats)
            for role,b in [('inboard bearing',38),('outboard bearing',b2),('outer spacer',outer),('inner spacer',inner)]:
                check(role+' inside entry ring',b,seats,'cut')
            sync()
            head=a.cone('Flush head at 60',125.79,127.19,3,5.8)
            a.move(head,[17.9,0,-35.8*math.sqrt(3)/2])
            control('flush M3',head)
            check('cup vs sample head',barrel,head)
            check('rotating screw sweep vs head',tips,head)
            sync()
            wheel=import_part(q,'wheel-core')
            control('wheel',wheel)
            check('wheel vs longer hub',wheel,hub)
            check('wheel vs new cup',wheel,barrel)
            for i,b in enumerate(hardware):
                check('wheel screw '+str(i+1)+' vs wheel',b,wheel)
                check('wheel screw '+str(i+1)+' vs hub',b,hub)
            after=q.metrics()
            assert all(after[k]==v for k,v in before.items())
            r['source_metrics_unchanged']=True
            r['imports']=q.imports
            c.call('cad_new_project',{})
            with zipfile.ZipFile(model) as z:
                saved=z.read('model.json').decode()
            replay=c.call('cad_load_project_model',{'model_json':saved})
            again=json.loads(c.call('cad_project_model',{})['value'])
            assert not replay['scene']['errors'] and len(replay['document']['features'])==r['model']['features']
            assert again['views']==doc['views']
            r['trial_replay']=dict(errors=0,views_identical=True,features=r['model']['features'])
            save()
        assert r['inputs']==sources() and r['runtime']==runtime_receipt()
        r.update(sources_preserved=True,status='review geometry recorded')
        save()
        r['slicer']={n:sha((slicer.INSTALL/n).read_bytes()) for n in ('bambu-studio.exe','BambuStudio.dll')}
        slicer.WORK=folder
        for name,row in r['exports'].items():
            data=(folder/row['stl']['file']).read_bytes()
            assert sha(data)==row['stl']['sha256']
            with tempfile.TemporaryDirectory(prefix='plate-',dir=folder) as tmp:
                out=slicer.slice_one(name,data,row['orientation'],Path(tmp),all_wall=True)
                r['slices'].append(out)
                print(name,out['status'],out.get('toolpaths',{}).get('flagged_layers'),flush=True)
                save()
        r['status']='review recorded, assembly held'
    except BaseException as exc:
        r.update(status='incomplete',error=repr(exc)[:1400])
        raise
    finally:
        save()


if __name__=='__main__':
    assert __debug__ and Path(sys.argv[1]).name==sys.argv[1]
    run(HERE/sys.argv[1])

