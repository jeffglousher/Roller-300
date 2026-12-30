"""Make the K19 inspection model from released reference shapes and fit gauges only."""
from pathlib import Path
import base64,sys,tempfile,json
from fit import ROOT,D,NativeCadClient,Probe,read,ref,load,save,box,runtime_receipt,math
from common import view,replay
def build():
    fit=load(D/'fit.json')
    clash=load(D/'intersection.json')
    read(clash['fit'])
    for r in fit['sources']:read(r)
    refdoc=load(ROOT/'design/roller-k19/interface/interface.json')
    assert __debug__ and fit['runtime']==runtime_receipt()
    target=D/'K19-fit.limo'
    assert not target.exists()
    with NativeCadClient(timeout_seconds=130) as c, tempfile.TemporaryDirectory(dir=D) as tmp:
        m=Probe(c)
        m.ids=set()
        c.call('cad_set_document_name',{'name':'K19 electronics placement / interference review only'})
        def paint(b,n,rgb):
            c.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
               material_name='Fit check',brand='Roller',color_name=n,filament_type='Study',
               filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            return b
        c.call('solid_import_step',dict(file_name='K19 frame and lids.step',data_base64=base64.b64encode(read(refdoc['step'])).decode()))
        frame=paint(m.added(),'K19',(86,113,137))
        palette={'bank':(245,181,66),'C1_reservation':(140,105,182),'R09_union':(42,171,154),'G_reservation':(57,132,226)}
        def add(n,bounds):
            p,q=bounds
            return m.box(n,p,[round(y-x,3) for x,y in zip(p,q)])
        ids={n:paint(add(n,v),n,palette[n]) for n,v in fit['gauges'].items()}
        hits=[]
        for n in ('bank','C1_reservation'):
            g=add('Conflict '+n,fit['gauges'][n])
            m.combine(g,frame,'intersect',keep=True)
            hits.append(paint(g,'Interference '+n,(240,67,59) if n=='bank' else (164,47,100)))
            bb=box(next(b for b in m.bodies() if b['id']==g))
            assert all(math.dist(a,b)<.001 for a,b in zip(bb,clash['bounds'][n]['mm']))
        visible=[frame,*ids.values()]
        bare=[frame,ids['R09_union'],ids['G_reservation']]
        view(c,'01 Proposed volumes on K19',visible,[370,505,309],[6,0,107])
        view(c,'02 Power and processor spacing',bare,[344,388,171],[51,0,120])
        view(c,'03 Battery collision volumes below frame',[frame,*hits],[-270,390,-60],[0,0,80],{frame:[0,0,63]})
        view(c,'04 Front of battery and plug interference',hits,[82,114,125],[0,0,65])
        view(c,'05 Clearance along axle',visible,[0,540,115],[5,0,112])
        c.call('recall_named_view',dict(name='01 Proposed volumes on K19'))
        data=json.loads(c.call('cad_project_model',{})['value'])
        c.call('project_set_visibility',dict(hidden_body_ids=hits,hidden_sketch_names=[s['name'] for s in data['sketches']],hidden_datum_plane_ids=[]))
        temp=Path(tmp)/target.name
        m.save(temp)
        assert temp.stat().st_size<1400000
        c.call('cad_new_project',{})
        f=replay(c,temp)
        assert len(f['views'])==5 and len(m.bodies())==7
        with target.open('xb') as file:file.write(temp.read_bytes())
        save(D/'model.json',dict(script=ref(D/'model.py'),model=ref(target),source=ref(D/'intersection.json'),
               release=False,views=[v['name']for v in f['views']],features=len(f['document']['history']['features']),gauge_ids=ids,hit_ids=hits))
        print('Saved and replayed',target.name,target.stat().st_size)
if __name__=='__main__':
    if '--capture' in sys.argv:
        sys.path.insert(0,str(ROOT/'electronics/hub-r07/dock'))
        import snap
        snap.run(D,'model.json',{1:'placement',3:'overlaps'})
    else:build()
