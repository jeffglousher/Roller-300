"""Check all native faces by supporting surface and incident edges, independent of triangulation."""
from assembly19 import *
from collections import Counter

def v(p):return tuple(p[k]for k in 'xyz')if isinstance(p,dict)else tuple(p)
def rnd(coords):return tuple(round(x,5)+0. for x in coords)
def line(p,axis):
    q,d=v(p),v(axis)
    return rnd(q[i]-sum(x*y for x,y in zip(q,d))*d[i] for i in range(3))
def edge(e):
    pts=tuple(rnd(v(p)) for p in e['points'])
    if e['circle']:
        circ=e['circle']
        n=rnd(v(circ['normal']))
        return ('arc',rnd(v(circ['center'])),round(circ['radius'],5),min(n,rnd(-x for x in n)),circ['closed'],min(pts,pts[::-1]))
    assert len(pts)==2
    return ('line',min(pts,pts[::-1]))
def rows(b):
    edges={e['key']:edge(e) for e in b['edges']}
    faces=[]
    for f in b['faces']:
        if f['plane']:
            p=f['plane']
            n=v(p['normal'])
            surf=('plane',rnd(n),round(sum(x*y for x,y in zip(n,v(p['origin']))),5)+0.)
        else:
            p=f['cylinder']
            assert p is not None
            n=rnd(v(p['axis']))
            surf=('cylinder',line(p['origin'],p['axis']),min(n,rnd(-x for x in n)),round(p['radius'],5))
        faces.append((surf,tuple(sorted(edges[k] for k in f['edge_keys']))))
    return list(edges.values()),faces

def main():
    assert __debug__ and runtime_receipt()==BASE['runtime']
    src=load(D/'final/views.json')
    report=load(D/'interface/interface.json')
    out=D/'interface/compare.json'
    assert src['model']==report['model'] and not out.exists()
    read(report['model'])
    read(report['step'])
    r=dict(runtime=BASE['runtime'],source=ref(Path(__file__)),parent=ref(D/'interface/interface.json'),
           model=src['model'],step=report['step'],decimals_mm=5)
    with NativeCadClient(timeout_seconds=230)as c:
        replay(c,ROOT/src['model']['path'])
        a=Maker(c)
        before=a.bodies()
        bodies=[b for b in c.call('solid_scene',{})['bodies'] if b['id'] in (31,32,33)]
        assert {b['id'] for b in bodies}=={31,32,33}
        expected=[rows(b) for b in bodies]
        assert a.bodies()==before
        c.call('cad_new_project',{})
        a=Maker(c)
        i=a.import_ref('Check',ROOT/report['step']['path'])
        b,=c.call('solid_scene',{})['bodies']
        assert b['id']==i
        found=rows(b)
        for ix,name in enumerate(('edges','faces')):
            refset=Counter(y for block in expected for y in block[ix])
            actual=Counter(found[ix])
            if refset!=actual:
                print(name,'diff',sum((refset-actual).values()))
                print(str(next(iter(refset-actual),None))[:320])
                print(str(next(iter(actual-refset),None))[:320])
            r[name]=dict(total=sum(refset.values()),match=actual==refset,
                         source_hash=sha(json.dumps(sorted(refset.elements())).encode()),
                         output_hash=sha(json.dumps(sorted(actual.elements())).encode()))
        assert all(r[k]['match'] for k in ('edges','faces'))
        assert a.bodies()==report['native_reimport']
    read(report['model'])
    read(report['step'])
    save(out,r)
    print(r['edges'],r['faces'])
if __name__=='__main__':main()
