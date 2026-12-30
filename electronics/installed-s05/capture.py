"""Open S05 on a private desktop. Check the complete feature history, then record native views."""
from display import Path,FILES as D,load,read,save,ref,ROOT
import json,sys,zipfile,tempfile
import time
sys.path.insert(0,str(ROOT/'electronics/hub-r07/dock'))
from snap import ReviewDesktop
joint=False
r=load(D/'presentation.json')
read(r['model'])
path=ROOT/r['model']['path']
with zipfile.ZipFile(path) as f:
    views=json.loads(f.read('model.json'))['views']
out=D/('joint-captures.json' if joint else 'captures.json')
data=load(out) if out.is_file() else dict(model=r['model'],images={},errors=0)
assert data['model']==r['model']
with tempfile.TemporaryDirectory(dir=D) as scratch:
    with ReviewDesktop(path,Path(scratch)/'session') as c:
        ready=c.wait_for_project(timeout_seconds=230,expected_features=r['features'])
        model=json.loads(Path(ready['native_published_model']).read_bytes())
        assert ready['error_count']==0 and model['views']==views
        data.update(features=ready['feature_count'],views=ready['named_views'])
        ident=ready['session_id']
        def refresh():
            for j in range(10):
                time.sleep(1.0)
                try:
                    c.call('cad_attach',dict(session_id=ident))
                    return
                except RuntimeError as e:
                    if 'publication changed' not in str(e):raise
            raise RuntimeError('Private desktop publication unstable')
        keys={1:'front',2:'rear',3:'side',4:'open',5:'power',6:'battery',7:'top',8:'detail',10:'low'}
        for n,label in keys.items():
            v=views[n-1]
            p=D/(label+'.png')
            if label in data['images']:
                read(data['images'][label])
                continue
            assert not p.exists()
            refresh()
            c.call('recall_named_view',dict(name=v['name']))
            time.sleep(1.15)
            c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ident))
            time.sleep(1.2)
            resp=c.call('cad_interface',dict(action='capture',path=str(p),overwrite=False,session_id=ident))
            assert resp['status']=='applied' and p.is_file()
            data['images'][label]=ref(p)
            print(label,p.stat().st_size,flush=True)
            save(out,data)









