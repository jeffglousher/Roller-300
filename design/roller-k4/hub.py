"""Keep the K3 rim, web and 35 mm journal. Replace only the core and cut lock windows."""
from base4 import *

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
    lockholes(a,b,8,132.5,140.6)
    export('wheel',b)
    center=shifted(a.c,a,b,[0,0,0])
    a.combine(center,a.ring('Lock trial center',92,0,77,145),'intersect')
    export('wheel-center',center)
    crop=shifted(a.c,a,center,[0,0,0])
    a.combine(crop,a.box('Key sample',[29,128,115],[17,14,16]),'intersect')
    export('web-sample',crop)
    plate=load(D/'lock/build.json')['parts']['nut']['step']
    r['inputs'].append(plate)
    read(plate)
    grip=a.import_ref('Actual grip',ROOT/plate['path'])
    a.combine(grip,a.box('Flange sample',[29,139,115],[17,8,16]),'intersect')
    export('flange-sample',grip)
if __name__=='__main__':build(make)
