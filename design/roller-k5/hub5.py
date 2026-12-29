"""K4 geometry upstream of the deleted eight web slots. Exact coaxial cut for the trial."""
from base5 import *

def make(a,export,r):
    old=load(K/'K3/views.json')['files']['wheel']
    read(old)
    r['inputs']+=[old,ref(K/'rim_b.py')]
    b=a.import_ref('K3 wheel',ROOT/old['path'])
    # Remove old square, clamp seat and bore. Dovetail the new core into the retained journal.
    a.combine(b,a.ring('Old drive end',33,0,77,89.6),'cut')
    a.bore(b,'Remove tie neck',22,89.4,141)
    insert=turn(a,'Barrel seat',[(6.3,89),(16.7,89),(16.7,90),(11.6,90),(11.6,140.3),
             (10.3,140.3),(10.3,129.3),(6.3,125.3)])
    a.combine(b,insert)
    tenon=square(a,'Large rounded square',9,1,78,89.3)
    a.bore(tenon,'Stud passage',12.6,77,90)
    a.combine(b,tenon)
    export('wheel',b)
    center=shifted(a.c,a,b,[0,0,0])
    a.combine(center,a.ring('Plain trial center',CROP,0,77,145),'intersect')
    export('wheel-center',center)
if __name__=='__main__':build(make)
