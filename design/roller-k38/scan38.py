"""Native static scan, OD limits, register and slide controls. Run each report once."""
from assembly38 import *
import copy


def plan(job,met):
    if job=='static':
        return [(a,b,0,0,0) for a,b in sorted(k.candidates(TAKE,met,.501)|{(i,i)for i in TAKE})]
    cases=[]
    def add(a,b,x=0,y=0,z=0):
        cases.append((a,b,x,y,z))
    if job=='races':
        for i in range(13,17):
            lid=32 if i%2 else 33
            for x,z in [(0,0),(0,-.05),(0,.03),(-.03,0),(.03,0)]:
                for b in (31,lid):
                    add(i,b,x=x,z=z)
            for x,z in [(0,-.10),(0,-.13),(-.10,0),(.10,0)]:
                add(i,31,x=x,z=z)
            add(i,lid,z=.20)
            sign=1 if i%2 else -1
            for b in (31,lid):
                add(i,b,y=sign*.30)
            add(i,31,y=sign*(-.1 if i<=14 else .4))
        for i in (5,6,11,12):
            for z in (-.05,.03):
                for b in (31,32 if i%2 else 33):
                    add(i,b,z=z)
    elif job=='joints':
        for s in (1,-1):
            u=55 if s==1 else 56
            lid=32 if s==1 else 33
            for x,y in [(0,0),(.14,.14),(-.14,-.14),(.23,0),(-.23,0),(0,.30),(0,-.30)]:
                add(u,31,x,y)
            for z in (-.25,.20,2.4,25,110):
                add(u,31,z=z)
                if z>0:
                    add(u,lid,z=z)
            for x,y in [(.11,0),(-.11,0),(0,.13),(0,-.13),(.15,0),(0,-.17)]:
                add(lid,31,x,y)
            for z in (.2,3.3,42):
                add(lid,31,z=z)
            add(lid,u,z=4)
            for i in (1 if s==1 else 2,):
                add(i,lid,z=.12)
                add(i,31,z=-.12)
    else:
        raise ValueError(job)
    return [(i,i,0,0,0)for i in sorted({v for ab in cases for v in ab[:2]})]+cases


def expected(job,a,b,x,y,z):
    if a==b:
        return True
    if job=='static':
        return (a,b) in [(1,3),(2,4),(63,66),(64,66)] or (81<=a<=88 and b==a+1)
    if job=='races':
        return abs(z)>=.10 or abs(x)>=.10 or abs(y) in (.1,.4)
    if a in (55,56):
        return z<0 or abs(x)>.16 or abs(y)>.16
    if a in (32,33):
        return b in (55,56) or abs(x)>.12 or abs(y)>.14
    return a in (1,2)


def run(job):
    v=k.load(F/'views.json')
    assert v['runtime']==k.runtime_receipt() and v['files']=={str(i):t for i,t in inputs().items()}
    met={int(i):x for i,x in v['metrics'].items()}
    tasks=plan(job,met)
    take={i for row in tasks for i in row[:2]}
    assert take<=TAKE
    src=k.crop(k.native(v['model']),take)
    p={i:met[i] for i in take}
    path=F/(job+'.json')
    assert not path.exists()
    r=dict(script=k.ref(Path(__file__)),model=v['model'],runtime=v['runtime'],views=k.ref(F/'views.json'),
           queries=len(tasks),rows=[],hits=[],unexpected=[],restored=False)
    if job=='static':
        r.update(pairs=math.comb(len(take),2),controls=len(take),padding_mm=.501)
    try:
        with k.NativeCadClient(timeout_seconds=240)as c:
            for start in range(0,len(tasks),32):
                d=copy.deepcopy(src)
                block={}
                for j,q in enumerate(tasks[start:start+32]):
                    a,b,x,y,z=q
                    tag=k.probe(d,j,a,b)
                    move=d['body_features'][-2]
                    assert move['copy'] and move['body_ids']==[a] and move['result_body_ids']==[tag]
                    move['translation'].update(x=x,y=y,z=z)
                    block[tag]=q
                scene,m=k.replay(c,d,p)
                assert set(m)==take|set(block)
                for i,q in block.items():
                    a,b=q[:2]
                    info=k.topology_receipt(scene[i],i)
                    hit=not info['empty_native_topology']
                    assert hit==(info['native_topology_counts']['faces']>0)==(m[i]['triangle_count']>0)==(m[i]['vertex_count']>0)
                    if a==b:
                        assert hit and all(math.dist(p[a][key],m[i][key])<.01 for key in ('bbox_min','bbox_max'))
                    elif hit:
                        r['hits'].append(q)
                    if hit!=expected(job,*q):
                        r['unexpected'].append(q)
                    r['rows'].append(dict(query=q,block=start//32,metrics=m[i],**info))
                print(job,len(r['rows']),len(r['unexpected']),flush=True)
            assert set(k.replay(c,src,p)[1])==take
        k.read(v['model'])
        assert len(tasks)==len(r['rows'])
        r['restored']=True
        assert not r['unexpected'],r['unexpected']
    except BaseException as exc:
        r['error']=repr(exc)[:350]
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    for job in sys.argv[1:]:
        run(job)
