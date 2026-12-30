"""Check every saved sketch center and exported bolt circle, including the rejected case."""
from assembly21 import *
import struct
def check():
    r=dict(sketches={},rings=[],source=ref(Path(__file__)))
    def inspect(k,expected):
        b=load(D/k/'build.json')
        assert b['status']=='replayed' and b['runtime']==BASE['runtime']
        sketches=native(b['model'])['sketches']
        circles={s['name']:e for s in sketches for _,e in s['snapshot']['entities']if e.get('type')=='circle'}
        assert set(circles)==set(expected),(k,circles.keys(),expected.keys())
        for n,(x,y,d) in expected.items():
            e=circles[n]
            assert e['center']==dict(x=x,y=y) and abs(2*e['radius']-d)<1e-6,n
        r['sketches'][k]=dict(model=b['model'],circles=expected)
    # Independent drawing stations, never infer them from the geometry under test.
    p=[(x,y)for y in (-49,49)for x in (-11,11)]
    s=[(x,y)for x in (-111,-31)for y in (-35.5,35.5)]
    l=[(x,y)for x in (-11,11)for y in (-34,34)]
    assert p==POINTS and s==SHOE and l==LEGS
    inspect('core',{'Tie '+str(u)+' bore':[*u,4.5]for u in p})
    inspect('lower',{k+' '+str(u):[*u,d]for k,d,seq in [('Access',10.4,p),('Limit',10.4,p),('Shank',4.5,p),
            ('Clamp',4.5,s),('Shoe clamp',4.5,s),('S02 foot',4.5,l)]for u in seq})
    inspect('fixtures',{k+str(i)+' '+name:[*u,d]for k,seq in [('post',p),('shoe-fix',s)]for i,u in enumerate(seq)
            for name,d in [('head',7),('washer',9),('shank',4)]})
    for k,name,stations,planes in [('core','frame',p,[(82,4.5),(86,4.5)]),('core','frame-coupon',p[2:],[(82,4.5)]),
           ('lower','cradle',p,[(30,10.4),(82,4.5)]),('lower','cradle',s+l,[(30,4.5),(34,4.5)]),
           ('lower','shoe',s,[(34,4.5),(37.2,4.5)])]:
        m=load(D/k/'build.json')['parts'][name]
        pts={t[j:j+3]for t in struct.iter_unpack('<12fH',read(m['stl'])[84:])for j in (3,6,9)}
        for x,y in stations:
            for z,d in planes:
                hit={(a,b)for a,b,c in pts if abs(c-z)<1e-4 and abs(math.hypot(a-x,b-y)-d/2)<1e-4}
                assert len(hit)>=32,(name,x,y,z,len(hit))
                arcs=sorted(math.atan2(b-y,a-x)for a,b in hit)
                gap=max(v-u for u,v in zip(arcs,arcs[1:]+[arcs[0]+math.tau]))
                assert gap<.2
                r['rings'].append(dict(part=name,center=[x,y,z],diameter=d,vertices=len(hit),max_gap_rad=gap))
    old=load(D/'rejected/snap/core/build.json')['model']
    old['path']='design/roller-k21/rejected/snap/core/core.limo'
    err=[e['center']for sk in native(old)['sketches']for _,e in sk['snapshot']['entities']if 'center'in e]
    assert all(dict(x=x,y=y)in err for x in (-10,10)for y in (-50,50))
    r['rejected']=dict(old=old,centers=err)
    return r
if __name__=='__main__':
    assert __debug__
    r=check()
    if sys.argv[1:]==['--record']:save(D/'centers.json',r)
    assert r==load(D/'centers.json')
    print(sum(len(v['circles'])for v in r['sketches'].values()),'circles and',len(r['rings']),'full mesh rings matched')
