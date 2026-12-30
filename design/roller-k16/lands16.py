"""Two-layer transition from recessed washer land to round shank at 0.20 mm layer height."""
from flat16 import *

def steps(a,export,r):
    src=load(HERE/'flat/build.json')['parts']['six']['step']
    r['inputs'] += [src,ref(HERE/'flat16.py')]
    read(src)
    b=a.import_ref('Six bolt cover',ROOT/src['path'])
    for i,(x,y,z,_) in enumerate(STATIONS):
        # Flat strips spanning the shorter Y gap. The next layer bridges X.
        # Clip the inboard openings to the circular recess.
        slot=a.box('First strip '+str(i),[x-2.3,y-5.3,z-.20],[4.6,10.6,1])
        if i<2:
            a.combine(slot,cylinder_z(a,'Limit '+str(i),10.6,z-.5,z+1,x,y),'intersect')
        a.combine(slot,a.box('Second strip '+str(i),[x-2.3,y-2.3,z-.40],[4.6,4.6,1]))
        a.combine(b,slot,'cut')
    export('six',b,'assembly Z up')
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['lands'] and runtime_receipt()==PREV['runtime']
    author(HERE/'lands',steps)
