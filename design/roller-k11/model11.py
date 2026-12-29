"""Install the K11 source solids in a separate native assembly with the existing views."""
from k11 import *
import base64,zipfile

def build(folder):
    folder.mkdir()
    dest=folder/'Roller-300-K11.limo'
    source=load(K10/'review/views.json')
    choices=selected()
    assert source['runtime']==runtime_receipt()
    read(source['model'])
    with zipfile.ZipFile(ROOT/source['model']['path']) as z:
        doc=json.loads(z.read('model.json'))
    groups={k:source[k] for k in ('left','right','singles')}
    labels=source['left']|source['singles']
    info=dict(runtime=source['runtime'],files=choices,prior=source['model'],script=ref(Path(__file__)),**groups)
    for k,v in parts().items():
        i=labels[k]
        feat=doc['body_features'][i-1]
        assert feat['body_id']==i and base64.b64decode(feat['data_base64'])==read(source['files'][k])
        feat.update(file_name='K11 '+k+'.step',data_base64=base64.b64encode(read(v['step'])).decode())
    with NativeCadClient(timeout_seconds=220)as c:
        result=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not result['scene']['errors'] and len(result['document']['features'])==55
        del result
        # The trial comes first when the file opens. Native view 01 retains the full wheels.
        c.call('recall_named_view',dict(name='03 Center plane cut'))
        a=Maker(c)
        written=json.loads(a.save(dest))
        assert written['views']==doc['views'] and written['body_features']==doc['body_features']
        assert written['document']==doc['document']
        c.call('cad_new_project',{})
        replay(c,dest)
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==55 and all(v['triangle_count'] for v in poses.values())
        for i,v in source['poses'].items():
            if int(i) not in (5,6,7,8,31,38):assert poses[i]==v
        for i in (5,6,7,8):
            print(i,poses[str(i)]['bbox_min'],poses[str(i)]['bbox_max'])
        info.update(model=ref(dest),poses=poses,views=[v['name']for v in doc['views']],features=55)
        save(folder/'views.json',info)
    read(source['model'])
    show(dest,folder,[(2,'drive'),(4,'lift'),(9,'cut'),(0,'whole')])

def section(folder):
    folder.mkdir()
    model=folder/'Stop-section.limo'
    r=dict(files=selected(),ids={},script=ref(Path(__file__)),runtime=runtime_receipt())
    with NativeCadClient(timeout_seconds=140)as c:
        c.call('cad_new_project',{})
        a=Maker(c)
        colors={'frame-coupon':(43,155,155),'receiver':(248,178,45),'donor':(255,112,29),
                'servo':(78,98,130),'cushion_contact':(229,86,133)}
        COLORS.update(colors)
        for k in colors:
            v=r['files'][k]
            read(v)
            b=a.import_ref(k,ROOT/v['path'])
            # Clip a local region. Cut at X=+10 to reveal the stop pad.
            a.combine(b,a.box(k+' cut',[-22,39,99],[22 if k!='frame-coupon' else 32,40,46]),'intersect')
            r['ids'][k]=b
            decorate(c,k,b)
        ids=list(r['ids'].values())
        view(c,'01 Hub and fixed stops',ids,[100,59,122],[0,59,122])
        view(c,'02 View from below',ids,[78,98,82],[0,59,118])
        view(c,'03 Housing lands',ids,[85,100,164],[0,60,123],{r['ids']['receiver']:[0,17,0]})
        view(c,'04 Service limit',ids,[100,59,122],[0,59,122],{r['ids']['receiver']:[0,-.60,0]})
        c.call('recall_named_view',dict(name='01 Hub and fixed stops'))
        doc=json.loads(a.save(model))
        r.update(model=ref(model),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
        c.call('cad_new_project',{})
        replay(c,model)
        assert set(ids)=={v['id']for v in a.bodies()if v['triangle_count']}
        save(folder/'views.json',r)
    show(model,folder,[(0,'gap'),(1,'below'),(2,'split'),(3,'limit')])

if __name__=='__main__':
    assert __debug__
    {'review':build,'section':section}[sys.argv[1]](D/'release'/sys.argv[1])
