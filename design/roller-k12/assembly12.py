"""Regenerate the K11 assembly with K12 native imports and revised M4 pattern."""
from k12 import *
import base64,zipfile

def updated():
    with zipfile.ZipFile(ROOT/BASE11['model']['path']) as z:
        doc=json.loads(z.read('model.json'))
    roles=BASE11['left']|BASE11['singles']|{'saddle':44}
    for k,part in parts().items():
        i=roles[k]
        f=doc['body_features'][i-1]
        assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(BASE11['files'][k])
        f.update(data_base64=base64.b64encode(read(part['step'])).decode(),file_name='K12 '+k+'.step')
    for (x,y),i in zip(BOLTS[1:],(46,48,50),strict=True):
        f=doc['body_features'][i-1]
        assert f['body_ids']==[44] and f['result_body_ids']==[i]
        f['translation']=dict(x=x-X,y=y-FIRST,z=0.)
    return doc

def build():
    folder=D/'review'
    folder.mkdir()
    dest=folder/'Roller-300-K12.limo'
    assert runtime_receipt()==BASE11['runtime']
    read(BASE11['model'])
    doc=updated()
    info=dict(runtime=BASE11['runtime'],prior=BASE11['model'],files=selected(),
              script=ref(Path(__file__)),base=ref(D/'k12.py'),features=55,
              **{k:BASE11[k] for k in ('left','right','singles','views')})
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
        for i,v in BASE11['poses'].items():
            if int(i) not in CHANGED:assert poses[i]==v,i
        info.update(model=ref(dest),poses=poses)
        save(folder/'views.json',info)
    read(BASE11['model'])
    print('Saved K12 with',len(doc['views']),'views',flush=True)
    show(dest,folder,[(2,'drive'),(24,'order'),(3,'saddle'),(27,'lift'),(0,'whole')])

CHANGED={5,6,11,12,13,14,15,16,17,18,31,34,35,36,37,38,39,*range(44,52)}
if __name__=='__main__':
    assert __debug__
    build()
