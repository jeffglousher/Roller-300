"""Integrate the independently editable S05 frame. Reuse S04 views, cable paths and test selection."""
from package05 import *
sys.path.insert(0,str(D4))
from make import verify, views04

def run():
    assert __debug__
    before=load(D4/'assembly.json');read(before['model'])
    for f in before['sources']:read(f)
    rows=inputs()
    assert rows['frame']==before['inputs']['frame']
    a=package(rows)
    a.view('01 Slot',a.parts.values(),[-440,505,282],[0,0,99])
    with NativeCadClient(timeout_seconds=250)as c:
        p=accept(c,a.finish());a.validate(p)
        info,_=mesh(c,a.parts['Slot frame'])
        assert list(info['mesh'].values())==[1,0,0]
        info['file']=rows['slot']
        a.complete(c,True)
        p=pose(c);a.validate(p)
        V=views04(c,a)
        newposes={n:pair(p[i])for n,i in a.parts.items()}
        common=set(before['poses']) & set(newposes)
        assert common==set(before['poses'])==set(newposes)
        for n in common:
            assert all(math.dist(x,y)<.002 for x,y in zip(before['poses'][n],newposes[n])),n
        assert a.routes==before['routes']
        assert not any('shoe' in n.lower() or 'gate' in n.lower() for n in a.parts)
        doc=json.loads(Tool(c).save(D5/'S05.limo'))
        assert V==[v['name']for v in doc['views']]
        sources=[ref(D4/x) for x in ('assembly.json','clearance.json','package04.py','make.py')]+[ref(D5/x) for x in ('frame.json','package05.py','integrate.py')]
        rec=dict(model=ref(D5/'S05.limo'),views=V,features=len(doc['document']['history']['features']),sources=sources,inputs=rows,
            parts=a.parts,groups=a.groups,poses=newposes,routes=a.routes,slot=info,identical_bounds=len(common),
            runtime=k['runtime'],release=False)
        save(D5/'assembly.json',rec)
        print('saved',rec['model'],flush=True)
        result=verify(c,a,p)
        save(D5/'clearance.json',dict(model=rec['model'],source=ref(D5/'assembly.json'),**result))
        print('Exact checks',len(result['exact']),'overlaps',result['overlap'],flush=True)
        assert not result['overlap']
if __name__=='__main__':run()


