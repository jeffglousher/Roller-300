"""Same axis, washer land, entrance and bed face as wheel-d, cropped to a 35 mm disc."""
from base import *

def build(a,export,r):
    r['inputs']+=[ref(OUT/'base.py'),ref(OUT/'wheel_d.py')]
    land=turn(a,'Washer coupon',[(10.8,143.7),(17.5,143.7),(17.5,134),(4,134),
                                  (4,138),(6.3,138),(9.3,139.55),(10.8,141.5)])
    export('washer-land',land)

if __name__=='__main__':author(OUT/sys.argv[1],build)
