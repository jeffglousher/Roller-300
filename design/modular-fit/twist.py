"""Bracket unloaded reversal play at coaxial alignment using the exact imported peg."""
from inspect_fit import *

def run(path):
    assert not path.exists() and __debug__
    r=stamp()|dict(script=ref(Path(__file__)),files=inputs(),native_boolean_ledger=[],expect_empty={},limits={},status='running')
    def test(label,b,t,empty):
        row=q.boolean(b,t,'intersect',label)
        r['expect_empty'][label]=empty
        print(label,row['empty_native_topology'],flush=True)
        save(path,r)
        assert row['empty_native_topology']==empty,label
    with NativeCadClient(timeout_seconds=120) as c:
        c.call('cad_new_project',{})
        q=Audit(c,r)
        q.metrics()
        a=Maker(c)
        parts={}
        for k in ('donor','receiver','new_receiver'):
            v=r['files'][k]
            b=parts[k]=q.import_step(k,read(v),v)
            test('positive '+k,b,b,False)
        r['imports']=q.imports
        for k,gap in [('receiver',.2),('new_receiver',.4)]:
            angle=math.asin((6+gap)/(6*math.sqrt(2)))-math.pi/4
            theta=math.degrees(angle)
            r['limits'][k]=dict(deg_each=theta,deg_full=theta*2,rim_arc_mm=246*angle)
            for sign in (-1,1):
                for angle_deg in (math.floor(theta*10)/10,math.ceil(theta*10)/10):
                    a.ids=set(q.ids)
                    b=a.pattern(parts['donor'],math.radians(angle_deg*sign))
                    q.metrics()
                    test(k+' '+str(angle_deg*sign),b,parts[k],angle_deg<theta)
    assert inputs()==r['files'] and all(read(v) for v in r['files'].values())
    assert stamp()['runtime']==r['runtime'] and sources()==r['source']
    r.update(status='bracketed',preserved=True)
    save(path,r)

if __name__=='__main__':run(WORK/sys.argv[1])
