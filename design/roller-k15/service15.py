"""Proof of the installed revision against the center datums, hand fit and chassis."""
from fit15 import *
from paths_retry import surrounding

def chassis(c,r):
    g=Proof(c,r,'Full frame, servo datums and neighboring solids','frame frame-coupon cap prior inverted')
    a=g.a
    half=g.transform('frame-coupon')
    rev=g.transform(half,flip=True)
    g.check('separate halves',half,rev)
    a.combine(half,rev)
    g.positive('rejoined',half)
    g.check('no excess',half,'frame',op='cut')
    g.check('no missing','frame',half,op='cut')
    zone=g.positive('center',a.box('Center body',[-50,-42,45],[100,84,123]))
    now=g.check('new datum','frame',zone,False,ctrl=True)
    old=g.check('prior datum','prior',zone,False,ctrl=True)
    g.check('no change inside center',now,old,op='cut')
    g.check('no omission inside center',old,now,op='cut')
    for k,raw in surrounding():
        v=import_part(g.q,k,raw)
        r.setdefault('surroundings',{})[k]=sha(raw)
        g.positive(k,v)
        g.check('frame vs '+k,'frame',v)
        g.check('cap vs '+k,'cap',v)
        g.check('opposite vs '+k,g.transform('cap',flip=True),v)
        if k=='tray':g.check('inverted conflict','inverted',v,False,ctrl=True)
    g.preserved()

def drop(c,r):
    g=Proof(c,r,'Servo with ear and coupled drive','frame frame-coupon servo opposite donor cushion_contact receiver')
    a=g.a
    def test(name,t,keys):
        g.positive(name,t)
        for k in keys.split():g.check(name+' contains '+k,k,t,op='cut')
        for k in ['frame','frame-coupon']:g.check(name+' '+k,t,k)
        g.check(name+' opposite',g.transform(t,flip=True),'frame')
    v=a.box('Servo case',[-10.02,6.29,93],[20.04,41.52,183])
    a.combine(v,a.box('Motor ear',[-10.02,31,85.24],[20.04,2.71,193]))
    g.check('right inside',g.transform('opposite',flip=True),v,op='cut')
    test('motor',v,'servo')
    t=a.ring('Aligned adapter',28.8,0,44.19,67.11)
    a.combine(t,a.box('Input vertical',[-14.4,44.19,123],[28.8,22.92,160]))
    test('input',t,'donor cushion_contact')
    g.check('reject servo off axis',g.transform(v,x=.35),'frame-coupon',False,ctrl=True)
    g.check('reject low adapter',a.ring('Oversize',33,0,48.5,56.9),'frame-coupon',False,ctrl=True)
    # During removal the narrow hub end contacts the face only in the transition zone.
    touch=g.check('park',g.transform('receiver',y=-.61),'frame-coupon',False,ctrl=True)
    band=g.positive('abutment',a.box('Parking boundary',[-13,56.88,102.49],[26,.03,4.22]))
    g.check('only on face',touch,band,op='cut')
    g.preserved()

if __name__=='__main__':run('service',['drop','chassis'],globals(),Path(__file__))
