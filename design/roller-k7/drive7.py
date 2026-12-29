"""Continuous PETG journal. Keep the K6 donor-side socket exactly, end the old well at its floor."""
from base7 import *
def make(a,export,r):
    v=previous('receiver')
    t=load(D/'core/build.json')['parts']['thread']['step']
    read(t)
    r['inputs']+=[v,t,ref(OUT/'square.py')]
    b=a.import_ref('Donor socket',ROOT/v['path'])
    a.combine(b,a.ring('Keep servo end',43,0,55,76.7),'intersect')
    a.combine(b,a.ring('Inner race shoulder',41,0,76,89))
    a.combine(b,a.ring('Full journal',35,0,88,124))
    a.combine(b,square(a,'Drive flats',6.5,6.,123.5,130.15))
    a.combine(b,a.ring('Thread relief',21,0,129.6,131.1))
    a.combine(b,a.import_ref('Coarse end',ROOT/t['path']))
    export('receiver',b,'inboard down')
if __name__=='__main__':build7(make)
