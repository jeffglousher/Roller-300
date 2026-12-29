"""One bench coupon with a dummy web at the actual sleeve depth and the production stud end."""
from base5 import *

def make(a,export,r):
    v=selected5()['receiver']
    read(v)
    r['inputs'].append(v)
    b=a.import_ref('Production receiver',ROOT/v['path'])
    a.combine(b,a.ring('Pilot sample',14,0,122.8,149),'intersect')
    # Stop at the web face. Keep the original pocket floor and taper, shorten the inner bore.
    a.combine(b,a.ring('Foot',26,0,120,123.6))
    a.combine(b,turn(a,'Dummy seat',[(6.3,123.1),(13,123.1),(13,140.3),
               (10.3,140.3),(10.3,129.3),(6.3,125.3)]))
    export('thread-stud',b,'inboard down')
if __name__=='__main__':build(make)
