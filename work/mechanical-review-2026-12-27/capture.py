"""Open the separate mechanical study in an isolated native desktop and capture saved views."""
import json
from pathlib import Path
import tempfile
import zipfile
from service import CUP, CUP_HASH, sha, runtime_receipt
from render_bench import ReviewDesktop

result=CUP.parent/'desktop.json'
assert not result.exists() and sha(CUP.read_bytes())==CUP_HASH
with zipfile.ZipFile(CUP) as z:
    original=json.loads(z.read('model.json'))
report=dict(runtime=runtime_receipt(),model=CUP_HASH,captures=[])
try:
    with tempfile.TemporaryDirectory(dir=CUP.parent,prefix='private-session-') as d:
        with ReviewDesktop(CUP,Path(d)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=50,expected_features=329)
            model=json.loads(Path(ready.pop('native_published_model')).read_bytes())
            assert model['views']==original['views']
            report['replay']=ready|dict(views_match=True)
            for index,title in [(6,'loading'),(7,'service')]:
                label=original['views'][index]['name']
                out=CUP.parent/(title+'.png')
                assert not out.exists()
                c.call('recall_named_view',{'name':label})
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                reply=c.call('cad_interface',dict(action='capture',path=str(out),overwrite=False,session_id=ready['session_id']))
                assert reply['status']=='applied'
                report['captures'].append(dict(file=out.name,view=label,sha256=sha(out.read_bytes())))
                print('Saved',label,flush=True)
    assert sha(CUP.read_bytes())==CUP_HASH
    report['unchanged']=True
except BaseException as e:
    report['error']=repr(e)[:900]
    raise
finally:
    result.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')

