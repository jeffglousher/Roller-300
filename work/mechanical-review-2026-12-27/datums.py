"""Determine bed face on the exact donor and inspect the receiver's nominal nut seat."""
from pathlib import Path
import json
from screen import (HERE, WORK, PROOF, BASE, sources, sha, Layout, NativeCadClient, runtime_receipt, Audit)
from slice_review import MATRICES

out=HERE/'datums.json'
assert not out.exists()
r=dict(inputs=sources(),runtime=runtime_receipt(),script=sha(Path(__file__).read_bytes()),
       native_boolean_ledger=[],status='working',release=False)
def save():
    out.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8')

try:
    with NativeCadClient(timeout_seconds=90) as cad:
        a=Layout(cad)
        q=Audit(cad,r)
        q.metrics()
        def part(key):
            f=json.loads(PROOF.read_bytes())['print_parts'][key]['step']
            data=(WORK/f['file']).read_bytes()
            assert sha(data)==f['sha256']
            return q.import_step(key,data,dict(path=f['file'],sha256=f['sha256']))
        def probe(label,x,y,op='intersect',expected=None):
            q.metrics()
            row=q.boolean(x,y,op,label)
            print('empty' if row['empty_native_topology'] else 'SOLID', label,flush=True)
            save()
            if expected is not None:
                assert expected==row['empty_native_topology']
            a.ids=set(q.ids)
            return row['scratch_body_id']

        donor=part('donor-servo-adapter')
        receiver=part('ramped-receiver')
        r['imports']=q.imports
        initial=q.metrics()
        r['donor']=initial[donor]
        probe('positive adapter',donor,donor,expected=False)
        probe('negative adapter vs receiver in unrelated source coordinates',donor,receiver,expected=True)
        for label,y,di,do in [('minimum Y',129.49,9.4,10.1),('maximum Y',152.29,11.9,12.1)]:
            sl=a.box(label+' end section',[-16,y,-16],[32,.12,32])
            end=probe(label+' first tenth',donor,sl,expected=False)
            mask=a.ring(label+' witness at radius 10.5',1,0,y-.1,y+.3,(10.5,0))
            probe(label+' at radius 10.5 along X',end,mask,expected=label=='minimum Y')
            if label=='minimum Y':
                box=a.box('Peg cross section limit',[-7.001,129.4,-7.001],[14.002,.4,14.002])
                probe('peg inside square',end,box,'cut',True)
                pin=a.ring('Check flat at 6.8',.2,0,129.4,129.8,(6.8,0))
                probe('peg material at flat',end,pin,expected=False)
            else:
                ring=a.ring('Round spline end cover',24.01,0,152.2,152.6,(0,0))
                probe('spline end inside round cover',end,ring,'cut',True)
                band=a.ring('Continuous round land diameter 8 to 23.8',23.8,8,152.31,152.39,(0,0))
                probe('uninterrupted first-layer annulus',band,end,'cut',True)
        probe('positive receiver',receiver,receiver,expected=False)
        for y in [74.4,74.6,74.7,75.3,75.6]:
            mask=a.hexagonal('Flat face extent '+str(y),10,y-.02,y)
            probe('flat AF10 witness at '+str(y),mask,receiver)
        final=q.metrics()
        assert all(final[k]==v for k,v in initial.items())
        trials=json.loads((BASE/'offline-slicing.json').read_bytes())['parts'][:2]
        r['poses']=[dict(transform=MATRICES[x['orientation']],orientation=x['orientation'],
                         flagged=x['toolpaths']['flagged_layers'],support_moves=x['toolpaths']['support_xy_moves'],
                         bed='round end down, peg up' if MATRICES[x['orientation']][5]==-1 else 'peg down')
                    for x in trials]
        assert r['poses'][0]['transform']==[1,0,0,0,0,-1,0,1,0]
        assert r['poses'][0]['flagged']=={'Overhang wall':[19]}
        assert r['poses'][1]['flagged']=={'Overhang wall':[59,84]}
    assert sources()==r['inputs'] and r['runtime']==runtime_receipt()
    r.update(sources_preserved=True,status='datum checked')
except BaseException as exc:
    r.update(status='incomplete',error=repr(exc)[:600])
    raise
finally:
    save()

