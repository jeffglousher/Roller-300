"""Separate stop detail with close cameras on the pads. Never overwrite the parent."""
from k11 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from cameras import capture

def build(folder):
    folder.mkdir()
    model=folder/'K11-service.limo'
    info=load(D/'release/section/views.json')
    assert info['runtime']==runtime_receipt()
    read(info['model'])
    with NativeCadClient(timeout_seconds=145)as c:
        d=replay(c,ROOT/info['model']['path'])
        a=Maker(c)
        ids=list(info['ids'].values())
        hub=info['ids']['receiver']
        pos=[112,57,111]
        at=[0,57,111]
        view(c,'05 Nominal service clearance',ids,pos,at)
        view(c,'06 Stop engaged',ids,pos,at,{hub:[0,-.6,0]})
        view(c,'07 Pad contact detail',ids,[74,57,107],[0,57,107])
        view(c,'08 Pad detail seated',ids,[74,57,107],[0,57,107],{hub:[0,-.6,0]})
        view(c,'09 Pads and motor',ids,[112,117,89],[0,56,111],{hub:[0,17,0]})
        c.call('recall_named_view',dict(name='05 Nominal service clearance'))
        raw=json.loads(a.save(model))
        assert raw['document']==d['document']and d['views']==raw['views'][:4]
        c.call('cad_new_project',{})
        replay(c,model)
        save(folder/'views.json',dict(model=ref(model),runtime=info['runtime'],script=ref(Path(__file__)),
            features=info['features'],views=[v['name']for v in raw['views']],parent=info['model']))
    read(info['model'])
    capture(folder,[(4,'gap'),(5,'contact'),(6,'zoom'),(7,'stop'),(8,'pads')])
if __name__=='__main__':
    assert __debug__
    build(D/'release/detail')
