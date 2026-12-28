"""K3. Repeat on the selected 111.1 circle with identical acceptance conditions."""
from verify_kit import *
import check_wheel
from rim_b import R,ANGLE

if __name__=='__main__':
    assert ANGLE==check_wheel.ANGLE
    check_wheel.R=R
    probe(K/sys.argv[1],[getattr(check_wheel,n)for n in sys.argv[2:]],('relief','rim-b'))
