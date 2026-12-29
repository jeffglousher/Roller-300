"""Hide construction sketches in review copies. Preserve all geometry and existing views."""
from base9 import *
def refine(folder):
    section=folder.name=='section'
    src=D/('cut/Bearing-section.limo' if section else 'shaft/shaft.limo')
    folder.mkdir()
    report=folder/'views.json'
    path=folder/('K9-bearing-section.limo' if section else 'K9-hub.limo')
    r=receipt(__file__)|dict(inputs=[ref(src),ref(D/'base9.py')],files=selected9())
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            c.call('cad_new_project',{})
            old=replay(c,src)
            ids=[s['name']for s in old['sketches']]
            a=Maker(c)
            if not section:
                part=load(D/'shaft/build.json')['parts']
                for k,name in [('receiver','02 Full drive'),('gauge','03 Bearing gauge')]:
                    b=part[k]['body']
                    decorate(c,'receiver',b)
                    view(c,name,[b],[110,154,175],[0,105,123])
                c.call('recall_named_view',dict(name='02 Full drive'))
            vis=json.loads(c.call('cad_project_model',{})['value'])['visibility']
            c.call('project_set_visibility',vis|dict(hidden_sketch_names=ids))
            doc=json.loads(a.save(path))
            assert old['document']['history']==doc['document']['history']
            assert old['views']==doc['views'][:len(old['views'])]
            assert set(ids)==set(doc['visibility']['hidden_sketch_names'])
            r.update(model=ref(path),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
            c.call('cad_new_project',{})
            replay(c,path)
        finish(r)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:450])
        raise
    finally:save(report,r)
    show(path,folder,[(0,'section'),(1,'perspective'),(3,'housing'),(4,'rotor')] if section else [(1,'shaft'),(2,'gauge')])
if __name__=='__main__':refine(D/sys.argv[1])
