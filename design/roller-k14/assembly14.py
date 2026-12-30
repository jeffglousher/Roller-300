"""Regenerate the K13 assembly with K14 native imports."""
from k14 import *
import base64,zipfile

def updated():
    with zipfile.ZipFile(ROOT/BASE['model']['path']) as z:
        doc=json.loads(z.read('model.json'))
    roles=BASE['left']|BASE['singles']|{'saddle':44}
    for k,part in changes().items():
        if k in ('cushion','liner'):continue
        i=roles[k]
        f=doc['body_features'][i-1]
        assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(BASE['files'][k])
        f.update(data_base64=base64.b64encode(read(part['step'])).decode(),file_name='K14 '+k+'.step')
    return doc

def build():
    folder=D/'review'
    folder.mkdir()
    dest=folder/'Roller-300-K14.limo'
    assert runtime_receipt()==BASE['runtime']
    read(BASE['model'])
    doc=updated()
    info=dict(runtime=BASE['runtime'],prior=BASE['model'],files=selected(),
              script=ref(Path(__file__)),base=ref(D/'k14.py'),features=55,
              **{k:BASE[k] for k in ('left','right','singles','views')})
    with NativeCadClient(timeout_seconds=240)as c:
        result=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not result['scene']['errors'] and len(result['document']['features'])==55
        del result
        c.call('recall_named_view',dict(name='03 Center plane cut'))
        a=Maker(c)
        written=json.loads(a.save(dest))
        for key in ('views','body_features','document'):assert written[key]==doc[key],key
        c.call('cad_new_project',{})
        replay(c,dest)
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==55 and all(v['triangle_count']for v in poses.values())
        for i,v in BASE['poses'].items():
            if int(i) not in CHANGED:assert poses[i]==v,i
        info.update(model=ref(dest),poses=poses)
        save(folder/'views.json',info)
    read(BASE['model'])
    print('Saved K14 with',len(doc['views']),'views',flush=True)
    show(dest,folder,[(2,'drive'),(24,'order'),(3,'saddle'),(27,'lift'),(0,'whole')])

CHANGED={5,6,7,8,9,10,31,38}
if __name__=='__main__':
    assert __debug__
    build()
