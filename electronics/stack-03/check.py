"""Read-only checks for the S03 study. Run with assertions enabled and project Python."""
from package03 import *
import re
def main():
    check_sources()
    a=load(OUT/'assembly.json')
    for row in [*a['sources'],*a['inputs'].values()]:read(row)
    doc=native(a['model'])
    assert a['runtime']==runtime_receipt() and not a['release']
    assert all(x['status']['state']=='ok'for x in doc['document']['history']['features'])
    assert len(doc['document']['history']['features'])==a['features']==1579
    assert a['views']==[v['name']for v in doc['views']] and len(a['views'])==13
    for component in a['geometry'].values():
        assert list(component['mesh'].values())==[1,0,0]
        assert read(component['file']).count(b'MANIFOLD_SOLID_BREP(')==1
    b=load(BASE/'joint.json')
    for n,i in b['parts'].items():
        if i in b['groups']['hub']:
            assert n in a['poses']
            for old,new in zip(b['poses'][n],a['poses'][n]):
                assert math.dist([old[0]+8,*old[1:]],new)<.002,n
    for n in ('A110B','A1903','K21 cradle','K21 shoe','frame','left wheel','right wheel'):
        for x,y in zip(a['poses'][n],b['poses'][n]):assert math.dist(x,y)<.002
    assert a['poses']['G PCB'][0][:2]==[45,-34] and a['poses']['G PCB'][1][:2]==[101,52]
    def matched(file):
        d=load(OUT/(file+'.json'))
        assert d['model']==a['model']
        return d
    v=matched('captures')
    assert v['errors']==0 and v['features']==a['features'] and v['views']==len(a['views'])
    for row in v['images'].values():read(row)
    html=(OUT/'review.html').read_text(encoding='utf8')
    assert len(v['images'])==8 and all(n in v['images']for n in re.findall('<img src="([^"]+).png"',html))
    c=matched('clearance');c22=matched('k22')
    assert c['source']==ref(OUT/'assembly.json') and not c['overlap'] and not c22['overlap']
    assert c['exact_count']==len(c['exact'])==235 and all(r[2]<=1e-5 for r in c['exact'].values())
    assert len(c22['pairs'])==26 and all(r[1]<=1e-5 for r in c22['pairs'].values())
    for row in c22['parts'].values():read(row)
    assert c['exact']['RUN 2 / Plug release'][1]>.32
    m=matched('metrics');read(m['script'])
    for r in m['sources']:read(r)
    assert len(m['power_connectors'])==10
    for n,t in m['optics'].items():
        if n.startswith('Light'):assert t['min_bounds_gap']>=1.79
        else:assert not t['candidates']
    for n in ('K21','K22'):
        p=m['balance'][n]
        assert abs(p['under']['rear_dz_mm'])<abs(p['rear']['rear_dz_mm'])
        for k in ('under','rear'):assert str(abs(p[k]['rear_dz_mm'])) in html
    shots=matched('supported')
    assert shots['engine']==matched('slices')['engine']
    assert len(shots['grams'])==8 and all(not v['warnings']for v in shots['grams'].values())
    mechanical=load(K22/'s03-mount.json')
    assert mechanical['electrical']==ref(OUT/'assembly.json')
    assert mechanical['status']=='completed' and not mechanical['findings']
    assert sum(len(group['native_boolean_ledger'])for group in mechanical['groups'])==60
    for name,key in (('Arm 1','left-arm'),('Arm -1','right-arm')):
        assert mechanical['files'][key]==a['geometry'][name]['file']
    for rel in re.findall(r'\]\(([^)]+)\)',(OUT/'README.md').read_text(encoding='utf8')):
        assert (OUT/rel.split('#')[0]).is_file(),rel
    # K22 strap top access and lower feed allowances from service22.py.
    use={i for g,ids in a['groups'].items() if g in ('arms','arm bolts','board screws','power','hub','hub screws','fixture','boots','bank cable') or g.startswith('loom ') for i in ids}
    strap=[]
    for x in (-96,-54):
        strap.append([[x-5,-11,80.8],[x+15,11,265.8]])
        for sign in (-1,1):strap.append([[x-.5,sign*30-.8,0],[x+10.5,sign*30+.8,185]])
    sep=min(gap(a['poses'][n],g)for n,i in a['parts'].items()if i in use for g in strap)
    assert sep>.501
    # The rear plate budget is hypothetical. Its center is over a strap opening.
    roof=[[-97,-43,112.5],[-41,43,114.1]]
    assert all(gap(roof,strap[i])==0 for i in (0,3))
    print('K22 minimum bound to six strap volumes',round(sep,2),'mm. Both top grips intersect illustrative rear board.')
    print(len(a['parts']),'bodies, 147 translated R09 bodies, 235 fit and 26 K22 checks,',len(v['images']),'captures. HOLD.')
    size=sum(i.stat().st_size for i in OUT.iterdir()if i.is_file())
    assert size<16*1024**2
    print(size,'bytes')
if __name__=='__main__':main()

