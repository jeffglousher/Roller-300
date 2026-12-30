"""Add overview cameras to an independent copy of the K14 display section."""
from k14 import *
sys.path.insert(0,str(K10.parent/'roller-k10-review'))
from cameras import capture

def main():
    folder=D/'overview'
    folder.mkdir(exist_ok=True)
    assert not any(folder.iterdir())
    src=load(D/'detail/views.json')
    model=folder/'K14-stack.limo'
    assert src['runtime']==runtime_receipt()
    read(src['model'])
    ids=src['ids']
    capids=[ids[k] for k in ('keeper-in','keeper-out')]
    allids=list(ids.values())
    with NativeCadClient(timeout_seconds=160)as c:
        prior=replay(c,ROOT/src['model']['path'])
        a=Maker(c)
        view(c,'09 Complete bearing section',allids,[355,103.65,123],[0,103.65,123])
        view(c,'10 Lift end stops',allids,[397,103.65,128],[0,103.65,128],{i:[0,0,12] for i in capids})
        view(c,'11 Continuous seat',allids,[170,103.65,98],[0,103.65,98])
        view(c,'12 End A',allids,[87,83,145],[0,83,145])
        view(c,'13 End B',allids,[87,124,145],[0,124,145])
        view(c,'14 Bare saddle',[ids['frame-coupon']],[91,174,160],[0,103.65,110])
        view(c,'15 Section with caps lifted',allids,[293,202,205],[0,103.65,128],{i:[0,0,13]for i in capids})
        view(c,'16 Input lead and pad',allids,[90,63,121],[0,63,121])
        view(c,'17 Open foot',allids,[265,98,90],[0,98,90])
        c.call('recall_named_view',dict(name='09 Complete bearing section'))
        saved=json.loads(a.save(model))
        assert prior['document']==saved['document'] and prior['views']==saved['views'][:8]
        c.call('cad_new_project',{})
        replay(c,model)
        save(folder/'views.json',dict(prior=src['model'],model=ref(model),runtime=src['runtime'],script=ref(Path(__file__)),
              views=[v['name']for v in saved['views']],features=src['features']))
    read(src['model'])
    capture(folder,[(8,'full'),(9,'open'),(10,'base'),(11,'a'),(12,'b'),(13,'trough'),(14,'apart'),(15,'input'),(16,'foot')])

if __name__=='__main__':main()
