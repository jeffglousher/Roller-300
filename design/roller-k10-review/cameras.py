"""Capture the spline cut using only the saved inspection cameras."""
import json,zipfile,tempfile
from scan import HERE,ref,load,read,runtime_receipt
from base10 import ReviewDesktop,Path,save
def capture(folder=HERE/'spline',pairs=((0,'detail'),(1,'common'),(2,'angled'))):
    r=load(folder/'views.json')
    assert r['runtime']==runtime_receipt()
    model=folder/Path(r['model']['path']).name
    read(r['model'])
    receipt=dict(model=ref(model),runtime=r['runtime'],source=ref(HERE/'cameras.py'),captures=[])
    with zipfile.ZipFile(model)as z:views=json.loads(z.read('model.json'))['views']
    with tempfile.TemporaryDirectory(dir=folder)as t:
        with ReviewDesktop(model,Path(t)/'session')as c:
            info=c.wait_for_project(timeout_seconds=110,expected_features=r['features'])
            assert info['error_count']==0 and info['named_views']==len(views)
            assert load(Path(info['native_published_model']))['views']==views
            for n,key in pairs:
                view=views[n]['name']
                c.call('recall_named_view',dict(name=view))
                out=folder/(key+'.png')
                assert not out.exists()
                result=c.call('cad_interface',dict(action='capture',session_id=info['session_id'],path=str(out),overwrite=False))
                assert result['status']=='applied'
                receipt['captures'].append(dict(view=view,photo=ref(out)))
    read(r['model'])
    save(folder/'detail.json',receipt)
if __name__=='__main__':
    assert __debug__
    capture()
