"""Reopen M1 privately on the installed desktop. Capture saved named views only."""
from common import *
import tempfile
from render_bench import ReviewDesktop

f=HERE/'M2'
data=load(f/'assembly.json')
assert data['status']=='replayed'
path=ROOT/data['model']['path']
read(data['model'])
dest=f/sys.argv[1]
dest.mkdir()
result=dest/'desktop.json'
r=dict(model=ref(path),runtime=runtime_receipt(),captures=[],release=False)
try:
    with zipfile.ZipFile(path) as z:original=json.loads(z.read('model.json'))
    with tempfile.TemporaryDirectory(dir=dest,prefix='private-session-') as d:
        with ReviewDesktop(path,Path(d)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=115,expected_features=data['features'])
            model=json.loads(Path(ready.pop('native_published_model')).read_bytes())
            assert model['views']==original['views']
            r['replay']=ready|dict(views_match=True)
            for n,title in [(10,'assembled'),(11,'chassis'),(15,'cartridge'),(13,'service'),(18,'motor'),(17,'base')]:
                name=original['views'][n-1]['name']
                out=dest/(title+'.png')
                c.call('recall_named_view',dict(name=name))
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                resp=c.call('cad_interface',dict(action='capture',path=str(out),overwrite=False,session_id=ready['session_id']))
                assert resp['status']=='applied'
                r['captures'].append(dict(view=name,file=ref(out)))
                save(result,r)
                print(name,flush=True)
    read(data['model'])
    r['unchanged']=True
except BaseException as e:
    r['error']=repr(e)[:700]
    raise
finally:save(result,r)
