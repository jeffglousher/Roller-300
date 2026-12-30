"""Geometric shadow screen. Count sample points reached by one or both point sources."""
import math
import json
import verify as v

def crosses(a,b,box):
    low,high=0.,1.
    for start,end,x,y in zip(a,b,*box):
        if start==end:
            if not x<=start<=y:
                return False
        else:
            p,q=sorted([(x-start)/(end-start),(y-start)/(end-start)])
            low=max(low,p)
            high=min(high,q)
            if low>high:
                return False
    return True


def study(limits=None):
    h,m=limits if limits is not None else v.instrument_limits()
    solids={k:b for k,b in (h|m).items() if k not in ('PCB','ForkL','ForkR','FloorLEDL','FloorLEDR')
            and b[0][2]<169.25 and b[1][0]>=20 and b[0][1]<78 and b[1][1]>-78}
    for s in [1,-1]:
        y=s*29
        for key,x0,x1,z0,z1 in [('rail',38,79,164,171.25),('drop',49,55,129.5,165.5),
                              ('arm',49,77,129.5,134.5)]:
            solids[key+str(s)]=([x0,y-4,z0],[x1,y+4,z1])
    results=[]
    for pitch in [-15,-10,0,10,15]:
        # Level plane in robot coordinates. Parametrize rays in camera coordinates.
        a=math.radians(pitch)
        samples=[]
        for i in range(-5,6):
            for j in range(-8,9):
                dx=math.tan(math.radians(20.5))*i/5
                dy=math.tan(math.radians(33))*j/8
                t=(123-66*math.sin(a)-5*math.cos(a))/(math.cos(a)+dx*math.sin(a))
                samples.append((66+t*dx,dy*t,118-t))
        def rays(x,y,point):
            return [k for k,box in solids.items() if crosses((x,y,169.25),point,box)]
        outer=[(67,36),(67,-36)]
        inner=[(41,21),(41,-21)]
        corner=[(41,38),(41,-38)]
        for pattern,mounts in [('outer',outer),('inside',inner),('corners',corner),
                               ('four',outer+inner),('offset',outer+[(55,19),(55,-47)])]:
            mask=[sum(not rays(x,y,p) for x,y in mounts) for p in samples]
            results.append(dict(pitch=pitch,pattern=pattern,mounts=mounts,points=len(mask),
                               blocked=mask.count(0),multiple=sum(n>=2 for n in mask),
                               centre_reached=mask[93],grid=[''.join(map(str,mask[k:k+17]))
                                                      for k in range(0,len(mask),17)]))
    return results


if __name__=="__main__":
    rows=study()
    for r in rows:
        print(r['pitch'],r['pattern'],r['blocked'],r['centre_reached'])
    v.require(json.loads(json.dumps(rows))==v.get('shadows.json'),'shadow evidence')
