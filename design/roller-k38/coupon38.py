"""Cut a four-screw seat coupon and one joint pair straight from the production solids."""
from assembly38 import *
from chassis38 import F as FRAME

C=D/'coupon'
CUTS={
    'bed': ('base',[-41.5,79.8,82],[83,47.7,41]),
    'cover': ('lid',[-41.5,79.8,119],[83,47.7,35]),
    'socket': ('base',[-76,66,104],[33,17,19]),
    'toe': ('arch',[-76,66,120],[33,17,15]),
}


def build():
    parts=k.load(FRAME/'build.json')['parts']
    refs=inputs()
    C.mkdir()
    with k.NativeCadClient(timeout_seconds=220) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        bodies={n:a.import_step('K38 '+n,k.ROOT/f['path'])for i,f in refs.items()for n in [REPLACE[i]]}
        cut={}
        for name,(role,xyz,size) in CUTS.items():
            t=h.shifted(c,a,bodies[role],[0,0,0])
            a.combine(t,a.box('Cut '+name,xyz,size),'intersect')
            cut[name]=a.output(C,name,t,parts[role]['pose'])
        assert len(a.ids)==7
        ids=[f['body']for f in cut.values()]
        k.view(c,'01 K38 samples',ids,[-173,180,214],[-17,90,116],{ids[1]:[0,0,32],ids[3]:[0,0,15]})
        k.view(c,'02 Matched locators',ids[2:],[-102,26,155],[-60,74,122],{ids[3]:[0,0,12]})
        k.view(c,'03 Both grooves',ids[:2],[80,221,177],[0,101,117],{ids[1]:[0,0,45]})
        c.call('recall_named_view',dict(name='01 K38 samples'))
        path=C/'Samples.limo'
        saved=json.loads(a.save(path))
        poses=a.bodies()
    reopen(path,saved,poses)
    assert refs==inputs()
    k.save(C/'build.json',dict(model=k.ref(path),parts=cut,poses=poses,replayed=True,windows=CUTS,
           sources=refs,runtime=V['runtime'],script=k.ref(Path(__file__))))
    print('Samples replayed',flush=True)


if __name__=='__main__':
    build()
