"""Common insert section, parallel faces with centered corner fillets."""
from base import *

def square(a,name,center,r,y,z):
    h=center+r
    body=a.box(name+' first',[-center,y,123-h],[2*center,z-y,2*h])
    a.combine(body,a.box(name+' second',[-h,y,123-center],[2*h,z-y,2*center]))
    for i in (-center,center):
        for j in (-center,center):
            a.combine(body,a.ring(name+str((i,j)),2*r,0,y,z,(i,123+j)))
    a.move(body,[0,0,0],math.pi/4)
    return body

def sleeve(a,n,c,y,free):
    # Free material compressed 0.10 inside and 0.05 outside at the drive bands.
    b=square(a,n+' well',c,3.55 if free else 3.5,y,y+7.6)
    a.combine(b,square(a,n+' plug',c,.90 if free else 1,y-.2,y+8),'cut')
    for sign in (-1,1):
        for i in (0,1):
            theta=math.pi/4+i*math.pi/2
            x=c+.4 if sign==1 else -c-1.50
            a.combine(b,a.box(n+str((i,sign)),[x,y-.2,120.5],[1.1,8,5],theta),'cut')
    return b

def make(a,export,r):
    for k,c,y in [('cushion',6,56.9),('liner',8,78.5)]:
        export(k,sleeve(a,k,c,y,True),'inboard down')
        export(k+'_contact',sleeve(a,k+' seated',c,y,False),None)
    for k,w in [('tread',6.6),('tread_contact',6.4)]:
        t=a.ring(k+' tire',246,242,110.05,143.55)
        a.repeats(t,a.box(k+' keys',[120.2,110.05,123-w/2],[1.1,33.5,w],math.pi/6),mode='join')
        export(k,t,'inboard down' if k=='tread' else None)
if __name__=='__main__':author(OUT/sys.argv[1],make)
