"""S05. Open battery slot in the fixed lower frame. Inherit the S03 module datums and cable routes."""
from pathlib import Path
import sys
D5=Path(__file__).resolve().parent
sys.path.insert(0,str(D5.parent/'stack-04'))
from package04 import *

def inputs():
    f=load(K22/'review/views.json')['files']
    return {n:f[n] for n in ('frame','post0','post1','post2','post3')} | {'slot':load(D5/'frame.json')['frame']['step']}

def package(rows):
    a=Package();a.load_core(dx=49.812)
    a.d['document']['name']='Roller 300 / S05 / direct battery slot'
    a.group='tie'
    frame=a.parts['frame'];a.expect.pop(frame)
    original=next(f for f in a.d['body_features']if f.get('body_id')==frame)
    original.update(file_name='K21 frame.step',name='K21 frame',data_base64=base64.b64encode(read(rows['frame'])).decode())
    a.hist['features'][original['feature_id']-1]['name']='K21 frame'
    a.paint(frame,'K21',SLATE)
    def insert(name,part,col):
        i=a.add(name,col)
        a.action('import_step','S05 '+name,file_name=part+'.step',body_id=i,data_base64=base64.b64encode(read(rows[part])).decode())
        return i
    box=a.solid;ft=a.feature
    insert('Slot frame','slot',TIE)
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


