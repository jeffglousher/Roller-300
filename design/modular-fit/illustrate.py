"""Axial CAD sections from saved parts. X is up, Y points toward the wheel."""
from inspect_fit import *
from assembly import decorate,COLORS
from render_bench import ReviewDesktop

def show(path,folder,index):
    d=load(folder/'views.json')
    r=dict(runtime=runtime_receipt(),model=ref(path),captures=[])
    out=folder/'reopen.json'
    assert not out.exists()
    try:
        with zipfile.ZipFile(path)as z:source=json.loads(z.read('model.json'))
        with tempfile.TemporaryDirectory(dir=folder,prefix='private-') as t:
            with ReviewDesktop(path,Path(t)/'session') as c:
                ready=c.wait_for_project(timeout_seconds=110,expected_features=d['features'])
                doc=load(Path(ready.pop('native_published_model')))
                assert source['views']==doc['views'] and ready['error_count']==0
                r.update(reopen=ready,views_match=True)
                for i,name in index:
                    viewname=source['views'][i]['name']
                    dest=folder/(name+'.png')
                    c.call('recall_named_view',dict(name=viewname))
                    c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                    result=c.call('cad_interface',dict(action='capture',path=str(dest),session_id=ready['session_id'],overwrite=False))
                    assert result['status']=='applied'
                    r['captures'].append(dict(view=viewname,photo=ref(dest)))
                    print(name,flush=True)
        read(r['model'])
        r['unchanged']=True
    finally:save(out,r)

def local(folder):
    folder.mkdir()
    r=stamp()|dict(script=ref(Path(__file__)),files=inputs(),sections=[])
    def axial(name,ids,x=0,y=64,z=123,depth=52):
        c.call('upsert_named_view',dict(name=name,visible_body_ids=ids,camera=dict(position=[x,y,z-depth],target=[x,y,z],up=[1,0,0])))
    path=folder/'Drive-interface.limo'
    COLORS.update(section=(19,147,156),stud=(176,196,218),hit=(250,25,74),donor=(255,165,57))
    with NativeCadClient(timeout_seconds=110)as c:
        a=Maker(c)
        def add(k):
            row=r['files'][k]
            read(row)
            return a.import_ref(k,ROOT/row['path'])
        for rev,prefix in [('M2',''),('M3','new_')]:
            peg=add('donor')
            a.move(peg,[.22,0,0])
            socket=add(prefix+'receiver')
            bolt=add(prefix+'axle')
            ids=[peg,socket,bolt]
            hits=[]
            if rev=='M2':
                for k in (socket,bolt):
                    a.call('solid_move_copy',dict(body_ids=[peg],copy=True,pivot=dict(x=0,y=0,z=123),translation=dict(x=0,y=0,z=0)))
                    b=a.added()
                    a.combine(b,k,'intersect',keep=True)
                    decorate(c,'hit',b)
                    hits.append(b)
                view(c,'01 M2 overlap solids at 0.22',hits,[19,72,146],[3.3,62,123])
            for k,label in zip(ids,('donor','section','stud')):
                a.combine(k,a.box('Section '+rev+label,[-13.6,48,123],[27.2,31,1]),'intersect')
                decorate(c,label,k)
            axial(rev+' offset section',ids)
            r['sections'].append(dict(variant=rev,visible=ids,intersections=hits))
        c.call('recall_named_view',dict(name='M2 offset section'))
        doc=json.loads(c.call('cad_project_model',{})['value'])
        c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-set(r['sections'][0]['visible'])),
              hidden_sketch_names=[s['name']for s in doc['sketches']],hidden_datum_plane_ids=[]))
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        r.update(model=ref(path),features=len(d['document']['history']['features']),poses=a.bodies())
        save(folder/'views.json',r)
    show(path,folder,[(1,'before'),(2,'after'),(0,'overlap')])

if __name__=='__main__':local(WORK/sys.argv[1])
