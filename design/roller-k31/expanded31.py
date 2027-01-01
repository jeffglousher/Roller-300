"""Check the two gauge hits using the actual board embedded in the read-only S05 assembly."""
import base64
from integrate31 import *


def exact(c,r):
    src=k.native(S05['model'])
    solid,=[f for f in src['body_features']if f.get('body_id')==507]
    moves=[f for f in src['body_features']if 507 in f.get('body_ids',[])]
    assert len(moves)==2 and not any(m['copy']for m in moves)
    raw=base64.b64decode(solid['data_base64'])
    r.update(payload=k.sha(raw),moves=moves)
    g=Proof(c,r,'Board and rectangular gauge on the same installed arms','Left Right board')
    a=g.a
    c.call('solid_import_step',dict(file_name=solid['file_name'],data_base64=solid['data_base64']))
    b=a.added()
    for move in moves:
        c.call('solid_move_copy',dict(body_ids=[b],copy=False,**{n:move[n]for n in ('rotation','translation','pivot')}))
    pose=g.sync()[b]
    r['board_metrics']=pose
    for key,target in zip(('bbox_min','bbox_max'),S05['poses']['G PCB'],strict=True):
        assert math.dist(pose[key],target)<.002,(key,pose[key],target)
    g.positive('real board',b)
    expanded=g.positive('offset gauge',a.box('Offset gauge',[44.75,-34.25,85.855],[56.50,86.50,17.097]))
    g.check('actual board inside offset gauge',b,expanded,op='cut')
    spot=g.positive('board sample',a.box('Board sample',[70,0,94],[5,5,12]))
    g.check('sample within board footprint',b,spot,False,ctrl=True)
    a.move(spot,[0,0,12])
    g.check('sample above board',b,spot)
    for name in ('Left','Right'):
        g.check(name+' rectangular proxy obstructed',name,'board',False,ctrl=True)
        g.check(name+' as installed',name,b)
    g.preserved()
    assert g.sync()[b]==pose


if __name__=='__main__':
    path=P/'expanded.json'
    assert __debug__ and not path.exists()
    files={n:q for n,q in sources().items() if n in ('Left','Right')}|dict(board=k.ref(F/'board.step'))
    r=dict(runtime=k.runtime_receipt(),files=files,script=k.ref(Path(__file__)),model=S05['model'],groups=[],status='started')
    try:
        k.read(r['model'])
        with k.NativeCadClient(timeout_seconds=240) as c:
            exact(c,r)
        for ref in [*files.values(),r['model'],r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[row['label']for row in g['native_boolean_ledger']
                       if row['empty_native_topology'] != g['expect_empty'][row['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(len(g['native_boolean_ledger']),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,r)
