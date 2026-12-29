"""Check indexing with the flange still seated, separately from free screw travel."""
from parts4 import *
def stops(c,r):
    g=Group(c,r,'Flank approach','nut receiver')
    for i in (4,5):
        u=g.transform('nut',angle=-360*i/56)
        g.check('index '+str(i),u,'receiver',i==4,ctrl=i==5)
        print(i,flush=True)
def offset(c,r):
    g=Group(c,r,'Shifted slot pair','nut wheel-center key wheel')
    # -4 * 360/56 puts nut window 4 at wheel window 4, opposite the initial pair.
    n=g.transform('nut',angle=-360*4/56)
    clip=g.transform('key',angle=180)
    g.check('alternate fit',clip,n)
    g.check('alternate back',clip,'wheel')
    g.check('alternate ahead',n,'wheel-center')
    g.check('alternate locked',g.transform('key',angle=182),n,False,ctrl=True)
    # Cover a straight 3 mm wide approach under the projecting tip,
    # staying above the nominal face of the wheel and beyond radius 45.5.
    a=g.a
    reach=g.positive('pick',a.box('Pick',[46,141,120.75],[35,3,4.5]))
    for k in ['nut','key','wheel']:
        g.check('pick clearance '+k,reach,k)
    g.check('reject deep pick',g.transform(reach,y=-1),'wheel',False,ctrl=True)
def run(file,names):
    assert __debug__
    dest=D/(file+'.json')
    assert not dest.exists()
    r=receipt(__file__)|dict(groups=[],files=selected4(),inputs=[ref(D/'base4.py'),ref(OUT/'final_check.py')])
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            for name in names:
                globals()[name](c,r)
                save(dest,r)
        finish(r)
        assert r['files']==selected4()
        for v in [*r['files'].values(),*r['inputs']]:read(v)
        r['unexpected']=[i['label']for g in r['groups']for i in g['native_boolean_ledger']if i['empty_native_topology']!=g['expect_empty'][i['label']]]
        r['status']='findings'if r['unexpected']else 'screen passed'
        print(r['status'],r['unexpected'],flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:550])
        raise
    finally:save(dest,r)

if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
