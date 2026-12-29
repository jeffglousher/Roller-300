"""Link original print coordinates to installed K11 positions and test service interfaces."""
from k11 import *

def run():
    old=load(K10/'register.json')['printed']
    r=dict(runtime=runtime_receipt(),files=selected()|{'raw-donor':old['donor-servo-adapter']['step'],
           'raw-inner':old['short-inner']['step']},script=ref(Path(__file__)),groups=[])
    with NativeCadClient(timeout_seconds=150)as c:
        g=Group(c,r,'Source registration and real screw gauges',
                'raw-donor donor raw-inner inner servo')
        a=g.a
        p=g.transform('raw-donor')
        c.call('solid_move_copy',dict(body_ids=[p],rotation=[0,0,1,0],copy=False,
               translation=dict(x=0,y=196.6,z=123),pivot=dict(x=0,y=0,z=0)))
        a.move(p,[0,0,0],math.pi/4)
        for k,b in [('donor',p),('inner','raw-inner')]:
            g.check('missing '+k,k,b,op='cut')
            g.check('extra '+k,b,k,op='cut')
        for key,diam,y in [('shank',3,47.8),('head',6,50.5),('driver',5,50.5),('oversize',6.5,50.5)]:
            gauge=g.positive(key,a.ring(key,diam,0,y,51 if key=='shank' else 140))
            g.check('passage '+key,gauge,'donor',key!='oversize',ctrl=True)
        g.check('bottom screw seat',a.ring('Seat',6,0,50.4,51),'donor',False,ctrl=True)
        hit=g.check('spline overlap',p,'servo',False,ctrl=True)
        g.check('confined spline',hit,a.ring('Spline',5.93,0,43.799,47.801),op='cut')
        g.check('smaller mask fails',hit,a.ring('Control',5.60,0,43.799,47.801),False,op='cut',ctrl=True)
        g=Group(c,r,'Load remaining bearings from threaded end','receiver bearing1 bearing2 inner')
        a=g.a
        gauge=g.positive('slide envelope',a.ring('Slide',34.9,0,89,215))
        tip=g.check('entire nose','receiver',a.ring('Forward',46,0,89,150),False,ctrl=True)
        g.check('contained nose',tip,gauge,op='cut')
        for k in ['bearing1','bearing2','inner']:g.check('slide '+k,gauge,k)
        g.check('too big',a.ring('Interference',35.4,0,89,215),'bearing1',False,ctrl=True)
    error=[o['label']for g in r['groups']for o in g['native_boolean_ledger']if o['empty_native_topology']!=g['expect_empty'][o['label']]]
    r['unexpected']=error
    save(D/'mating.json',r)
    assert not error,error
if __name__=='__main__':
    assert __debug__ and not (D/'mating.json').exists()
    run()
