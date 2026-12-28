"""Sections through the coupling. Use a verified full-size wheel-end sample to avoid obscuring the interface."""
from accepted import *

def make(folder):
    folder.mkdir()
    r=job(__file__)|dict(sample=partset('receiving')['wheel-end']['step'])
    path=folder/'M4-joint.limo'
    with NativeCadClient(timeout_seconds=120)as c:
        a=Maker(c)
        def add(k,zone):
            v=r['sample']if k=='wheel' else r['files'][k]
            read(v)
            b=a.import_ref(zone+' '+k,ROOT/v['path'])
            key=k
            if k in ('liner_contact','cushion_contact'):
                COLORS['tread']=(147,110,228) if k=='liner_contact' else (217,74,112)
                key='tread'
            decorate(c,key,b)
            return b
        def slice_part(k,zone,y):
            b=add(k,zone)
            a.combine(b,a.box(k+zone,[-21,y,102],[42,.65,42]),'intersect')
            return b
        for label,y,keys in [('01 Servo side',61,'receiver cushion_contact donor'),
                             ('02 Wheel side',82,'receiver liner_contact wheel')]:
            ids=[slice_part(k,label,y)for k in keys.split()]
            c.call('upsert_named_view',dict(name=label,visible_body_ids=ids,
                camera=dict(position=[0,y-66,123],target=[0,y,123],up=[0,0,1])))
        ids=[]
        for k in 'donor cushion_contact receiver liner_contact wheel axle'.split():
            b=add(k,'Center')
            a.combine(b,a.box('Mid '+k,[-21,44,123],[42,52,.6]),'intersect')
            ids.append(b)
        c.call('upsert_named_view',dict(name='03 Section across both sleeves',visible_body_ids=ids,
                  camera=dict(position=[0,70,36],target=[0,70,123],up=[1,0,0])))
        c.call('recall_named_view',dict(name='03 Section across both sleeves'))
        doc=json.loads(c.call('cad_project_model',{})['value'])
        c.call('project_set_visibility',dict(hidden_body_ids=sorted(a.ids-set(ids)),hidden_sketch_names=[s['name']for s in doc['sketches']],hidden_datum_plane_ids=[]))
        d=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        r.update(model=ref(path),features=len(d['document']['history']['features']),poses=a.bodies())
        assert all(i['triangle_count'] for i in r['poses'])
        confirm(r)
        r['status']='replayed'
        save(folder/'views.json',r)
    show(path,folder,[(0,'input'),(1,'output'),(2,'center')])
if __name__=='__main__':make(OUT/sys.argv[1])
