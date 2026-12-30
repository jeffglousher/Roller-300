"""Free part and seated envelope share leads and rounded pocket roots."""
from k14 import *

def pair(a,export,r):
    if sys.argv[1]=='input':
        name,c,lo,hi,od,idr,split,floor,w,rad='cushion',6,58.1,65.7,4.55,.9,10,7.5,2.5,.60
    else:
        name,c,lo,hi,od,idr,split,floor,w,rad='liner',6.5,124.35,129.9,8.55,5.9,15.8,13.55,3.5,1.15
    for seated in [False,True]:
        title=name+('_contact' if seated else '')
        b=square(a,title+' jacket',c,od-.05*seated,lo,hi)
        a.combine(b,square(a,title+' bore',c,idr+.10*seated,lo-.2,hi+.2),'cut')
        # Both parts load toward +Y. Lead the outside into its socket, inside onto its peg.
        bevel(a,b,hi,.45,split,lo)
        t=a.box(title+' relief',[floor-2.5,lo-.25,123-w],[2.5,hi-lo+.5,2*w])
        # Select only the two lines parallel to the axis.
        ids=[i for s in [-1,1]for i in edges(a,t,lambda x,y,z:abs(x-floor)<1e-4 and abs(z-s*w)<1e-4)]
        assert len(ids)==2
        a.call('solid_fillet',dict(body_id=t,edge_ids=ids,radius=rad,tangent_chain=False))
        a.move(t,[0,0,0],math.pi/4)
        a.repeats(b,t,n=4)
        export(title,b,None if seated else 'inboard down')

if __name__=='__main__':
    assert sys.argv[1] in ('input','output')
    build(sys.argv[1],pair)
