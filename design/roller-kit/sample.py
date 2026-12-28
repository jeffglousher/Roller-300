"""First check. Cut one actual M4 station spanning the servo clamp and frame."""
from verify_kit import *

def make(a,export,r):
    s=installed('relief')
    for key,out in [('frame','nut-slot'),('servo-keeper','strap-end')]:
        v=s[key]
        read(v)
        r['inputs'].append(v)
        b=a.import_ref('K3 '+key,ROOT/v['path'])
        a.combine(b,a.box('Keep station '+key,[10.2,12,117],[14,14,28]),'intersect')
        export(out,b,'assembly Z down')
if __name__=='__main__':author(K/sys.argv[1],make)
