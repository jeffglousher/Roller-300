"""Independent desktop load by file, avoiding the oversized JSON-RPC replay request."""
from accepted import *
from render_bench import ReviewDesktop

def load_native(folder,name):
    target=folder/name
    assert __debug__ and not target.exists()
    receipt=load(folder/'views.json')
    path=ROOT/receipt['model']['path']
    read(receipt['model'])
    r=job(__file__)|dict(assembly=ref(folder/'views.json'),model=receipt['model'],captures=[])
    with zipfile.ZipFile(path)as z:source=json.loads(z.read('model.json'))
    with zipfile.ZipFile(ROOT/r['m3']['path'])as z:old=json.loads(z.read('model.json'))
    assert source['views'][:28]==old['views']
    try:
        with tempfile.TemporaryDirectory(dir=folder,prefix='private-')as t:
            with ReviewDesktop(path,Path(t)/'session')as c:
                c.timeout_seconds=200
                ready=c.wait_for_project(timeout_seconds=260,expected_features=receipt['features'])
                doc=load(Path(ready.pop('native_published_model')))
                assert doc['views']==source['views'] and doc['visibility']==source['visibility']
                assert ready['error_count']==0 and ready['named_views']==38
                r.update(reopen=ready,views_match=True)
                save(target,r)
                print(ready['feature_count'],ready['named_views'],flush=True)
                allids=set(doc['views'][28]['visible_body_ids'])
                assert len(allids)==67
                poses={b['id']:b for b in Maker(c).bodies() if b['id']in allids}
                print('desktop metrics',len(poses),flush=True)
                if poses:
                    assert len(poses)==67 and all(v['triangle_count']for v in poses.values())
                    r['poses']=poses
                    r['width']=max(b['bbox_max'][1]for b in poses.values())-min(b['bbox_min'][1]for b in poses.values())
                    assert abs(r['width']-296.6)<.001
                save(target,r)
                for i,label in [(28,'assembly'),(30,'sleeves'),(36,'wheel'),(33,'service')]:
                    viewname=doc['views'][i]['name']
                    dest=folder/(label+'.png')
                    assert not dest.exists()
                    c.call('recall_named_view',dict(name=viewname))
                    c.call('cad_interface',dict(action='view',view='current',fit=True,session_id=ready['session_id']))
                    result=c.call('cad_interface',dict(action='capture',path=str(dest),session_id=ready['session_id'],overwrite=False))
                    assert result['status']=='applied'
                    r['captures'].append(dict(view=viewname,photo=ref(dest)))
                    print(label,flush=True)
                    save(target,r)
        read(receipt['model'])
        confirm(r)
        r.update(unchanged=True,status='reopened')
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:510])
        raise
    finally:save(target,r)
if __name__=='__main__':load_native(OUT/'M4',sys.argv[1])
