"""Check the edited core as a strict subset with unmodified mounting regions."""
from verify_kit import *

def revise(c,r):
    r['files']['previous']=installed()['frame']
    g=Group(c,r,'Sculpted width and loading','previous frame frame-coupon')
    a=g.a
    g.check('only removes material','frame','previous',op='cut')
    removed=g.check('removed', 'previous','frame',False,op='cut',ctrl=True)
    g.check('only below mount land',removed,a.box('Upper',[-48,-130,109],[96,260,61]))
    g.check('only between saddles',removed,a.box('Middle',[-24,-44,50],[48,88,60]),op='cut')
    for k,raw in surrounding():
        b=import_part(g.q,k,raw)
        r.setdefault('references',{})[k]=dict(sha256=sha(raw))
        g.positive(k,b)
        g.check('revised '+k,'frame',b)
        if k=='cradle':g.check('initial collision','previous',b,False,ctrl=True)
    del r['files']['previous']

def route(c,r):
    g=Group(c,r,'Complete open frame entries','frame frame-coupon servo opposite donor receiver axle bearing1 bearing2 outer inner wheel-center')
    a=g.a
    for k in ['driver','rotor','races','case','tie','wheel end']:
        if k=='case':
            p=a.box('Motor',[-10.02,6.29,93],[20.04,41.52,180])
            a.combine(p,a.box('Ear',[-10.02,31,85.24],[20.04,2.71,185]))
            members=['servo']
            g.check('other motor','opposite',g.transform(p,flip=True),op='cut')
        else:
            d,y0,y1,members={
              'driver':(28.8,44.2,67.11,['donor']),'rotor':(41,56.3,89,['receiver']),
              'races':(62,89,124,['bearing1','bearing2','inner','outer']),'tie':(12,68.59,147.61,['axle']),
              'wheel end':(41,78,143.7,['wheel-center'])}[k]
            p=a.ring(k,d,0,y0,y1)
            a.combine(p,a.box('Slide '+k,[-d/2,y0,123],[d,y1-y0,155]))
        g.positive(k,p)
        for member in members:g.check('inside '+member,member,p,op='cut')
        g.check('open '+k,p,'frame')
        g.check('half '+k,p,'frame-coupon')
        g.check('opposite '+k,g.transform(p,flip=True),'frame')

if __name__=='__main__':probe(K/sys.argv[1],[revise,common,route],('relief',))
