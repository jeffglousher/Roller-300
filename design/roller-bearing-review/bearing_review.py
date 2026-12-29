"""Make a like-for-like smooth coupon from the actual K7 shaft. Preserve K7 and K9."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'roller-k9'))
from base9 import *
K9=D
D=Path(__file__).resolve().parent

def inputs():
    k7=selected7()
    k9=selected9()
    roles=('bearing1','bearing2','inner','outer','nut','key','wheel-center','liner_contact')
    assert all(k7[n]==k9[n]for n in roles)
    return {n:k9[n]for n in roles}|dict(smooth=k7['receiver'],relieved=k9['receiver'])

def coupon(a,export,r):
    v=inputs()['smooth']
    read(v)
    r['inputs']+=[v,ref(K7/'review/views.json'),ref(K9/'base9.py')]
    assert r['runtime']==load(K9/'review/views.json')['runtime']
    b=a.import_ref('Smooth K7 receiver',ROOT/v['path'])
    a.combine(b,a.ring('Same stations as K9',43,0,86,124),'intersect')
    export('gauge',b,'inboard down')

def review():
    dest=D/'native'
    dest.mkdir()
    path=dest/'Bearing-order.limo'
    r=receipt(__file__)|dict(files=inputs(),ids={})
    try:
        with NativeCadClient(timeout_seconds=240)as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            ids=r['ids']
            COLORS.update(key=(225,73,66),nut=(65,108,189),tread=(166,97,190))
            for k,v in r['files'].items():
                read(v)
                b=a.import_ref(k,ROOT/v['path'])
                ids[k]=b
                decorate(c,{'smooth':'receiver','relieved':'receiver','wheel-center':'wheel','liner_contact':'tread'}.get(k,k),b)
            stack=['bearing1','inner','outer','bearing2']
            cap=['wheel-center','liner_contact','nut','key']
            names=[]
            def scene(label,parts,angle=(167,174,186),target=(0,104,123),moves=None):
                names.append(label)
                view(c,label,[ids[i] for i in parts],list(angle),list(target),
                     {ids[n]:xyz for n,xyz in (moves or {}).items()})
            for i,(key,label) in enumerate([('smooth','K7 smooth'),('relieved','K9 flats')]):
                for j,(title,parts) in enumerate([('Bare shaft',[]),('First bearing',stack[:1]),
                      ('Concentric spacers',stack[:3]),('Second bearing',stack),('Wheel and lock',stack+cap)]):
                    scene(f'{5*i+j+1:02} {label} - {title}',[key]+parts)
            scene('11 Two spacers in the same gap',stack,(170,194,200),(0,113,123),
                  {'bearing1':[0,-22,0],'bearing2':[0,22,0]})
            scene('12 Socket beyond both bearings',['smooth']+stack,(112,248,178))
            scene('13 Shaft profiles',['smooth','relieved'],(186,176,240),(0,105,125),
                  {'smooth':[0,0,30],'relieved':[0,0,-30]})
            c.call('recall_named_view',dict(name=names[0]))
            doc=json.loads(a.save(path))
            r.update(model=ref(path),features=len(doc['document']['history']['features']),views=names)
            assert [v['name']for v in doc['views']]==names
            c.call('cad_new_project',{})
            replay(c,path)
            r['poses']={str(i['id']):i for i in a.bodies() if i['triangle_count']}
            assert len(r['poses'])==len(ids)
        for v in r['files'].values():read(v)
        finish(r)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='incomplete',error=str(e)[:400])
        raise
    finally:save(dest/'views.json',r)
    show(path,dest,list(enumerate(['round','first','spacers','pair','locked','lands','first9','spacers9','pair9','locked9','rings','socket','compare'])))

if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['coupon']:author(D/'coupon',coupon)
    elif sys.argv[1:]==['review']:review()
    else:raise ValueError('Use coupon or review')
