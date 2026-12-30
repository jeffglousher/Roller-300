"""Preserve all 29 K16 view definitions and replace the single common lid source."""
from lid17 import *
import base64
N=51
def roles(key):return BASE[key]
def updated():
    read(BASE['model'])
    doc=native(BASE['model'])
    i=BASE['left']['cap']
    f=doc['body_features'][i-1]
    assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(BASE['files']['cap'])
    f.update(data_base64=base64.b64encode(read(selected()['cap'])).decode(),file_name='K17 lid.step')
    return doc

def run():
    folder=D/'review'
    folder.mkdir()
    dest=folder/'Roller-300-K17.limo'
    assert runtime_receipt()==BASE['runtime']
    doc=updated()
    info=dict(runtime=BASE['runtime'],prior=BASE['model'],files=selected(),script=ref(Path(__file__)),
              base=ref(D/'lid/build.json'),features=N,views=BASE['views'],**{k:roles(k)for k in ('left','right','singles')})
    with NativeCadClient(timeout_seconds=220)as c:
        result=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not result['scene']['errors'] and len(result['document']['features'])==N
        del result
        c.call('recall_named_view',dict(name='03 Center plane cut'))
        a=Maker(c)
        written=json.loads(a.save(dest))
        for key in ('views','body_features','document','body_appearances','assembly'):assert written[key]==doc[key],key
        c.call('cad_new_project',{})
        replay(c,dest)
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==N and all(v['triangle_count']for v in poses.values())
        for i,v in BASE['poses'].items():
            if int(i) not in (32,33):
                new=poses[i]
                assert all(new[k]==v[k] for k in v if k not in ('name','id')),i
        info.update(model=ref(dest),poses=poses)
        save(folder/'views.json',info)
    read(BASE['model'])
    print('Saved K17 with',len(doc['views']),'views',flush=True)
    show(dest,folder,[(2,'drive'),(4,'lift'),(7,'fasteners'),(0,'whole')])

if __name__=='__main__':
    assert __debug__
    run()
