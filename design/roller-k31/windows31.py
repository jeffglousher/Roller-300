"""Independent retest of the K31 plate relief with unique gauge names."""
from integrate31 import P, k, before, PRIOR, sources, D, correction, Proof, Path, h

def replace(c,r):
    g=Proof(c,r,'Only the two arm windows have changed','base uncut frame Left Right slot pack')
    a=g.a
    g.check('subset','base','uncut',op='cut')
    remaining=g.check('removed','uncut','base',False,op='cut',ctrl=True)
    remaining=g.check('north window alone',remaining,correction(a,-1),False,op='cut',ctrl=True)
    g.check('bounded by windows',remaining,correction(a,1),op='cut')
    for name in ('slot','pack','Left','Right'):
        g.check('fits '+name,'base',name)
    for hand,name in [(1,'Left'),(-1,'Right')]:
        g.check('old rail hits '+name,'frame',name,False,ctrl=True)
        for x in (-.9,-1.1):
            g.check(name+' inward '+str(x),'base',g.transform(name,x=x),x> -1,ctrl=x< -1)
        # Entire inboard window must remain free from below as the arm rises.
        gate=g.positive(name+' exact window',a.box('Opening '+name,[23,31 if hand==1 else -45,80],[5,14,36.2]))
        g.check(name+' open',gate,'base')
        corridor=a.box('Descent '+name,[23,31 if hand==1 else -45,0],[5,14,116.19])
        g.check(name+' foot to top',corridor,'base')
        g.check(name+' verify lip',g.transform(name,y=hand*1.2),'base',False,ctrl=True)
    g.preserved()


def run(name):
    stock=before()
    current=k.load(P/'build.json')
    path=P/(name+'.json')
    assert not path.exists()
    files=sources()|dict(base=current['parts']['base']['step'],arch=stock['arch']['step'],uncut=stock['base']['step'])
    r=dict(runtime=k.runtime_receipt(),files=files,script=k.ref(Path(__file__)),model=current['model'],
           groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=190) as c:
            original=c.call
            def exact(n,args):
                result=original(n,args)
                if n=='sketch_begin':
                    original('sketch_set_grid_snap',dict(enabled=False))
                return result
            c.call=exact
            replace(c,r)
        for ref in [*files.values(),r['model'],r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[row['label']for row in g['native_boolean_ledger']
                       if row['empty_native_topology'] != g['expect_empty'][row['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(name,len(g['native_boolean_ledger']),r['status'],r['findings'],flush=True)
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    run('recheck')
