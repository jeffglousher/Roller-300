"""Check stationary bench hardware and axial separation. Remove straps for service."""
from fixture import *

def check(c,r):
    inputs=r['files']|r['stock']
    g=Group(c,dict(groups=r['groups'],files=inputs),'Stationary bench clearances',
            'plate strap fastener-space spine servo bridge donor receiver carrier cap hold ear')
    a=g.a
    def translate(name,v):
        if not any(v):return name
        g.sync()
        b=shifted(c,a,g.pick(name),v)
        g.sync()
        return b
    g.check('plate/spine','plate','spine')
    for j,pos in enumerate(layout()['hold']):
        head=translate('hold',pos)
        g.check('button '+str(j),head,'plate')
        x,y=14+pos[0],17+pos[1]
        tool=g.positive('tool '+str(j),cylinder_z(a,'Driver '+str(j),10,10,54,x,y))
        g.check('underside '+str(j),tool,'plate')
    # Show why the underside relief is required.
    unrelieved=g.positive('flat bench',a.box('No clearance',[-75,-122,42],[150,287,12]))
    g.check('reject flat seating',unrelieved,'hold',False,ctrl=True)
    rotor=g.positive('rotating cover',a.ring('Coupling cover',42,0,44,149))
    g.check('donor contained','donor',rotor,op='cut')
    g.check('receiver contained','receiver',rotor,op='cut')
    g.check('plate vs rotor','plate',rotor)
    straps=[]
    for i,pos in enumerate(layout()['strap']):
        strap=translate('strap',pos)
        straps.append(strap)
        for k in 'spine servo bridge donor receiver carrier cap ear'.split():
            g.check('strap '+str(i)+' vs '+k,strap,k)
        g.check('strap '+str(i)+' vs rotor',strap,rotor)
        # Prove solid rail and strap material meeting across the full two bearing bands.
        for x in (-31,22):
            label=str((x,i))
            contact=a.box('Band '+label,[x,43+pos[1],68],[9,14,1])
            g.positive('band '+label,contact)
            g.check('rail '+label,contact,'spine',op='cut')
            g.check('strap backing '+label,translate(contact,(0,0,1)),strap,op='cut')
    for j,pos in enumerate(layout()['fastener-space']):
        b=translate('fastener-space',pos)
        for k in ('plate','spine','carrier'):
            g.check('clamp '+str(j)+' vs '+k,b,k)
        g.check('clamp '+str(j)+' vs strap',b,straps[j//2])
    g.check('reject strap below rail',translate('strap',(0,0,-.1)),'spine',False,ctrl=True)

def main(dest):
    assert __debug__ and not dest.exists()
    r=start(__file__)|dict(groups=[],stock=stock())
    r['inputs']+=[ref(BENCH/'fixture.py'),ref(BENCH/'stock/build.json')]
    try:
        with NativeCadClient(timeout_seconds=140) as c:check(c,r)
        preserve(r)
        assert r['stock']==stock()
        for v in r['stock'].values():read(v)
        r['unexpected']=[v['label']for g in r['groups']for v in g['native_boolean_ledger']
                        if v['empty_native_topology']!=g['expect_empty'][v['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:400])
        raise
    finally:save(dest,r)
if __name__=='__main__':main(BENCH/'fixture-fit.json')
