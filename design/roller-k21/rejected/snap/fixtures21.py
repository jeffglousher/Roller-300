"""Installed reference volumes. Hardware is a filled keep-out in each screw station."""
from lower21 import *
SNAP=ROOT/'electronics/stack-01/assembly.json'
def make(a,export,r):
    snap=load(SNAP)
    assert snap['runtime']==BASE['runtime']
    r['inputs']+=[ref(D/'lower21.py'),ref(D/'core21.py')]
    r['electrical_snapshot']=ref(SNAP)
    r['electrical_model']=snap['model']
    # Reproduce only the envelope dimensions needed, use one decimal for nominal faces.
    p=snap['poses']
    needed=['A110B','C1 boot','Dock stop -1','Dock stop 1','A1903','Dock backing','Plug release','G PCB','J2 C exposed','hub Cover']
    r['envelopes']={k:p[k]for k in needed}
    for key,name in zip(['A110B','C1 boot','A1903','Dock stop -1','Dock stop 1','Dock backing'],
                        ['pack','boot','base','stop-R','stop-L','back']):
        lo,hi=[[round(v,3)for v in row]for row in p[key]]
        export(name,a.box(name,lo,[round(y-x,3)for x,y in zip(lo,hi)]),None)
    for x in BANDS:
        b=a.box('Band '+str(x),[x,-28.9,33.2],[10,57.8,47.6])
        a.combine(b,a.box('Pass '+str(x),[x-1,-28.1,34],[12,56.2,46]),'cut')
        export('band'+str(x),b,None)
    for key,points in [('post',POINTS),('shoe-fix',SHOE)]:
        for j,(x,y) in enumerate(points):
            label=key+str(j)
            if key=='post':
                lo,hi,h0,h1,w0,w1,n=SEAT-.8,SEAT+19.2,SEAT-4.8,SEAT-.8,SEAT-.8,SEAT,NUT+3.2
            else:
                lo,hi,h0,h1,w0,w1,n=26,38,38,42,37.2,38,30
            b=cylinder_z(a,label+' shank',4,lo,hi,x,y)
            a.combine(b,cylinder_z(a,label+' head',7,h0,h1,x,y))
            a.combine(b,cylinder_z(a,label+' washer',9,w0,w1,x,y))
            a.combine(b,nut(a,label+' hex',x,y,n))
            export(label,b,None)
    assert r['electrical_snapshot']==ref(SNAP)
if __name__=='__main__':
    assert __debug__ and runtime_receipt()==BASE['runtime']
    author(D/'fixtures',make)
