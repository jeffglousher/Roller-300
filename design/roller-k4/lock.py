"""The PETG sleeve nut, flat snap key and production thread witness."""
from base4 import *
def make(a,export,r):
    b=pin(a)
    export('key',b,'assembly Z down')
    n=a.ring('Grip disc',91,0,140.3,H)
    a.combine(n,a.ring('Sleeve',20,0,130.3,141))
    lockholes(a,n,7,140,146)
    # Rotate blanks before tapping to keep grip and hole zero indexed.
    a.move(n,[0,0,0],math.radians(-150))
    thread(a,n,True)
    a.move(n,[0,0,0],math.radians(150))
    export('nut',n)
if __name__=='__main__':build(make)
