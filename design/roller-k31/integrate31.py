"""Fit revision. Relieve the front of both rails below the seam, keeping K30 seats."""
from chassis31 import *
from fit15 import Proof
import proof31

P = D/'integrated'
PRIOR = k.load(D/'parts/build.json')


def before():
    assert __debug__ and sources() == PRIOR['sources']
    k.read(PRIOR['model'])
    k.read(PRIOR['script'])
    for row in PRIOR['parts'].values():
        k.read(row['step'])
        k.read(row['stl'])
    for name, findings in [('fit', ['base vs Left','base vs Right']), ('drive', []), ('joints', [])]:
        test=k.load(D/(name+'.json'))
        assert test['model']==PRIOR['model'] and test['findings']==findings
        k.read(test['script'])
    return PRIOR['parts']


def correction(a, side):
    return a.box('Arm relief '+str(side),[23,min(31*side,45*side),80],[5,14,36.2])


def build():
    stock=before()
    P.mkdir()
    with k.NativeCadClient(timeout_seconds=150) as c:
        doc=k.native(PRIOR['model'])
        k.open_model(c,doc)
        a=h.ExactMaker(c)
        frame,arch=[stock[key]['body'] for key in ('base','arch')]
        a.ids={frame,arch}
        for side in (-1,1):
            a.combine(frame,correction(a,side),'cut')
        assert a.ids=={frame,arch}
        base=a.output(P,'base',frame,'assembly Z up')
        k.view(c,'04 Arm clearance',[frame],[220,69,-49],[0,0,95])
        c.call('recall_named_view',dict(name='01 Integrated lower'))
        model=P/'Chassis.limo'
        written=json.loads(a.save(model))
        assert written['views'][:3]==doc['views']
        poses=a.bodies()
    with k.NativeCadClient(timeout_seconds=180) as c:
        k.open_model(c,k.native(k.ref(model)))
        replay=json.loads(c.call('cad_project_model',{})['value'])
        for name in ('document','sketches','body_features','views','extrudes'):
            assert replay[name]==written[name],name
        assert k.Maker(c).bodies()==poses
    before()
    k.save(P/'build.json',dict(model=k.ref(model),replayed=True,script=k.ref(Path(__file__)),
           prior=PRIOR['model'],parts=dict(base=base,arch=stock['arch']),poses=poses,
           runtime=PRIOR['runtime'],features=len(written['document']['history']['features']),
           views=[v['name']for v in written['views']]))
    print('reopened revised lower',poses,flush=True)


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
        gate=g.positive(name+' exact window',correction(a,hand))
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
    for task in sys.argv[1:]:
        if task=='build':
            build()
        else:
            assert task=='clearance'
            run(task)
