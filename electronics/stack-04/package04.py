"""S04. Open battery slot in the fixed lower frame. Inherit the S03 module datums and cable routes."""
from pathlib import Path
import sys
D4=Path(__file__).resolve().parent
S3=D4.parent/'stack-03'
sys.path.insert(0,str(S3))
from package03 import *

def inputs():
    f=load(K22/'review/views.json')['files']
    return {n:f[n] for n in ('frame','carrier','post0','post1','post2','post3')}

def package(rows):
    a=Package();a.load_core(dx=49.812)
    a.d['document']['name']='Roller 300 / S04 / direct battery slot'
    a.group='tie'
    frame=a.parts['frame'];a.expect.pop(frame)
    original=next(f for f in a.d['body_features']if f.get('body_id')==frame)
    original.update(file_name='K21 frame.step',name='K21 frame',data_base64=base64.b64encode(read(rows['frame'])).decode())
    a.hist['features'][original['feature_id']-1]['name']='K21 frame'
    a.paint(frame,'K21',SLATE)
    def insert(name,part,col):
        i=a.add(name,col)
        a.action('import_step','S04 '+name,file_name=part+'.step',body_id=i,data_base64=base64.b64encode(read(rows[part])).decode())
        return i
    box=a.solid;ft=a.feature
    # Fixed lower chassis member. Retain bumper rails, four posts, arm feet and port-end stop.
    beam=insert('Slot frame','carrier',TIE)
    # Open the floor into the existing third vent. The seat now consists of two side lands
    # and the transverse front stop. Eliminate both dummy-gate screw holes.
    ft(beam,[-124,-17,29],[92,34,9],'cut')
    for y in (-35.5,35.5):
        ft(beam,[-114,y-3,30],[6,6,7.2])
    # A shallow relief keys each loop underneath, with the bottom 0.6 above the skids.
    for x in (-91,-49):
        ft(beam,[x-6.5,-30,29],[13,60,2.4],'cut')
    def hardware(name,x,y,seat,length,nut,group='M4'):
        a.group=group
        title=name+str((x,y))
        box('Bolt '+title,[x,y,seat-.8],[4,length],STEEL)
        box('Head '+title,[x,y,seat-4.8],[7,4],STEEL)
        w=box('Washer '+title,[x,y,seat-.8],[9,.8],STEEL)
        ft(w,[x,y,seat-1],[4.5,2],'cut')
        q=box('Nut '+title,[x,y,nut],[7,3.2],STEEL)
        ft(q,[x,y,nut-.1],[4,4],'cut')
    for sy in (-1,1):
        a.group='arms'
        tie=box('Arm '+str(sy),[-17,28 if sy>0 else -40,34],[52.5,12,6],AQUA)
        for x in (-11,11):
            y=34*sy
            ft(tie,[x,y,32],[4.5,10],'cut')
            hardware('Arm ',x,y,30,16,40,'arm bolts')
        def block(x,y,z,l,w,t):
            ft(tie,[x,y if sy>0 else -y-w,z],[l,w,t])
        block(24,32,38,10,12,69.2)
        block(24,32,107.2,88,12,8)
        block(33,34,89,5,8,19)
        block(33,34,98,9,8,10)
        for x in (53.812,103.812):
            y=38*sy
            ft(tie,[x,y,106],[3.5,11],'cut')
            a.group='hub screws'
            tag=str(x)+' '+str(y)
            box('M3 hub '+tag,[x,y,104.1],[3,16],STEEL)
            box('Head hub '+tag,[x,y,120.1],[5.5,2.5],STEEL)
            nut=box('Nut hub '+tag,[x,y,104.7],[6.2,2.5],STEEL)
            ft(nut,[x,y,104],[3,5],'cut')

        # Two ledges per arm. M3x14 from the service side, nut on top of the ledge.
        y=48 if sy==1 else -30
        for x in (49,97):
            ft(tie,[x-4,41 if sy==1 else -34,104.5],[8,11 if sy==1 else 8,5])
            ft(tie,[x,y,100.5],[7.5,9])
            if sy<0:ft(tie,[x-3.5,-33.5,109.5],[7,8,7],'cut')
            ft(tie,[x,y,99],[3.5,12],'cut')
            a.group='board screws'
            tag=str(x)+' '+str(y)
            box('PCB shank '+tag,[x,y,98.99],[3,14],STEEL)
            box('PCB head '+tag,[x,y,96.49],[5.5,2.5],STEEL)
            nut=box('PCB nut '+tag,[x,y,109.5],[6.2,2.5],STEEL)
            ft(nut,[x,y,109],[3,4],'cut')
    a.group='battery'
    box('A110B',[-128,-25,36],[147,50,44],AMBER)
    a.group='straps'
    for x in (-91,-49):
        loop=box('Band '+str(x),[x-5,-30.4,30.6],[10,60.8,50.2],DARK)
        ft(loop,[x-6,-29.6,31.4],[12,59.2,48.6],'cut')
    for idx in range(4):
        a.group='M4'
        insert('K21 post '+str(idx),'post'+str(idx),STEEL)
    a.group='bank cable'
    box('C1 boot',[19,-8,52],[30,16,10],VIOLET)
    a.group='station'
    box('A1903',[-151,-51.5,6.5],[23,103,103],DARK)
    box('Dock backing',[-157,-76,4],[6,152,112],SLATE)
    for s in (-1,1):
        box('Dock stop '+str(s),[-151,58*s-5,30],[23,10,14],MINT)

    wiring(a)

    a.group='checks'
    b=a.solid
    b('Pack sweep',[-298,-25,36],[317,50,44],MINT)
    for x in (-91,-49):
        for s in (-1,1):
            b('Thread '+str((x,s)),[x-5.5,s*30-.8,0],[11,1.6,185],MINT)
        b('Grip '+str(x),[x-10,-11,80.8],[20,22,185],MINT)
    for s in (-1,1):
        for x in (-11,11):
            b('K21 tie key '+str((s,x)),[x,49*s,0],[9,66.2],MINT)
            b('K21 arm key '+str((s,x)),[x,34*s,0],[9,25.2],MINT)
            b('K21 nut entry '+str((s,x)),[11 if x>0 else -46,49*s-3.5,86.1],[35,7,3.2],MINT)
    return a

# Match the inherited S03 flexible leads, dropping only the obsolete empty shoe channel.
def wiring(a):
    b=a.solid
    prior=load(BASE/'joint.json')
    # Propagate the same boot sizes and pin-tip extensions. No changes to the board or harness specification.
    for name,i in prior['parts'].items():
        if i not in prior['groups']['boots']+prior['groups']['fixture']:continue
        a.group='boots' if i in prior['groups']['boots'] else 'fixture'
        (x,y,z),(u,v,w)=prior['poses'][name]
        r=[round(f,3)for f in (166-u,110-w,162.5-v)]
        dimensions=[round(f,3)for f in (u-x,w-z,v-y)]
        b(name,r,dimensions,{'J1':GREEN,'J2':PURPLE,'J3':GOLD,'J4':RED,'J5':GRAY,'J6':GRAY,'J9':LIGHT}.get(name.split()[0],BLUE))
    a.routes={}
    def route(name,d,col,pts):
        a.group='loom '+name
        ds=list(map(math.dist,pts,pts[1:]))
        a.routes[name]=dict(waypoints_mm=pts,diameter=d,chord_total_mm=round(sum(ds),2))
        for j,(x,y,t) in enumerate(zip(pts,pts[1:],ds)):
            b(name+' '+str(j+1),x,[d,t],col,rotation([(v-u)/t for u,v in zip(x,y)]))

    route('PD',4.6,PURPLE,[[49,0,57],[60,0,57],[71,-8,57],[79,-25,57],[79,-57,57],[82,-68,63],[87,-74,75],[87,-74,87],[87,-68,97.1],[87,-56.5,97.1]])
    route('PI',3.8,GOLD,[[131,35,95.2],[139,35,95.2],[143,44,95.2],[143,55,97],[136,63,99],[118,64,104],[63,64,118],[49,64,129],[49,64,152],[44,61,164],[36,51,174],[34,-8,174],[35,-15,167],[38,-17,159],[42.8,-17,159]])
    route('FC',3.5,GREEN,[[97.5,0,83.5],[97.5,0,81.5],[91,2,79.5],[80,4,79.5],[41,4,79.5],[29,4,88],[28,4,151],[32,6,161],[37,6,165.7],[42.8,6,165.7]])
    route('PWM1',2.6,BLUE,[[97,11,77.5],[97,11,69],[93,21,65],[90,44,65],[90,55,76],[90,55,146],[92,60,159],[92,57,170],[92,47,173]])
    route('PWM2',2.6,BLUE,[[97,22,77.5],[97,22,72],[97,34,68],[97,47,68],[97,55,79],[97,55,145],[99,60,159],[99,57,170],[99,47,173]])
    route('RUN',2.6,BLUE,[[49,-22.06,77.5],[49,-22.06,76.35],[47,-25.5,71],[41,-27,71],[35,-26,80],[35,-21,123],[35,-10,135],[35,44,140],[46,55,145],[75,55,155],[90,51,160],[105,52,169],[106,47,173]])
    a.group='checks'
    b('Plug corridor',[19,-21,41],[36,42,34],PURPLE)
    b('Plug release',[19,-21,41],[56,42,34],PURPLE)
    for x in (49,97):
        for y in (-30,48):b('Driver '+str((x,y)),[x,y,0],[7.5,96.49],LIGHT)
    b('Board drop',[45,-34,24],[56,86,76.5],SLATE)
    for x in (110.812,130.812):
        for y in (-22,22):b('Light '+str((x,y)),[x-3.2,y-3.2,0],[6.4,6.4,115],GOLD)



