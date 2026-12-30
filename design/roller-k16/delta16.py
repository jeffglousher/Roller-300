"""Relate the stepped lid to the earlier swept envelopes. Require removal only at six recesses."""
from review16 import *
from fit15 import Proof
def run():
    dest=D/'difference.json'
    assert __debug__ and not dest.exists() and runtime_receipt()==BASE['runtime']
    info=load(D/'review/views.json')
    early=load(D/'roller/views.json')
    assert info['files']==selected() and info['files']==early['files']|{'cap':selected()['cap']}
    r=dict(runtime=BASE['runtime'],files=selected()|{'early':early['files']['cap']},
        source=ref(Path(__file__)),model=info['model'],prior=early['model'],groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            g=Proof(c,r,'Only six shallow recess cuts','cap early bearing1 bearing2 servo')
            a=g.a
            g.check('no additions','cap','early',op='cut')
            diff=g.check('removed stock','early','cap',False,op='cut',ctrl=True)
            g.positive('removed material',diff)
            remainder=g.transform(diff)
            for i,(x,y,z,_) in enumerate(STATIONS):
                window=a.box('Recess limit '+str(i),[x-2.301,y-5.301,z-.401],[4.602,10.602,.402])
                g.check('removed at '+str(i),diff,window,False,ctrl=True)
                remainder=g.check('other cuts after '+str(i),remainder,window,i==5,op='cut',ctrl=i<5)
                # Both washer support strips fit within the nominal 9 mm washer.
                for j,dx in enumerate([-3.75,2.5]):
                    pad=a.box('Pad '+str((i,j)),[x+dx,y-1.8,z-1],[1.25,3.6,1])
                    g.positive('pad '+str((i,j)),pad)
                    g.check('intact '+str((i,j)),pad,'cap',op='cut')
            for key in ['bearing1','bearing2','servo']:
                t=g.transform(key)
                a.move(t,[0,0,.14])
                g.check('reject rise '+key,t,'cap',False,ctrl=True)
            g.preserved()
        for v in [*r['files'].values(),r['model'],r['prior']]:read(v)
        r['findings']=[x['label']for g in r['groups']for x in g['native_boolean_ledger']if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(r['status'],r['findings'])
    except BaseException as e:
        r['error']=repr(e)[:380]
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
