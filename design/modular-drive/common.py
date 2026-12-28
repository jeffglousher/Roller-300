"""Roller modular study. All shape operations go through an owned installed Limo-CAD."""
from pathlib import Path
import json, sys, zipfile, math
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'work/mechanical-review-2026-12-27'))
from screen import (ROOT, Layout, NativeCadClient, Audit, sources, runtime_receipt, sha,
                    BASE, MODEL, PROOF, import_part, HERE as REVIEW)
from native_cad_client import find_base64
from design_organic_wheel import mesh_review, OUTLINE
from finish_organic_wheel_hardware import compact_native_stl
from refine_indoor_wheel import cylinder_z
from service import CUP, CUP_HASH
from native_review import STEPS
from slice_review import payload

def digest(path):
    return sha(path.read_bytes())

def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path),bytes=path.stat().st_size)

def read(row):
    p=ROOT/row['path']
    assert ref(p)==row,p
    return p.read_bytes()

def save(dest,r):
    raw=json.dumps(r,indent=1,ensure_ascii=False)+'\n'
    assert len(raw)<4*1024**2
    dest.write_text(raw,encoding='utf8')

def load(p):
    return json.loads(p.read_bytes())

def polar(r,i):
    t=i*math.pi/3
    return (r*math.cos(t),123-r*math.sin(t))

def view(c,name,ids,pos,at,offsets=None):
    args=dict(name=name,visible_body_ids=list(ids),camera=dict(position=pos,target=at,up=[0,0,1]))
    if offsets:
        args['part_offsets']=[dict(body_id=b,translation=v)for b,v in offsets.items()]
    c.call('upsert_named_view',args)

def replay(c,path):
    with zipfile.ZipFile(path) as z: raw=z.read('model.json').decode()
    d=json.loads(raw)
    result=c.call('cad_load_project_model',{'model_json':raw})
    assert not result['scene']['errors'] and len(result['document']['features'])==len(d['document']['history']['features'])
    assert json.loads(c.call('cad_project_model',{})['value'])['views']==d['views']
    return d

class Maker(Layout):
    def placed(self,b,xyz):
        self.move(b,xyz)
        return b

    def pattern(self,b,t):
        self.call('solid_move_copy',dict(body_ids=[b],copy=True,translation=dict(x=0,y=0,z=0),
                  rotation=[0,math.sin(t/2),0,math.cos(t/2)],pivot=dict(x=0,y=0,z=123)))
        return self.added()

    def repeats(self,target,tool,n=6,mode='cut'):
        others=[self.pattern(tool,i*2*math.pi/n) for i in range(1,n)]
        self.combine_many(target,[tool]+others,mode)

    def combine_many(self,target,tools,mode):
        self.call('solid_combine',dict(target_body_id=target,tool_body_ids=tools,operation=mode,keep_tools=False))
        self.ids={v['id'] for v in self.bodies()}
        assert target in self.ids and not self.ids.intersection(tools)

    def zhole(self,b,name,d,x,y,z0,z1):
        self.combine(b,cylinder_z(self,name,d,z0,z1,x,y),'cut')

    def nut(self,name,af,x,z,y0,y1):
        return self.placed(self.hexagonal(name,af,y0,y1),[x,0,z-123])

    def import_ref(self,name,p):
        assert p.is_file()
        return self.import_step(name,p)

    def output(self,folder,name,b,pose=None):
        _,raw=find_base64(self.call('solid_export_step',dict(body_ids=[b])))
        path=folder/(name+'.step')
        path.write_bytes(raw)
        row={'body':b,'step':ref(path)}
        if pose:
            _,native=find_base64(self.call('solid_export_stl',dict(body_ids=[b],scope='definition',
                                             linear_deflection=.03,angular_deflection=.15)))
            stl=compact_native_stl(native)[0]
            mesh=mesh_review(stl)
            assert mesh['connected_components']==1 and not mesh['boundary_edge_count'] and not mesh['nonmanifold_edge_count'],(name,mesh)
            path=folder/(name+'.stl')
            path.write_bytes(stl)
            row.update(stl=ref(path),mesh=mesh,pose=pose)
        print('exported',name,flush=True)
        return row

def author(dest,fn):
    assert __debug__ and dest.name==sys.argv[1]
    dest.mkdir()
    out=dest/'build.json'
    r=dict(status='building',runtime=runtime_receipt(),sources=sources(),inputs=[ref(Path(__file__)),ref(Path(sys.argv[0]).resolve())],
           release=False,parts={})
    save(out,r)
    try:
        with NativeCadClient(timeout_seconds=150) as c:
            a=Maker(c)
            def export(name,body,pose='outboard down'):
                r['parts'][name]=a.output(dest,name,body,pose)
                save(out,r)
            fn(a,export,r)
            ids={k:v['body']for k,v in r['parts'].items()}
            assert set(ids.values())==a.ids
            view(c,dest.name,ids.values(),[240,377,230],[0,98,117])
            c.call('recall_named_view',dict(name=dest.name))
            model=dest/(dest.name+'.limo')
            a.save(model)
            c.call('cad_new_project',{})
            d=replay(c,model)
            r['model']=ref(model)
            r['features']=len(d['document']['history']['features'])
            r['views']=[v['name']for v in d['views']]
            assert {v['id'] for v in a.bodies()}==set(ids.values())
        assert sources()==r['sources'] and runtime_receipt()==r['runtime']
        r['status']='replayed'
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:1800])
        raise
    finally:
        save(out,r)
