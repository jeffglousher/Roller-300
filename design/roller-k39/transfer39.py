"""Bound the beam difference for transfer of the existing K38 motion checks."""
from drive39 import *
from fit15 import Proof
from proof17 import cylinder_z

K38=D.parent/'roller-k38'
EVIDENCE=['access','drive','lift','axles','lidpath','wheel','witness','joints','clearance']


def evidence():
    names=[K38/'review'/(name+'.json')for name in EVIDENCE]
    names+=[D.parent/'roller-k36'/name for name in ('service.json','order.json')]
    names+=[h.D/name for name in ('access.json','order.json','service.json')]
    refs=[k.ref(f) for f in names]
    for path in names:
        old=k.load(path)
        assert old['runtime']==BARE['runtime']
        assert old.get('status') in ('completed','findings') or old.get('restored')
        k.read(old['script'])
        for g in old.get('groups',[]):
            assert g['source_metrics_preserved']
    return refs


def run():
    out=F/'transfer.json'
    assert not out.exists()
    v=k.load(F/'views.json')
    doc=k.native(v['model'])
    stock=k.load(K38/'chassis/build.json')['parts']
    files=dict(beam=BEAM['step'],lower=stock['base']['step'],lid=LID['step'],
               wheel=BARE['files']['wheel'],small=OLDER['part'])
    assert LID['step']==stock['lid']['step']
    for i,n in [(31,'beam'),(32,'lid'),(53,'wheel')]:
        assert k.read(files[n])==base64.b64decode(doc['body_features'][i-1]['data_base64'])
    r=dict(model=v['model'],runtime=k.runtime_receipt(),script=k.ref(Path(__file__)),
           files=files,refs=evidence(),groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=200)as c:
            raw=c.call
            def exact(n,args):
                result=raw(n,args)
                if n=='sketch_begin':
                    raw('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            g=Proof(c,r,'Only two rail strips added relative to the integrated lower','beam lower')
            a=g.a
            diff=g.check('added rails','beam','lower',False,op='cut',ctrl=True)
            for s in (1,-1):
                z=a.box('Arm relief '+str(s),[23,31 if s==1 else -45,80],[5,14,36.2])
                g.positive('mask '+str(s),z)
                diff=g.check('bound '+str(s),diff,z,s==-1,op='cut',ctrl=s==1)
            g.preserved()
            g=Proof(c,r,'Wheel pull, vertical transfer, driver access and blocked lift','beam lid wheel small')
            a=g.a
            band=a.ring('Axial pull',246.2,0,129.95,220)
            a.combine(band,a.ring('Socket',50,0,124,220))
            g.positive('pull',band)
            rise=g.transform(band)
            a.combine(rise,a.box('Socket rise',[-25,124,123],[50,96,150]))
            a.combine(rise,a.box('Outer rise',[-123.1,129.95,123],[246.2,90.05,164]))
            g.positive('rise',rise)
            for name in ('wheel','small'):
                g.check(name+' in sweep',name,band,op='cut')
                g.check(name+' after pull',g.transform(name,y=70),band,op='cut')
                for s in (False,True):
                    lid=g.transform('lid',flip=s)
                    raised=g.transform(name,flip=s)
                    a.move(raised,[0,0,14])
                    g.check(name+' lid blocks '+str(s),raised,lid,False,ctrl=True)
            for s in (False,True):
                t=g.transform(band,flip=s)
                g.check('spin '+str(s),t,'beam')
                g.check('cap '+str(s),t,g.transform('lid',flip=s))
                g.check('lift '+str(s),g.transform(rise,flip=s),'beam')
            g.check('inward error',g.transform(band,y=-3),'lid',False,ctrl=True)
            for j,(x,y,z,_) in enumerate(h.STATIONS):
                tag='driver '+str(j)
                tool=cylinder_z(a,tag,9,z,300,x,y)
                a.combine(tool,cylinder_z(a,tag+' shaft',4,z-19.2,160,x,y))
                g.positive(tag,tool)
                g.check(tag+' lid',tool,'lid')
                g.check(tag+' beam',tool,'beam')
                g.check(tag+' other beam',g.transform(tool,flip=True),'beam')
                for n in ('wheel','small'):
                    g.check(tag+' '+n,tool,n)
            g.preserved()
        for group in r['groups']:
            assert group['source_metrics_preserved']
            for f in group['imports']:
                k.read(f['file'])
        k.read(r['model'])
        assert v['sources']==sources() and r['refs']==evidence()
        r['findings']=[t['label'] for g in r['groups']for t in g['native_boolean_ledger']
                      if t['empty_native_topology']!=g['expect_empty'][t['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(r['status'],r['findings'],[len(g['native_boolean_ledger'])for g in r['groups']],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(out,r)


if __name__=='__main__':
    run()
