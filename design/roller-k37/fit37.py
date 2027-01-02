"""Only the two tires are new. Replay old poses and test all new close pairs."""
import copy
from tire37 import k,h,w,D,F,T,V,stock
from coupon34 import Proof


def scan(c, r):
    views = k.load(F/'views.json')
    p = {int(i):m for i,m in views['metrics'].items()}
    src = k.crop(k.native(views['model']), set(p))
    assert all(p[int(i)]==m for i,m in V['metrics'].items())
    pairs = {pair for pair in k.candidates(set(p),p,.501) if max(pair)>54}
    plan = sorted(pairs | {(i,i) for pair in pairs for i in pair})
    test = copy.deepcopy(src)
    probes = {k.probe(test,n,a,b):(a,b) for n,(a,b) in enumerate(plan)}
    scene,met = k.replay(c,test,p)
    assert set(met)==set(p)|set(probes)
    for i,(a,b) in probes.items():
        info = k.topology_receipt(scene[i],i)
        hit = not info['empty_native_topology']
        assert (met[i]['triangle_count']>0)==(met[i]['vertex_count']>0)==hit
        r['rows'].append(dict(pair=[a,b],metrics=met[i],**info))
        assert (a==b)==hit,(a,b)
    assert set(k.replay(c,src,p)[1])==set(p)
    r['restored'] = True
    print('New static pairs',len(pairs),'plus controls',len(plan)-len(pairs),flush=True)


def service(c,r):
    g = Proof(c,r,'Tire retention and wheel service','free seat bare frame cap')
    a = g.a
    for side,sign in [('near',1),('far',-1)]:
        def orient(body):
            return body if sign==1 else g.transform(body,flip=True)
        bare, seated = orient('bare'),orient('seat')
        # The rigid print intentionally cannot slide over the rim.
        g.check(side+' free ring needs stretch',orient('free'),bare,False,ctrl=True)
        g.check(side+' nominal seated',seated,bare)
        for shift in (-.2,.2,-.45,.45):
            ok = abs(shift)<.25
            g.check(side+' shift '+str(shift),g.transform(seated,y=shift*sign),bare,ok,ctrl=not ok)
    # Relaxed tire to rim is a bench operation. Confirm straight insertion
    # of a dilation gauge with both lips expanded over the entire wheel.
    expanded = a.ring('Stretched over rim',252,246.4,119,201)
    g.positive('dilated gauge',expanded)
    g.check('dilated lip clears',expanded,'bare')
    g.check('opposite dilated lip clears',g.transform(expanded,flip=True),g.transform('bare',flip=True))
    # Simultaneous spin and pull to +70 mm plus 1 mm axial and 0.8 radial reserve.
    sweep = a.ring('Mounted band travel',250,241,127.75,213)
    g.positive('tire stroke',sweep)
    g.check('seated tire contained','seat',sweep,op='cut')
    far = g.transform(sweep,flip=True)
    g.check('frame',sweep,'frame')
    g.check('opposite frame',far,'frame')
    g.check('cap',sweep,'cap')
    g.check('opposite cap',far,g.transform('cap',flip=True))
    tool = a.box('Pin and fork',[-62.2,141.3,113.8],[141.1,5.4,18.4])
    g.positive('release',tool)
    g.check('pin',sweep,tool)
    g.check('opposite pin',far,g.transform(tool,flip=True))
    for j,(x,y,z,seat) in enumerate(h.STATIONS):
        bit = k.old.cylinder_z(a,'Long driver '+str(j),9,z,300,x,y)
        g.positive('driver '+str(j),bit)
        g.check('driver '+str(j),sweep,bit)
        g.check('opposite driver '+str(j),far,g.transform(bit,flip=True))
    g.preserved()


def run():
    dest = D/'fit.json'
    assert __debug__ and not dest.exists()
    s = stock()
    v = k.load(F/'views.json')
    prev = k.load(w.D/'service.json')
    r = dict(script=k.ref(D/'fit37.py'),model=v['model'],views=k.ref(F/'views.json'),
             prior=[k.ref(w.F/'scan.json'), k.ref(w.D/'service.json'), k.ref(w.D/'order.json')],
             runtime=k.runtime_receipt(), rows=[], groups=[],status='started', restored=False,
             files=dict(free=s['print_part']['step'],seat=s['contact']['step'],
                        **{n:prev['files'][n] for n in ('bare','frame','cap')}))
    assert v['runtime']==r['runtime']==V['runtime'] and v['contact']==r['files']['seat']
    assert v['source']==V['model'] and r['files']['bare']==s['sources']['wheel']
    try:
        with k.NativeCadClient(timeout_seconds=210) as c:
            scan(c,r)
            service(c,r)
        for ref in [r['model'],r['views'],*r['prior'],*r['files'].values()]:
            k.read(ref)
        g, = r['groups']
        assert g['source_metrics_preserved']
        flags = [x['label'] for x in g['native_boolean_ledger']
                 if x['empty_native_topology']!=g['expect_empty'][x['label']]]
        assert not flags,flags
        r['status']='completed'
        print(len(g['native_boolean_ledger']),len(g['controls']))
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:320])
        raise
    finally:
        k.save(dest,r)


if __name__ == '__main__':
    run()
