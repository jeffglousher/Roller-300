"""Native close-up only. Color the actual intersection separately from both parent solids."""
from scan import HERE,D,ROOT,ref,read,replay,load,runtime_receipt,NativeCadClient
from base10 import show, Maker, selected10, decorate, view, save, COLORS
import json

def build(folder):
    meta=load(D/'review/views.json')
    assert meta['runtime']==runtime_receipt()
    folder.mkdir()
    path=folder/'Servo-section.limo'
    parts=selected10()
    r=dict(runtime=meta['runtime'],inputs=[parts['donor'],parts['servo']],script=ref(HERE/'spline.py'),
           scope='Left adapter, cylindrical servo proxy and their true intersection. Clipped to x -4..0, y 42..51, z 118.5..127.5 mm.')
    with NativeCadClient(timeout_seconds=150)as c:
        c.call('cad_new_project',{})
        a=Maker(c)
        for k in r['inputs']:read(k)
        def insert(k,label):
            return a.import_ref(label,ROOT/parts[k]['path'])
        donor=insert('donor','Printed adapter')
        servo=insert('servo','Servo proxy')
        hit=insert('donor','Common')
        a.combine(hit,servo,'intersect',keep=True)
        a.combine(donor,hit,'cut',keep=True)
        a.combine(servo,hit,'cut',keep=True)
        COLORS.update(overlap=(242,33,71),servo=(75,123,158),donor=(247,175,48))
        ids=[donor,servo,hit]
        for b,key in zip(ids,['donor','servo','overlap']):
            tool=a.box(key+' detail',[-4,42,118.5],[4,9,9])
            a.combine(b,tool,'intersect')
            decorate(c,key,b)
        assert a.ids==set(ids)
        view(c,'01 Spline overlap',ids,[20,46.5,123],[0,46.5,123])
        view(c,'02 Isolated common',[hit],[12,56,128],[0,46,123])
        view(c,'03 Cutaway',ids,[17,57,130],[-1,46.5,123])
        c.call('recall_named_view',dict(name='01 Spline overlap'))
        doc=json.loads(a.save(path))
        r.update(model=ref(path),ids=ids,features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
        c.call('cad_new_project',{})
        replay(c,path)
        r['reopened']=a.bodies()
        assert {v['id']for v in r['reopened']if v['triangle_count']}==set(ids)
    for k in r['inputs']:read(k)
    save(folder/'views.json',r)
    show(path,folder,[(0,'spline'),(2,'cut')])

if __name__=='__main__':
    assert __debug__
    build(HERE/'spline')
