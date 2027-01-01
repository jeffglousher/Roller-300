"""Native reference parts for K32. Wall and stand are space reservations only."""
from carrier32 import *

G=D/'gauges'
TILT=13
RAD=math.radians(TILT)
BACK=REAR-29
PD=[[FRONT+30,0,57],[70,0,57],[76,-8,57]]+S05['routes']['PD']['waypoints_mm'][3:]


def wall_x(z):
    return (WALL-(z-123)*math.sin(RAD))/math.cos(RAD)


def cylinder(a,name,p,q,d):
    length=math.dist(p,q)
    u,v,w=[(y-x)/length for x,y in zip(p,q)]
    t=math.sqrt(2*(1+w))
    rot=[1,0,0,0]if w<-.999999 else [-v/t,u/t,0,t/2]
    b=cylinder_z(a,name,d,0,length,0,0)
    a.call('solid_move_copy',dict(body_ids=[b],copy=False,translation=dict(zip('xyz',p)),
            rotation=rot,pivot=dict(x=0,y=0,z=0)))
    return b


def build():
    src=sources()
    G.mkdir()
    files={}
    with k.NativeCadClient(timeout_seconds=150) as c:
        c.call('cad_new_project',{})
        a=h.ExactMaker(c)
        def record(name,b):
            part=a.output(G,name,b)
            files[name]=part['step']
            return b
        def cube(n,xyz,size):
            return record(n,a.box(n,xyz,size))
        cube('Pack',[REAR,-25,36],[147,50,44])
        for i,x in enumerate(BANDS):
            title='Band'+str(i)
            loop=a.box(title,[x-5,-30.4,30.6],[10,60.8,50.2])
            a.combine(loop,a.box(title+' inside',[x-6,-29.6,31.4],[12,59.2,48.6]),'cut')
            record(title,loop)
        cube('Boot',[FRONT,-8,52],[30,16,10])
        cube('Pad',[REAR-23,-51.5,6.5],[23,103,103])
        cube('Backing',[BACK,-76,4],[6,152,112])
        for sign in (-1,1):
            cube('Stop'+str(sign),[REAR-23,58*sign-5,30],[23,10,14])
            edges=[(wall_x(z)if outside else BACK,z-123)
                   for z,outside in ((14,True),(14,False),(106,False),(106,True))]
            b=h.prism(a,'Wedge '+str(sign),edges,58*sign-6,58*sign+6)
            record('Stand'+str(sign),b)
        wall=a.box('Wall datum',[WALL-6,-90,0],[6,180,207])
        a.move(wall,[0,0,0],-RAD)
        record('Wall',wall)
        for i,(p,q)in enumerate(zip(PD,PD[1:]),1):
            label='PD'+str(i)
            record(label,cylinder(a,label,p,q,4.6))
        assert len(a.ids)==len(files)
    assert src==sources()
    k.save(G/'index.json',dict(files=files,script=k.ref(Path(__file__)),inputs=src,
           runtime=V['runtime'],angle=TILT,wall=WALL,waypoints=PD,
           length=sum(map(math.dist,PD,PD[1:]))))


if __name__=='__main__':
    build()
