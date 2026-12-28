"""Check the larger flange during pull, the spine with retained surroundings and support removal."""
from inspect_fit import *
from check import DONORS,CACHE

def surrounding():
    refs={v['s31_source_body_id']:v for v in load(DONORS)['retained_S31_native_imports']}
    with zipfile.ZipFile(CACHE) as z:
        for k,i in [('hood',461),('tray',505),('cradle',664),('battery envelope',689)]:
            raw=z.read(refs[i]['member'])
            assert sha(raw)==refs[i]['payload_sha256']
            yield k,raw

def run(dest):
    assert __debug__ and not dest.exists()
    v=load(WORK/'lip/build.json')['parts']['carrier']
    r=stamp()|dict(script=ref(Path(__file__)),status='running',native_boolean_ledger=[],
                   expect_empty={},files=inputs()|{'proposal':v['step']})
    with NativeCadClient(timeout_seconds=120) as c:
        c.call('cad_new_project',{})
        a=Maker(c)
        q=Audit(c,r)
        q.metrics()
        def test(label,b,t,empty=True,op='intersect'):
            q.metrics()
            row=q.boolean(b,t,op,label)
            a.ids=set(q.ids)
            assert label not in r['expect_empty']
            r['expect_empty'][label]=empty
            save(dest,r)
            if row['empty_native_topology']!=empty:
                print('unexpected',label,flush=True)
                assert not label.startswith('positive')
            return row['scratch_body_id']
        def ctrl(label,b):
            test('positive '+label,b,b,False)
            return b
        def part(k):
            row=r['files'][k]
            return ctrl(k,q.import_step(k,read(row),row))
        spine=part('new_spine')
        cup=part('proposal')
        delta=test('carrier additions',cup,part('carrier'),False,'cut')
        ann=ctrl('bed flange travel',a.ring('Rim path',83.4,79.6,122.2,191.6))
        test('contains flange',delta,ann,op='cut')
        q.metrics()
        path=ctrl('right flange',q.copy(ann,mirror=True))
        for k in ('servo','opposite','bridge','hold','new_spine'):
            b=spine if k=='new_spine' else part(k)
            if k=='bridge':bridge=b
            test('L flange vs '+k,ann,b)
            if k in ('bridge','hold'):b=ctrl('right '+k,q.copy(b,mirror=True))
            test('R flange vs '+k,path,b)
        for k,raw in surrounding():
            b=ctrl(k,import_part(q,k,raw))
            if k=='bridge':bridge=b
            test('L flange vs '+k,ann,b)
            test('R flange vs '+k,path,b)
            test('spine vs '+k,spine,b)
        for name,x,y,z in [('bridge',21,10.5,34),('carrier',27,70.5,83)]:
            foot=bridge if name=='bridge' else cup
            for j in [-1,1]:
                label=name+str(j)
                strip=ctrl('gauge '+label,a.box('Gauge '+label,[x if j==1 else -x-.15,y,62],[.15,z-y,108]))
                for side in ('L','R'):
                    gauge=strip if side=='L' else ctrl('R strip '+label,q.copy(strip,mirror=True))
                    shoe=foot if side=='L' else ctrl('R shoe '+label,q.copy(foot,mirror=True))
                    test(side+' shim lift vs rail '+label,gauge,spine)
                    test(side+' shim lift vs shoe '+label,gauge,shoe)
        r['imports']=q.imports
    for v in r['files'].values():read(v)
    assert r['source']==sources() and r['runtime']==runtime_receipt()
    r['unexpected']=[i['label']for i in r['native_boolean_ledger']if i['empty_native_topology']!=r['expect_empty'][i['label']]]
    r.update(status='findings' if r['unexpected'] else 'screen passed',preserved=True)
    save(dest,r)
    print(len(r['expect_empty']),r['unexpected'])

if __name__=='__main__':run(WORK/sys.argv[1])
