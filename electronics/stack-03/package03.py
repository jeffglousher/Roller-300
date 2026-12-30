"""S03 electronics below R09. All dimensions in K21 world mm. Native helpers operate in private processes."""
from pathlib import Path
import sys,itertools,math
OUT=Path(__file__).resolve().parent
BASE=OUT.parent/'stack-01'
sys.path.insert(0,str(BASE))
from compare import parts21
from geometry import *
from harness import PURPLE,GOLD,GREEN,GRAY,LIGHT,BLUE
from common import view
K21=ROOT/'design/roller-k21'
K22=ROOT/'design/roller-k22'
class Package(Assembly):
    def complete(self,c,include_wheels=True):
        super().complete(c,include_wheels)
        # S02 G world [65+v,62+h,144-u] -> [101-v,u-34,100.5-h].
        # Here KiCad u,v are relative to the upper left corner and h is above the populated face.
        i=self.parts['G PCB'];s=math.sqrt(.5)
        c.call('solid_move_copy',dict(body_ids=[i],translation=vec([166,110,162.5]),rotation=[0,s,-s,0],pivot=vec([0,0,0]),copy=False))
        self.expect[i]=[[45,-34,86.105],[101,52,102.70142]]
def package(rows):
    a=Package();a.load_core(dx=49.812)
    a.d['document']['name']='Roller 300 / S03 / underslung supply'
    a.group='tie'
    frame=a.parts['frame'];a.expect.pop(frame)
    original=next(f for f in a.d['body_features']if f.get('body_id')==frame)
    original.update(file_name='K21 frame.step',name='K21 frame',data_base64=base64.b64encode(read(rows['frame'])).decode())
    a.hist['features'][original['feature_id']-1]['name']='K21 frame'
    a.paint(frame,'K21',SLATE)
    def insert(name,part,col):
        i=a.add(name,col)
        a.action('import_step','K21 '+name,file_name=part+'.step',body_id=i,data_base64=base64.b64encode(read(rows[part])).decode())
        return i
    cradle=insert('K21 cradle','cradle',TIE)
    a.group='sled'
    shoe=insert('K21 shoe','shoe',PWR)
    box=a.solid;ft=a.feature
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
    for x in [-96,-54]:insert('Webbing '+str(x),'band'+str(x),DARK)
    for idx in range(4):
        a.group='M4'
        insert('K21 post '+str(idx),'post'+str(idx),STEEL)
        a.group='shoe bolts'
        insert('K21 shoe bolt '+str(idx),'shoe-fix'+str(idx),STEEL)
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
    b('K21 shoe sweep',[-298,-25,34],[320,50,46],MINT)
    b('K21 wing sweep',[-292,-42,34],[269,84,3.2],MINT)
    b('K21 raised sweep',[-292,-28.1,34],[269,56.2,11],MINT)
    b('K21 strap sweep',[-266,-28.9,33.2],[222,57.8,47.6],MINT)
    for s in (-1,1):
        for x in (-11,11):
            b('K21 tie key '+str((s,x)),[x,49*s,0],[9,66.2],MINT)
            b('K21 arm key '+str((s,x)),[x,34*s,0],[9,25.2],MINT)
            b('K21 nut entry '+str((s,x)),[11 if x>0 else -46,49*s-3.5,86.1],[35,7,3.2],MINT)
        for x in (-111,-31):
            b('K21 shoe key '+str((s,x)),[x,35.5*s,42],[8,165],MINT)
            b('K21 shoe nut '+str((s,x)),[x,35.5*s,0],[10,26],MINT)
    return a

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
    b('Channel',[-20,-27,34],[40,54,48],LIGHT)
    for x in (49,97):
        for y in (-30,48):b('Driver '+str((x,y)),[x,y,0],[7.5,96.49],LIGHT)
    b('Board drop',[45,-34,24],[56,86,76.5],SLATE)
    for x in (110.812,130.812):
        for y in (-22,22):b('Light '+str((x,y)),[x-3.2,y-3.2,0],[6.4,6.4,115],GOLD)

