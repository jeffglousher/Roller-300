"""Use a wider named camera to fit both walls and the center bore without auto-fit."""
from scan import HERE, load, read, replay, runtime_receipt, ref, NativeCadClient
from base10 import Maker, view, save, show
import json
def section():
    src=HERE/'spline'
    info=load(src/'views.json')
    read(info['model'])
    folder=HERE/'detail'
    folder.mkdir()
    dest=folder/'K10-adapter.limo'
    assert info['runtime']==runtime_receipt()
    with NativeCadClient(timeout_seconds=120)as c:
        doc=replay(c,src/'Servo-section.limo')
        a=Maker(c)
        ids=info['ids']
        view(c,'04 Both walls',ids,[58,46.5,123],[0,46.5,123])
        view(c,'05 Half section',ids,[55,72,146],[-1,46.5,123])
        view(c,'06 Both lips of common',[ids[2]],[53,72,144],[-1,46,123])
        c.call('recall_named_view',dict(name='04 Both walls'))
        raw=json.loads(a.save(dest))
        assert doc['document']==raw['document']
        c.call('cad_new_project',{})
        replay(c,dest)
        assert {v['id']for v in a.bodies()if v['triangle_count']}==set(ids)
        save(folder/'views.json',dict(model=ref(dest),runtime=info['runtime'],source=info['model'],
               features=info['features'],script=ref(HERE/'inspect_section.py'),views=[v['name']for v in raw['views']]))
    read(info['model'])
    from cameras import capture
    capture(folder,[(3,'detail'),(4,'angled'),(5,'common')])

if __name__=='__main__':
    assert __debug__
    section()
