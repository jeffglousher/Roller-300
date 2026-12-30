"""Review copy for drive trials. Keep the original 29 drive views and identical K21 drive features."""
from plate23 import *
from scan21 import candidates
F=D/'review'
dest=F/'Roller-300-K23.limo'
L,R=K['left'],K['right']
one=sorted(set(L.values())|{34})
two=sorted(set(L.values())|set(R.values())|{31})
rim={L[k]for k in ('wheel','tread_contact','rim-ring','trim.0','trim.1','trim.2','trim.3')}
pull=rim|{L['liner_contact']}

def main():
    F.mkdir()
    doc=native(BASE['model'])
    old=native(K['model'])
    doc['body_features']=old['body_features'][:51]
    assert doc['views']==old['views'][:29] and doc['views'][0]['visible_body_ids']==two
    assert runtime_receipt()==K['runtime']
    r=dict(runtime=K['runtime'],prior=K['model'],source=ref(K21/'review/views.json'),script=ref(Path(__file__)),
           features=51,one=one,two=two,inputs=[ref(D/'roll.json'),ref(K21/'scan.json')])
    with NativeCadClient(timeout_seconds=240)as c:
        rsp=c.call('cad_load_project_model',dict(model_json=json.dumps(doc,separators=(',',':'))))
        assert not rsp['scene']['errors'] and len(rsp['document']['features'])==51
        a=Maker(c)
        a.ids=set(range(1,52))
        view(c,'30 Full wheel on production cut',one,[-320,-220,245],[0,93,122])
        view(c,'31 Inboard and lid',one,[335,-135,312],[0,95,127])
        view(c,'32 Complete wheel withdrawn',sorted(set(one)-{48,50}),[475,-105,253],[0,124,123],{i:[0,70,0] for i in sorted(pull)})
        view(c,'33 Two drives bare',two,[-590,280,291],[0,0,123])
        view(c,'34 Carrier transfer',sorted(set(two)-set(range(17,31))),[286,227,284],[0,0,122])
        view(c,'35 Retaining ring and lock',one,[-189,503,201],[0,102,123])
        view(c,'36 Before wheel',sorted(set(one)-pull-{48,50}),[-157,256,225],[0,70,121])
        c.call('recall_named_view',dict(name='30 Full wheel on production cut'))
        written=json.loads(a.save(dest))
        for key in ('body_features','document','body_appearances','assembly'):assert written[key]==doc[key],key
        assert written['views'][:29]==doc['views'] and len(written['views'])==36
        assert c.call('cad_interface',dict(action='summary'))['scene_errors']==0
        poses={str(v['id']):v for v in a.bodies()}
        assert len(poses)==51 and all(v==K['poses'][i]for i,v in poses.items())
        r.update(model=ref(dest),poses=poses,views=[v['name']for v in written['views']])
        save(F/'views.json',r)
    read(K['model'])
    print(r['features'],len(r['views']),flush=True)
def capture():show(dest,F,[(29,'one'),(32,'both'),(31,'pull'),(35,'drive'),(34,'outside')])
if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--capture']:capture()
    else:main()
