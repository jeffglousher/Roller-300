"""Read-only K19/R09 native replay, then temporary fit gauges in a private Limo worker.
Output is a dimension audit only. No project or production CAD is saved.
"""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path.insert(0,str(ROOT/'design/modular-drive'))
from common import Maker, NativeCadClient, ref, read, load, save, replay, runtime_receipt
from check_battery_corridors import occurrences,query
class Probe(Maker):
    def call(self,method,args):return self.c.call(method,args)

def box(b):
    return [b['bbox_min'],b['bbox_max']]
def shift(b,delta):
    return [[x+y for x,y in zip(p,delta)] for p in b]
def gap(a,b):
    return math.sqrt(sum(max(0,u-q,p-v)**2 for u,v,p,q in zip(*a,*b)))
def bounds(bs):
    return [[f(col) for col in zip(*(b[i] for b in bs))] for i,f in enumerate((min,max))]
def run():
    assert __debug__
    paths=[ROOT/p for p in ('design/roller-k19/final/views.json','design/roller-k19/interface/interface.json',
          'electronics/hub-r09/harness/check.json','electronics/docking/side/balance/measurements.json',
          'electronics/docking/side/balance/check.py')]
    k,interface,h,mass=[load(p) for p in paths[:4]]
    assert k['runtime']==runtime_receipt() and k['model']==interface['model']
    assert h['model']==mass['mesh']['source']
    for m in (k,h):read(m['model'])
    read(interface['step'])
    out=dict(scope='Nominal boxes at the K14 forward balance trial in K19 coordinates. mm and mm3. No fasteners, mounts or cable sweeps added.',sources=[ref(p) for p in paths+[Path(__file__)]],
        K19=k['model'],R09=h['model'],runtime=k['runtime'],release=False)
    # Retain the previous mass trial and reference translation. This does not measure trim.
    dx=91.188194832908-16.375768895077
    dz=115-147.8
    with NativeCadClient(timeout_seconds=200) as c:
        replay(c,ROOT/h['model']['path'])
        bodies=Probe(c).bodies()
        assert len(bodies)==h['body_count']
        actual={b['id']:box(b) for b in bodies}
        assert set(h['ids'].values())==set(actual)
        hparts={name:shift(actual[i],[dx-33,0,dz]) for name,i in h['ids'].items()}
        hbox=bounds(hparts.values())
        print('Hub actual union',hbox,flush=True)
        out['hub_bounds']=hbox
        out['hub_highlights']={n:hparts[n] for n in ['Power boot','GH cable','Floor lens','Thermal lens','Depth lens','Back','Cover','PCB']}
        gauges={'bank':[[-128,-25,36],[19,25,80]],'C1_reservation':[[19,-21,41],[55,21,75]],
                'R09_union':hbox, 'G_reservation':[[47,59.7,72],[133,76.3,128]]}
        # Round the measured union outwards to 0.01 mm for repeatable native sketches.
        gauges['R09_union']=[[f(x*100)/100 for x in row] for f,row in zip((math.floor,math.ceil),hbox)]
        out['gauges']=gauges
        c.call('cad_new_project',{})
        replay(c,ROOT/k['model']['path'])
        m=Probe(c)
        initial=m.bodies()
        assert {str(b['id']):b for b in initial}==k['poses']
        m.ids={b['id'] for b in initial}
        parts={'frame':k['singles']['frame']} | {s+'.'+n:i for s in ('left','right') for n,i in k[s].items()}
        kb={n:box(k['poses'][str(i)]) for n,i in parts.items()}
        ids={}
        for n,b in gauges.items():
            print('Adding',n,b,flush=True)
            ids[n]=m.box(n,b[0],[round(v-u,2) for u,v in zip(*b)])
        before={b['id']:box(b) for b in m.bodies()}
        for n,i in ids.items():
            assert all(math.dist(a,b)<.001 for a,b in zip(before[i],gauges[n])),(n,before[i],gauges[n])
        active=occurrences(c,set(parts.values())|set(ids.values()))
        occ={v['body_id']:v for v in active}
        out['against_K19']={}
        for name,b in gauges.items():
            results={}
            best=math.inf
            for lb,n in sorted((gap(b,other),n) for n,other in kb.items()):
                if lb>max(best,8)+0.001:break
                q=query(c,occ[ids[name]],occ[parts[n]])['pair']
                dist,v=(round(q[x],5) for x in ('minimum_clearance_mm','overlap_volume_mm3'))
                best=min(best,dist)
                results[n]=dict(gap=dist,overlap=v)
            out['against_K19'][name]=results
            print(name,results,flush=True)
        out['between_gauges']={a+' / '+b:round(gap(gauges[a],gauges[b]),4) for a in gauges for b in gauges if a<b}
        # 9 mm straight driver gauge, vertical ray from washer plane.
        out['tool_paths']=[]
        for t in interface['tool_approaches']:
            x,y=t['axis_xy_mm']
            starts=[x,y,t['seat_z']]
            distances={n:round(gap([[x,y,starts[2]],[x,y,500]],b)-4.5,4) for n,b in gauges.items() if b[1][2]>=starts[2]}
            out['tool_paths'].append(dict(start=starts,radial_gap=distances))
        for m in (k,h):read(m['model'])
    save(D/'fit.json',out)
if __name__=='__main__':run()
