"""Capture additional native views without moving the user's review camera."""
from scan import *
from render_bench import ReviewDesktop
import tempfile,zipfile

def render():
    original=load(D/'review/views.json')
    assert original['runtime']==runtime_receipt()
    model=ROOT/original['model']['path']
    assert ref(model)==original['model']
    with zipfile.ZipFile(model)as z:views=json.loads(z.read('model.json'))['views']
    receipt=dict(model=ref(model),runtime=original['runtime'],source=ref(HERE/'views.py'),captures=[])
    with tempfile.TemporaryDirectory(dir=HERE)as t:
        with ReviewDesktop(model,Path(t)/'session')as c:
            info=c.wait_for_project(timeout_seconds=145,expected_features=55)
            assert info['error_count']==0 and info['named_views']==29
            assert load(Path(info.pop('native_published_model')))['views']==views
            receipt.update(features=55,all_29_views_match=True,errors=0)
            for n,key in [(9,'frame'),(6,'order'),(7,'pull'),(11,'rim')]:
                name=views[n-1]['name']
                c.call('recall_named_view',dict(name=name))
                def ui(action,**kw):
                    result=c.call('cad_interface',dict(session_id=info['session_id'],action=action,**kw))
                    assert result['status']=='applied'
                    return result
                ui('view',view='current',fit=True)
                out=HERE/(key+'.png')
                assert not out.exists()
                ui('capture',path=str(out),overwrite=False)
                receipt['captures'].append(dict(view=name,photo=ref(out)))
                print(name,out.stat().st_size,flush=True)
    assert ref(model)==original['model']
    with (HERE/'captures.json').open('x',encoding='utf-8')as f:
        json.dump(receipt,f,indent=1)
        f.write('\n')

if __name__=='__main__':
    assert __debug__
    render()
