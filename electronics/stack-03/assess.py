"""S03 bounds, optical keep-outs, KiCad mating map and balance sensitivity. Units mm / g."""
from package03 import *
from balance import bounds_at_pitch
import csv
def shape(raw):
    v=np.frombuffer(raw,offset=84,dtype=[('n','<3f'),('v','<9f'),('attr','<u2')])['v'].astype(float).reshape((-1,3,3))
    t=v.mean(axis=(0,1))
    signed=np.linalg.det(v-t)/6
    return list(map(float,t+((v-t).sum(axis=1)*signed[:,None]).sum(axis=0)/(signed.sum()*4)))
def bounds(q,n):
    return q['poses'][n]
def volumes(q):
    result={}
    for label,classes in [('rigid',('hub','boots','power','board screws')),('plus_routes',('hub','boots','power','board screws','loom '))]:
        ids={i for group,allids in q['groups'].items()if group.startswith(classes)for i in allids}
        rows=[v for n,v in q['poses'].items() if q['parts'][n] in ids and n!='hub Original']
        lo,hi=[[round(op(c),3)for c in zip(*(v[j]for v in rows))]for j,op in enumerate([min,max])]
        result[label]=dict(bounds=[lo,hi],span_mm=[round(y-x,2)for x,y in zip(lo,hi)])
    return result
def optics(q):
    # R09 conventions. Enclose the entire rectangular viewing frustum, not a set of sample rays.
    use={n:(lo,hi) for n,(lo,hi) in q['poses'].items()if all(q['parts'][n]not in q['groups'][g]for g in ('station','hub','fixture','checks'))}
    with NativeCadClient(timeout_seconds=210)as c:
        for n in ('Arm 1','Arm -1'):
            c.call('cad_new_project',{})
            src=q['geometry'][n]['file']
            c.call('solid_import_step',dict(file_name=Path(src['path']).name,data_base64=base64.b64encode(read(src)).decode()))
            i,=pose(c)
            m,v=mesh(c,i)
            assert m['mesh']==q['geometry'][n]['mesh']
            del use[n]
            for j,t in enumerate(v):use[n+' triangle '+str(j)]=(t.min(axis=0),t.max(axis=0))
    result={}
    for tag,axis,sign,org,angles in [('Floor',2,-1,[119.812,0,115],[41,66]),('Thermal',0,1,[145.112,13,173.2],[56,42]),('Depth',0,1,[145.162,0,128],[60,60])]:
        candidates=[]
        for n,(lo,hi)in use.items():
            dz=sign*((hi if sign>0 else lo)[axis]-org[axis])
            if dz<=0:continue
            axes=[j for j in range(3)if j!=axis]
            exclusion=max(max(lo[i]-org[i],org[i]-hi[i],0)-dz*math.tan(math.radians(ang/2)) for i,ang in zip(axes,angles))
            candidates.append((round(float(exclusion),3),n))
        result[tag]=dict(angles_deg=angles,origin=org,bounds_screened=len(use),nearest_axis_exclusions=sorted(candidates)[:4],candidates=[n for margin,n in candidates if margin<=0])
    for n,b in q['poses'].items():
        if n.startswith('Light '):
            d,part=min((gap(b2,b),k)for k,b2 in use.items())
            result[n]=dict(min_bounds_gap=round(d,4),nearest=part)
    return result
def moment(items):
    front=sum(g*x for g,x,z in items.values())
    down=sum(g*(123-z) for g,x,z in items.values())
    t=math.atan2(front,down)
    return dict(front_gmm=round(front,2),down_gmm=round(down,2),nose_down_deg=round(math.degrees(t),2),rear_dz_mm=round(128*math.sin(t)+65*(1-math.cos(t)),2))
def balances(q,before):
    prior=load(BASE/'joint-static.json')['mass']
    nominal=load(OUT/'slices.json')['grams']
    supported=load(OUT/'supported.json')['grams']
    m=prior['electronics_g_x_z']
    m['R09'][1]+=8
    for n,rec in prior['sliced'].items():
        read(rec['source'])
        x,y,z=before['geometry'][n]['xyz_mm']
        m[n]=[rec['grams'],x,z]
    for name in ('Arm 1','Arm -1'):
        x,y,z=q['geometry'][name]['xyz_mm']
        m[name]=[nominal[name+' inboard down']['grams'],x,z]
    # Board allowance concentrated near center, mid package. No extra structure charged to the rear test.
    m['G']=[35,73,95]
    stl=load(K22/'carrier/build.json')['parts']['carrier']
    assert stl['step']==load(OUT/'k22.json')['parts']['carrier']
    j=load(K22/'plate/verified.json')['job']
    assert j['geometry']['passed']
    x,y,z=shape(read(stl['stl']))
    alt={k:v for k,v in m.items()if k not in ('K21 cradle','K21 shoe')}
    alt['K22 carrier']=[j['grams'],x,z]
    results={}
    for name,case in [('K21',m),('K22',alt)]:
        results[name]=dict(masses_g_x_z=case,under=moment(case),rear=moment(case|{'G':[35,-69,117.5]}),
           board_grams={str(g):moment(case|{'G':[g,73,95]})for g in (25,35,45)})
    results['supported_arms_consumption_g']=sum(supported[n+' inboard down']['grams']for n in ('Arm 1','Arm -1'))
    results['unsupported_arm_mass_proxy_g']=sum(m[n][0]for n in ('Arm 1','Arm -1'))
    return results
def pinmap(q):
    rows=list(csv.reader((P/'placement.csv').read_text(encoding='utf-8-sig').splitlines()))
    con={}
    for n,mpn,_,side,u,v,angle in rows[1:]:
        if not n.startswith('J'):continue
        assert side=='Top'
        target,=[k for k in q['poses']if k.split()[0]==n]
        con[n]=dict(part=mpn,anchor_world=[round(101-float(v),3),round(float(u)-34,3),100.5],
            exit_axis={'J2':'-Y','J3':'+X'}.get(n,'-Z'),gauge=target,bounds=q['poses'][target])
    assert len(con)==10
    return con
def main():
    q=load(OUT/'assembly.json');before=load(BASE/'joint.json')
    r=dict(model=q['model'],script=ref(OUT/'assess.py'),sources=[ref(p)for p in (OUT/'assembly.json',OUT/'slices.json',OUT/'supported.json',OUT/'k22.json',BASE/'joint-static.json',K22/'carrier/build.json',K22/'plate/verified.json',OUT/'slices.py',BASE.parent/'hub-r09/fit.py')],
        power_connectors=pinmap(q),old=volumes(before),current=volumes(q),pitch=bounds_at_pitch(q),balance=balances(q,before),optics=optics(q))
    save(OUT/'metrics.json',r)
    print('boxes',r['old'],r['current'])
    for n in ('K21','K22'):print(n,r['balance'][n]['under'],r['balance'][n]['rear'])
    print('sight',[(k,v.get('candidates',v.get('min_bounds_gap')))for k,v in r['optics'].items()])
if __name__=='__main__':main()

