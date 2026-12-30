"""Static sensitivity at fixed K20 axle. Proxy masses, no charge, motor or hardware tests."""
from kit import *
from itertools import product
def bounds_at_pitch(q):
    omitted={i for g in ('station','checks','fixture') for i in q['groups'][g]}
    robot={n:b for n,b in q['poses'].items()if q['parts'][n]not in omitted and n!='hub Original'}
    sprung={n:b for n,b in robot.items() if q['parts'][n] not in q['groups']['drive'] or n=='frame'}
    rows=[]
    for angle in [-12,-10,-5,-3,0,3,5,10,12]:
        t=math.radians(angle);s=math.sin(t);c=math.cos(t)
        def pitch(x,z):
            return x*c+(z-123)*s,123+(z-123)*c-x*s
        ground,name=min((pitch(x,z)[1],n) for n,b in sprung.items()for x,z in product(*[q for i,q in enumerate(zip(*b))if i!=1]))
        xf,zf=pitch(-128,58)
        rows.append(dict(nose_down_deg=angle,ground_lower_bound_mm=round(ground,3),body=name,
                         rear_centre_delta_z_mm=round(zf-58,3),rear_centre_x_mm=round(xf,3),
                         face_skew_over_44_mm=round(44*abs(s),3),stop_to_face_skew_over_50_mm=round(50*abs(s),3)))
    return rows
def balance_offset(q,offset):
    # Same shell and populated hub allowances as docking/side/balance/check.py.
    src=load(D.parent/'docking/side/balance/measurements.json')
    assert src['mesh']['source']==src['slices']['model']==h['model']
    read(src['mesh']['source'])
    weights=src['slices']['grams']
    parts=[]
    for name,(cc,x,y,z) in src['mesh']['cm3_x_y_z'].items():
        g=weights[name]['grams'] if name in weights else cc*(1.85 if name=='PCB'else 1.28)
        parts.append((g,x,z))
    parts += [(12.1,-18,190),(10.54,17,202),(30,48.5,206),(1.7,55,162.7),(4,37,156),(12,11.5,178),(30,5,181)]
    g=sum(v[0]for v in parts)
    xc,zc=(sum(p[0]*p[i] for p in parts)/g for i in (1,2))
    base={'R09':[g,xc+33+41.812+offset,zc-32.8],'G':[35,93,101],'A110B':[510,-54.5,58]}
    cases=[]
    plates={}
    if 'K21 cradle' in q['geometry']:
        for n,key in [('frame','chassis'),('K21 cradle','cradle'),('K21 shoe','shoe')]:
            path=ROOT/'design/roller-k21'/key/'verified.json'
            job=load(path)['job']
            assert job['geometry']['passed']
            for item in job['files']:read(item)
            plates[n]=dict(source=ref(path),grams=job['grams'])

    for f in (0,.45,.7,1.):
        added={}
        for n,r in q['geometry'].items():
            x,y,z=r['xyz_mm']
            m=plates[n]['grams'] if n in plates and f>0 else f*1.28*r['volume_cm3']
            added[n]=[m,x,z]
        allparts=base|added
        front=sum(m*x for m,x,z in allparts.values())
        down=sum(m*(123-z)for m,x,z in allparts.values())
        theta=math.atan2(front,down)
        cases.append(dict(estimated_fraction_of_unsliced_solid=f,plastic_g=round(sum(p[0]for p in added.values()),2),
                          forward_gmm=round(front,2),downward_gmm=round(down,2),nose_down_deg=round(math.degrees(theta),3),
                          rear_centre_dz_mm=round(128*math.sin(theta)+65*(1-math.cos(theta)),3),
                          shift_R09_forward_for_trim_mm=round(-front/g,3)))
    return dict(source=ref(D.parent/'docking/side/balance/measurements.json'),electronics_g_x_z=base,
                sliced=plates,material_density_g_cm3=1.28,examples=cases)
def review(file,out):
    q=load(D/file)
    read(q['model'])
    v=dict(source=ref(D/file),pitch=bounds_at_pitch(q),mass=balance_offset(q,0))
    save(D/out,v)
    print(file,[(r['nose_down_deg'],r['ground_lower_bound_mm'],r['rear_centre_delta_z_mm'])for r in v['pitch']])
    print(v['mass']['electronics_g_x_z'])
    print(v['mass']['examples'])
if __name__=='__main__':
    review('assembly.json','static.json')
    if (D/'joint.json').exists():
        review('joint.json','joint-static.json')
        if (D/'trim-fit.json').is_file():
            a=load(D/'joint.json')
            t=load(D/'trim-fit.json')
            assert t['model']==a['model'] and not t['overlap']
            a['geometry'].update(t['support'])
            r=balance_offset(a,8.)
            save(D/'trim-static.json',dict(source=ref(D/'trim-fit.json'),mass=r))

