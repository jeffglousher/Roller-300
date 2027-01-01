"""Sensitivity on the S05 mass assumptions. Native STL tetrahedra, slice mass proxies."""
import struct
from carrier32 import *


def properties(ref):
    stl=k.read(ref)
    mass=x=z=0.
    for tri in struct.iter_unpack('<12fH',stl[84:]):
        a,b,c,d,e,f,g,i,j=tri[3:12]
        q=(a*(e*j-f*i)-b*(d*j-f*g)+c*(d*i-e*g))/6
        mass+=q
        x+=q*(a+d+g)/4
        z+=q*(c+f+j)/4
    return abs(mass),x/mass,z/mass


def moment(items,rear):
    front=sum(m*x for m,x,z in items.values())
    down=sum(m*(123-z)for m,x,z in items.values())
    t=math.atan2(front,down)
    def contact(z):
        return [round(rear*math.cos(t)+(z-123)*math.sin(t),3),
                round(123-rear*math.sin(t)+(z-123)*math.cos(t),3)]
    return dict(front_gmm=front,down_gmm=down,nose_down_deg=math.degrees(t),
                pack_face_center=contact(58),pad_center=contact(37))


def estimate():
    refs=[k.ref(q)for q in (S/'balance.json',DATA/'slice.json',DATA/'build.json',prior.P/'build.json',
          prior.D/'slices/lower/evidence.json',prior.D/'slices/arches/evidence.json',h.D/'slicing.json',Path(__file__))]
    old,sliced,build,body,lower,arches,lids=[json.loads(k.read(q))for q in refs[:-1]]
    mass=old['cases']['S05']['masses_g_x_z'].copy()
    del mass['frame']
    frame,lid=[properties(h.parts()[n]['stl']) for n in ('frame','lid')]
    upper=lids['grams']*2*lid[0]/(frame[0]+2*lid[0])
    mass['lids']=[upper,*lid[1:]]
    for label,total in [('base',lower['grams']),('arch',arches['grams'])]:
        mass[label]=[total,*properties(body['parts'][label]['stl'])[1:]]
    states={}
    for name,rear in [('K31',-128),('K32',REAR)]:
        case=mass.copy()
        if name=='K32':
            case['A110B']=[510,(FRONT+REAR)/2,58]
            case['Lower frame']=[sliced['grams'],*properties(build['part']['stl'])[1:]]
        states[name]=dict(masses_g_x_z=case,nominal=moment(case,rear),
             board_mass_cases={str(g):moment(case|{'G':[g,73,95]},rear)for g in (25,45)},
             rear_floor_deg=math.degrees(math.asin(123/math.hypot(rear,93))-math.atan2(93,-rear)))
    return dict(sources=refs,states=states,
                limits='S05 proxies with K31 frame. Omitted drive and fastener moments, wires, flex and dynamics. Measure before committing wall geometry.')


if __name__=='__main__':
    assert __debug__ and not (D/'balance.json').exists()
    report=estimate()
    print(json.dumps(report['states'],indent=1))
    k.save(D/'balance.json',report)
