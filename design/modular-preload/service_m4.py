"""M4 straight withdrawal in both directions. Historical rigid boundaries only."""
from final_check import *
from paths_retry import surrounding

def run_service(dest):
    assert __debug__ and not dest.exists()
    r=job(__file__)|dict(groups=[],library=ref(OUT/'final_check.py'),references={})
    try:
        with NativeCadClient(timeout_seconds=130) as c:
            g=Group(c,r,'M4 outward travel, whole support and revised guides',
                'spine carrier bridge servo opposite donor receiver cushion_contact liner_contact cap capbolt axle ear hold')
            a=g.a
            # Cover every intermediate position by extruding each constant section to its far end.
            cart=a.ring('Cup',81,0,80.8,192)
            for j in (1,3,5):
                a.combine(cart,a.ring('Tie tip '+str(j),4,0,76,82+64,polar(35.8,j)))
            a.combine(cart,a.box('Shoe',[-27.1,70,62],[54.2,122,30]))
            a.combine(cart,a.ring('Receiver',43,0,56.3,212))
            a.combine(cart,a.ring('M4 reinforcement',83.4,0,122.2,192))
            g.positive('full cartridge',cart)
            for k in 'carrier cap capbolt receiver cushion_contact liner_contact axle'.split():
                g.check(k+' within cartridge',k,cart,op='cut')
            motor=a.box('Motor travel',[-19.1,10,62],[38.2,170,84])
            a.combine(motor,a.box('Wide shoe',[-21.1,10,62],[42.2,170,10.1]))
            a.combine(motor,a.box('Motor back',[-10.5,6,84.75],[21,118,57]))
            g.positive('full motor',motor)
            for k in ('servo','bridge','donor','ear'):g.check(k+' within motor',k,motor,op='cut')
            g.check('right case within motor','opposite',g.transform(motor,flip=True),op='cut')
            for k,raw in surrounding():
                g.ids[k]=import_part(g.q,k,raw)
                r['references'][k]=dict(sha256=sha(raw))
                g.positive(k,k)
            for label,case,other in [('left','servo','opposite'),('right','opposite','servo')]:
                def side(k):return k if label=='left' else g.transform(k,flip=True)
                p,m=side(cart),side(motor)
                for k in ('spine',other,*r['references']):
                    g.check(label+' motor vs '+k,m,k)
                    g.check(label+' cartridge vs '+k,p,k)
                g.check(label+' cartridge vs local servo',p,case)
                for k in ('bridge','hold'):g.check(label+' cartridge vs '+k,p,side(k))
                for k in ('bridge','carrier'):
                    g.check(label+' reject inward '+k,side(g.transform(k,y=-.5)),'spine',False,ctrl=True)
            # The wheel journal is inside the cartridge cover. The entire remaining
            # wheel assembly moves outward from abs Y >=108.4. Bound all fixed items.
            zone=g.positive('outside',a.box('Wheel travel',[-125,108.4,-2],[250,105,250]))
            for side in ('left','right'):
                p=zone if side=='left'else g.transform(zone,flip=True)
                for k in ('spine','servo','opposite',*r['references']):g.check(side+' outside vs '+k,p,k)
        confirm(r)
        assert r['references']=={k:dict(sha256=sha(raw))for k,raw in surrounding()}
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']
            if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings' if r['unexpected'] else 'screen passed'
        print(r['status'],r['unexpected'])
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:600])
        raise
    finally:save(dest,r)
if __name__=='__main__':run_service(OUT/sys.argv[1])
