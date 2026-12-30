"""Regenerate the complete assembly with a single saddle cover on each side."""
from flush15 import *
from check14 import native
import base64
DROP=(36,37)
N=53
def remap(i):
    assert i not in DROP
    return i-2 if i>37 else i

def roles(key):
    return {('cap' if k=='keeper-in' else k):remap(v)for k,v in BASE[key].items() if v not in DROP}

def updated():
    read(BASE['model'])
    doc=native(BASE['model'])
    for k,i in [('cap',34),('frame',31),('frame-coupon',38)]:
        f=doc['body_features'][i-1]
        old='keeper-in' if k=='cap' else k
        assert f['body_id']==i and base64.b64decode(f['data_base64'])==read(BASE['files'][old])
        f.update(data_base64=base64.b64encode(read(selected()[k])).decode(),file_name='K15 '+k+'.step')
    def ids(lst):return [remap(i)for i in lst if i not in DROP]
    def update(lst,attr):
        lst[:]=[o for o in lst if o[attr] not in DROP]
        for item in lst:
            for attr in ('body_id','id','component_id','feature_id'):
                if attr in item:item[attr]=remap(item[attr])
            for attr in ('body_ids','result_body_ids'):
                if attr in item:item[attr]=ids(item[attr])
    hist=doc['document']['history']
    update(hist['features'],'id')
    hist['rollback_index']=N
    update(doc['body_features'],'feature_id')
    update(doc['body_appearances'],'body_id')
    comp=doc['assembly']['component_structure']
    for key in ['definitions','occurrences']:
        update(comp[key],'id')
        for v in comp[key]:
            v['name']='Body'+str(v['id'])+(' Part' if key=='definitions' else '')
    comp['next_component_id']=comp['next_occurrence_id']=N+1
    shown=doc['visibility']
    shown['hidden_body_ids']=ids(shown['hidden_body_ids'])
    for v in doc['views']:
        assert all((i in v['visible_body_ids'])==((i-2) in v['visible_body_ids'])for i in DROP)
        v['visible_body_ids']=ids(v['visible_body_ids'])
        update(v.get('part_offsets',[]),'body_id')
    return doc

def run():
    folder=D/'roller'
    folder.mkdir()
    dest=folder/'Roller-300-K15.limo'
    assert runtime_receipt()==BASE['runtime']
    doc=updated()
    info=dict(runtime=BASE['runtime'],prior=BASE['model'],files=selected(),script=ref(Path(__file__)),
              base=ref(D/'flush15.py'),features=N,views=BASE['views'],**{k:roles(k)for k in ('left','right','singles')})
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
            if int(i) not in (31,34,35,36,37,38):
                new=poses[str(remap(int(i)))]
                assert all(new[k]==v[k] for k in v if k not in ('name','id')),i
        info.update(model=ref(dest),poses=poses)
        save(folder/'views.json',info)
    read(BASE['model'])
    print('Saved K15 with',len(doc['views']),'views',flush=True)
    show(dest,folder,[(2,'drive'),(9,'bed'),(27,'lift'),(0,'whole')])

if __name__=='__main__':
    assert __debug__
    run()
