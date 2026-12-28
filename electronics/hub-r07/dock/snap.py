"""Capture only our local fit derivatives on a private desktop."""
from pathlib import Path
import sys, json, tempfile, zipfile
from wheel import HERE,ROOT,save,load,read,ref
from render_bench import ReviewDesktop
def run(folder,meta,labels):
    r=load(folder/meta)
    read(r['model'])
    path=ROOT/r['model']['path']
    with zipfile.ZipFile(path) as f:
        views=json.loads(f.read('model.json'))['views']
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        with ReviewDesktop(path,Path(scratch)/'session') as c:
            ready=c.wait_for_project(timeout_seconds=230,expected_features=r['features'])
            d=json.loads(Path(ready.pop('native_published_model')).read_bytes())
            assert ready['error_count']==0 and d['views']==views
            images={}
            for n,label in labels.items():
                p=folder/(label+'.png')
                assert not p.exists()
                c.call('recall_named_view',dict(name=views[n-1]['name']))
                c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                resp=c.call('cad_interface',dict(action='capture',path=str(p),overwrite=False,session_id=ready['session_id']))
                assert resp['status']=='applied' and p.is_file()
                images[label]=ref(p)
                print(label,p.stat().st_size,flush=True)
            save(folder/'captures.json',dict(model=r['model'],images=images,errors=0))
if __name__=='__main__':
    f=HERE/sys.argv[1]
    assert f.resolve().parent==HERE and f.name==sys.argv[1]
    if (f/'wheel.json').exists():run(f,'wheel.json',{2:'wheel',3:'track'})
    else:run(f,'assembly.json',{1:'installed',4:'cradle',5:'lift',6:'socket'})
