"""Save native views from a private, hidden desktop session. No attach to an existing window."""
from assembly_study import *
from render_bench import ReviewDesktop


def capture():
    output=load(HERE/'installed.json')
    path=ROOT/output['model']['path']
    read(output['model'])
    result=dict(model=ref(path),source=ref(Path(__file__).resolve()),captures=[])
    with zipfile.ZipFile(path) as z:
        original=json.loads(z.read('model.json'))
    with tempfile.TemporaryDirectory(dir=HERE,prefix='private-capture-') as d:
        with ReviewDesktop(path,Path(d)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=185,expected_features=len(original['document']['history']['features']))
            model=json.loads(Path(ready.pop('native_published_model')).read_bytes())
            assert model['views']==original['views'] and ready['error_count']==0
            result.update(features=ready['feature_count'],views=len(model['views']),errors=ready['error_count'])
            for n,label in [(6,'roller'),(1,'hub'),(2,'underside'),(7,'chassis'),(9,'profile')]:
                name=original['views'][n-1]['name']
                out=HERE/(label+'.png')
                c.call('recall_named_view',dict(name=name))
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                resp=c.call('cad_interface',dict(action='capture',path=str(out),overwrite=False,session_id=ready['session_id']))
                assert resp['status']=='applied' and out.is_file()
                result['captures'].append(dict(view=name,file=ref(out)))
                save(HERE/'captures.json',result)
                print(name,out.stat().st_size,flush=True)
    read(output['model'])


if __name__=='__main__':
    capture()
