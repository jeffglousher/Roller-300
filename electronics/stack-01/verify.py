"""Read-only acceptance check, including hashes of current team-owned CAD and mechanical STEP."""
from kit import *
from collections import Counter
import re
K21=ROOT/'design/roller-k21'
def check():
    assert __debug__
    check_sources()
    for assembly,collision,captures in [('assembly','clearance','captures'),('joint','delta','joint-captures')]:
        path=D/(assembly+'.json')
        q=load(path)
        m=native(q['model'])
        assert not q['release'] and q['runtime']==runtime_receipt()
        for item in q['sources']+list(q.get('inputs',{}).values()):read(item)
        for name,s in q['geometry'].items():
            assert list(s['mesh'].values())==[1,0,0]
            if 'file'in s:assert read(s['file']).count(b'MANIFOLD_SOLID_BREP(')==1
        c=load(D/(collision+'.json'))
        assert c['source']==ref(path) and c['model']==q['model']
        assert not c['overlap'] and len(c['exact'])==c['exact_count'] and all(v[2]<=.00001 for v in c['exact'].values())
        snaps=load(D/(captures+'.json'))
        assert snaps['model']==q['model'] and snaps['errors']==0
        assert q['features']==snaps['features']==len(m['document']['history']['features'])
        assert all(v['status']['state']=='ok'for v in m['document']['history']['features'])
        assert len(m['views'])==snaps['views'] and [v['name']for v in m['views']]==q['views']
        assert len(snaps['images'])==(7 if assembly=='joint' else 10)
        for item in snaps['images'].values():read(item)
        print(assembly,len(q['parts']),'bodies',q['features'],'features',len(q['views']),'views',Counter(v[0]for v in c['exact'].values()))
    assert len(q['parts'])==355
    centers=load(K21/'centers.json')
    axis=load(D/'axis.json')
    read(axis['source'])
    for name,record in axis['models'].items():
        read(record['source'])
        current=load(K21/name/'build.json')
        assert current['model']==record['source']
        for n,r in current['parts'].items():
            if n in q['inputs']:assert q['inputs'][n]==r['step']
    assert sum(len(r['circle_x_y_d'])for r in axis['models'].values())==52 and len(centers['rings'])==42
    scan=load(K21/'scan.json')
    assert scan['status']=='completed' and scan['flags']==[[1,3],[2,4]]
    slide=load(K21/'slide.json')
    assert slide['status']=='completed' and not slide['findings']
    for n,v in [('frame / A110B',2.),('frame / K21 shoe sweep',2.),('K21 cradle / Plug release',7.),('K21 shoe / Plug release',1.),('Arm 1 / K21 shoe sweep',3.),('Arm -1 / K21 shoe sweep',3.)]:
        assert abs(c['exact'][n][1]-v)<.0001
    assert all(name in snaps['images'] for name in re.findall('<img src="([^"]+).png"',(D/'review.html').read_text(encoding='utf8')))
    dry=load(D/'joint-static.json')
    assert dry['source']==ref(D/'joint.json') and min(v['ground_lower_bound_mm']for v in dry['pitch'])>4
    for v in dry['mass']['sliced'].values():read(v['source'])
    trim=load(D/'trim-fit.json')
    read(trim['source'])
    assert trim['model']==q['model'] and trim['exact_count']==len(trim['exact']) and all(v[1]<=.00001 for v in trim['exact'].values()) and not trim['overlap']
    assert load(D/'trim-static.json')['source']==ref(D/'trim-fit.json')
    size=sum(p.stat().st_size for p in D.iterdir() if p.is_file())
    assert size<32*1024**2
    print('52 native circles, 42 ring checks, K21 inputs, slide, exact fit, trim and captures matched.',size,'bytes. HOLD.')
if __name__=='__main__':check()

