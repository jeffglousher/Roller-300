"""Native checks on both hands using the selected K10 solids. No edits to source files."""
from scan import HERE, D, load, NativeCadClient, runtime_receipt, ref
from base10 import Group, selected10
import json,sys,math

def run():
    views=load(D/'review/views.json')
    keys='servo opposite donor receiver cushion_contact'
    files=selected10()
    r=dict(runtime=runtime_receipt(),files={k:files[k]for k in keys.split()},
           selected=ref(D/'review/views.json'),groups=[])
    assert r['runtime']==views['runtime']
    with NativeCadClient(timeout_seconds=115)as c:
        g=Group(c,r,'K10 spline and service checks',keys)
        mask=g.positive('spline extent',g.a.ring('Spline extent',5.93,0,43.799,47.801))
        small=g.positive('undersize mask',g.a.ring('Undersize mask',5.60,0,43.799,47.801))
        for side,flip,servo,sign in [('left',False,'servo',1),('right',True,'opposite',-1)]:
            donor,cap,short,hub,cushion=[g.transform(k,flip=flip)for k in ('donor',mask,small,'receiver','cushion_contact')]
            poses=g.sync()
            for key,b in [('donor',donor),('servo',g.pick(servo)),('receiver',hub),('cushion_contact',cushion)]:
                old=views['poses'][str(views[side][key])]
                assert all(math.dist(poses[b][k],old[k])<0.002 for k in ('bbox_max','bbox_min')),key
            hit=g.check(side+' adapter vs spline',donor,servo,False,ctrl=True)
            g.check(side+' outside undersized mask',hit,short,False,op='cut',ctrl=True)
            g.check(side+' outside spline extent',hit,cap,op='cut',ctrl=True)
            g.check(side+' hub vs cushion installed',hub,cushion,ctrl=True)
            for shift in (0.34,0.36):
                shifted=g.transform('receiver',y=-sign*shift,flip=flip)
                g.check(side+' inward '+str(shift)+' mm',shifted,cushion,shift==0.34,ctrl=True)
            print(side,'passed',flush=True)
        assert all(g.sync()[g.ids[k]]==v for k,v in g.d['poses'].items())
        for row in g.d['native_boolean_ledger']:
            assert row['empty_native_topology']==g.d['expect_empty'][row['label']]
            if not row['empty_native_topology']:assert row['result_metrics']['triangle_count']>0
    assert all(selected10()[k]==v for k,v in r['files'].items())
    r['scope']='Rigid samples, not elastic behavior or a continuous path. Spline mask OD 5.93 mm, absolute axial stations 43.799 to 47.801 mm. Undersize control OD 5.60 mm.'
    return r

if __name__=='__main__':
    assert __debug__
    result=run()
    if sys.argv[1:]==['--record']:
        with (HERE/'interfaces.json').open('x',encoding='utf8')as f:json.dump(result,f,indent=1);f.write('\n')
    else:assert result==load(HERE/'interfaces.json')
