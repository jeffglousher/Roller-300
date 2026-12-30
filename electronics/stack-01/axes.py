"""Analyze K21 hole centers from native history independent of sketch labels.
Reject any unexpected displacement before testing the stack.
"""
from geometry import *
def audit21():
    K21=ROOT/'design/roller-k21'
    out={};models={};steps={}
    for directory,parts in [('core',['frame']),('lower',['cradle','shoe']),('fixtures',['post'+str(i)for i in range(4)]+['shoe-fix'+str(i)for i in range(4)]+['band-96','band-54'])]:
        r=load(K21/directory/'build.json')
        assert r['status']=='replayed' and r['runtime']==k['runtime']
        d=native(r['model'])
        centers={}
        for s in d['sketches']:
            e=s['snapshot']['entities'][0][1]
            if e['type']=='circle':
                x,y=e['center'].values()
                centers[s['name']]=[x,y,round(2*e['radius'],4)]
                assert (abs(x),abs(y))!=(10,50),(s['name'],x,y)
        out[directory]=dict(source=r['model'],circle_x_y_d=centers)
        models[directory]=(d,r)
    with NativeCadClient(timeout_seconds=140)as c:
        for folder,(d,r)in models.items():
            c.call('cad_new_project',{})
            p=accept(c,d)
            print(folder,len(out[folder]['circle_x_y_d']),flush=True)
            for n,b in r['parts'].items():
                if n not in ('frame','cradle','shoe','band-96','band-54') and not n.startswith(('post','shoe-fix')):continue
                i=b['body'];assert i in p
                steps[n]=b['step'];read(steps[n])
                if n in ('frame','cradle','shoe'):
                    q,v=mesh(c,i)
                    assert list(q['mesh'].values())==[1,0,0]
                    z={'frame':82,'cradle':82,'shoe':34}[n]
                    coords=([(x,y)for x in (-11,11)for y in (-49,49)]if n!='shoe' else [(x,y) for x in (-111,-31)for y in (-35.5,35.5)])
                    if n=='cradle':
                        coords.extend((x,y) for x in (-11,11) for y in (-34,34))
                    pts=v.reshape((-1,3))
                    for x,y in coords:
                        z=30 if abs(y)==34 else z
                        m=pts[(abs(pts[:,0]-x)<3.8)&(abs(pts[:,1]-y)<3.8)&(abs(pts[:,2]-z)<.001)]
                        assert len(m)>10 and math.dist((m.min(0)+m.max(0))/2,[x,y,z])<.005,(n,x,y)
                    out[folder][n]=q
    save(D/'axis.json',dict(parts=steps,models=out,source=ref(D/'axes.py')))
if __name__=='__main__':audit21()

