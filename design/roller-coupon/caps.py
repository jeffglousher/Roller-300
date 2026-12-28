"""M5. Separate axial keepers. Stock hardware represented by clearance envelopes."""
from coupon import *
from slices import slice_one

def keeper(a,k,y0,y1,bolt,inner):
    cap=a.box(k+' flange',[-42,y0,123],[84,y1-y0,11])
    arch=a.ring(k+' crown',74,0,y0,y1)
    a.combine(arch,a.box(k+' limits',[-30,y0-1,123.2],[60,y1-y0+2,38]),'intersect')
    a.combine(cap,arch)
    a.bore(cap,k+' shoulder',55.5,y0-1,y1+1)
    a.bore(cap,k+' seat',62.2,89 if inner else y0-1,y1+1 if inner else 124.3)
    for x in (-36.5,36.5):
        name=k+str(x)
        # 45 degree gable tangent to a 5.5 bore. The axial end face goes on the bed.
        a.zhole(cap,name,5.5,x,bolt,122,135)
        d=a.box(name+' roof',[x-2.75,bolt-2.75,122],[5.5,5.5,14])
        a.c.call('solid_move_copy',dict(body_ids=[d],copy=False,translation=dict(x=0,y=0,z=0),
               rotation=[0,0,math.sin(math.pi/8),math.cos(math.pi/8)],pivot=dict(x=x,y=bolt,z=0)))
        a.combine(d,a.box(name+' clip',[x-2,bolt if inner else bolt-4,121],[4,4,16]),'intersect')
        a.combine(cap,d,'cut')
    return cap

def make(a,export,r):
    r['inputs'] += [ref(C/'integral/build.json')]
    for k,lo,hi,y,inside in [('keeper-in',85.3,103,95,True),('keeper-out',110,127.3,117,False)]:
        export(k,keeper(a,k,lo,hi,y,inside),'inboard down' if inside else 'outboard down')
    # All fasteners inserted from the top, washers both ends, locks underneath.
    for k,x,y,top,diam,length,h,hd,wd,wt,nd in [
            ('M4',14.95,19,143,4,100,4,7,9,.8,8.2),
            ('M5',36.5,95,134,5,90,5,8.5,10,1,9.3)]:
        tip=top+wt-length
        b=cylinder_z(a,k+' shaft',diam,tip,top+wt+.1,x,y)
        for label,d,z1,z2 in [('head',hd,top+wt,top+wt+h),('top',wd,top,top+wt),
                              ('bottom',wd,54-wt,54),('lock',nd,49-wt,54-wt)]:
            a.combine(b,cylinder_z(a,k+label,d,z1,z2,x,y))
        export(k,b,None)

def plates():
    out=C/'retainers'
    out.mkdir()
    d=receipt(__file__)|dict(plates={},slices=ref(C/'slices.py'),engine=digest(slicer.INSTALL/'BambuStudio.dll'),exe=digest(slicer.INSTALL/'bambu-studio.exe'))
    for k,v in load(C/'caps/build.json')['parts'].items():
        if k.startswith('keeper-'):
            p=slice_one(k,v,4,out/(k+'.3mf'))
            print(k,p['estimate_g'],{x:len(y) for x,y in p['flags'].items()},flush=True)
            d['plates'][k]=p
    finish(d)
    d['status']='sliced'
    save(out/'plates.json',d)

if __name__=='__main__':
    if sys.argv[1]=='caps':author(C/'caps',make)
    elif sys.argv[1]=='retainers':plates()
    else:raise ValueError(sys.argv)
