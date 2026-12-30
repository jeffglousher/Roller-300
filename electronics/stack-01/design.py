"""S01 packaging trial. Independent K20 frame derivative, never overwrite source CAD."""
from engine import *
SLATE=(88,115,143); AQUA=(38,154,167); TIE=(48,132,156); PWR=(53,119,183)
DARK=(40,50,65); AMBER=(235,159,59); STEEL=(182,195,209); RED=(193,74,66)
MINT=(66,191,156); VIOLET=(139,114,184)
AX=rotation((1,0,0));AY=rotation((0,1,0))
def tray(a):
    a.group='sled'
    box=a.solid; ft=a.feature
    # The pack and runners remove together. Rigid channel stays clear with the sled out.
    body=box('Sliding shoe',[-122,-26.6,34],[141,53.2,2],PWR)
    for side in [-1,1]:
        y=side*34
        ft(body,[-122,25.6 if side==1 else -26.6,35],[141,1,8])
        ft(body,[-40,25.6 if side==1 else -40,34],[17,14.4,4])
        ft(body,[-31,y,32],[3.5,9],'cut')
    # Stop the cheeks and wide skirt before the tunnel. The front tongue follows pack width.
    for y0 in (25,-28):
        ft(body,[-23,y0,33],[43,3,11],'cut')
    ft(body,[19,-25,34],[2,50,6])
    for x0,w in [(-113,14),(-84,23),(-43,13),(-12,22)]:
        ft(body,[x0,-18,33],[w,36,4],'cut')
    for i,s in enumerate((-1,1)):
        y=s*34
        box('Shoe screw '+str(i),[-31,y,26],[3,12],STEEL)
        box('Shoe head '+str(i),[-31,y,38],[5.5,2.6],STEEL)
        nut=box('Shoe nut '+str(i),[-31,y,27.5],[6.2,2.5],STEEL)
        ft(nut,[-31,y,27],[3,4],'cut')
    a.group='battery'
    box('A110B',[-128,-25,36],[147,50,44],AMBER)
    for x in [-96,-54]:
        g=box('Webbing '+str(x),[x,-27.4,33.2],[10,54.8,47.6],DARK)
        ft(g,[x-1,-26.6,34],[12,53.2,46],'cut')
    a.group='bank cable'
    box('C1 boot',[19,-8,52],[30,16,10],VIOLET)
    a.group='station'
    box('A1903',[-151,-51.5,6.5],[23,103,103],DARK)
    box('Dock backing',[-157,-76,4],[6,152,112],SLATE)
    for s in (-1,1):
        box('Dock stop '+str(s),[-151,58*s-5,30],[23,10,14],MINT)
def structure(a):
    box=a.solid;ft=a.feature
    frame=a.parts['frame']
    a.paint(frame,'K20 proposed passage',SLATE)
    ft(frame,[-50,-27,50],[100,54,32],'cut')
    a.group='tie'
    tie=box('Removable load tie',[-19.7,-57,30],[39.4,114,4],TIE)
    for sy in (-1,1):
        def block(x,y,z,l,w,t,b=tie,how='join'):
            ft(b,[x,y if sy>0 else -y-w,z],[l,w,t],how)
        block(-19.7,41,34,39.4,16,20)
        block(-40,27,30,25,13,4)
        block(19.5,31,30,16,14,8)
        block(24,32,38,10,12,69.2)
        block(24,32,107.2,80,12,8)
        block(33,34,89,5,8,19)
        block(33,34,98,9,8,10)
        # Side load paths and positive dock stops run outside the sliding shoe.
        block(-128,53,30,114,10,14)
        block(-128,53,44,114,3,3)
        block(-123,56,33,100,8,8,tie,'cut')
        # M3 shoe clamp. Loose nut accessible from below.
        ft(tie,[-31,34*sy,28],[3.5,8],'cut')
        for x in (-11,11):
            y=49*sy
            ft(tie,[x,y,29],[10.4,15.2],'cut')
            ft(tie,[x,y,43.9],[4.5,11],'cut')
            ft(frame,[x,y,53],[4.5,14],'cut')
            block(x-4.5 if x>0 else -22,45.3,60,15.5,7.4,3.8,frame,'cut')
            a.group='M4'
            stamp=str(x)+' '+str(y)
            box('M4 bolt '+stamp,[x,y,45-1.6],[4,20],STEEL)
            box('M4 head '+stamp,[x,y,39.4],[7,4],STEEL)
            washer=box('Flat washer '+stamp,[x,y,43.4],[9,0.8],STEEL)
            ft(washer,[x,y,43.2],[4.5,1.2],'cut')
            nut=box('M4 nut '+stamp,[x,y,60],[7,3.2],STEEL)
            ft(nut,[x,y,59],[4,6],'cut')
        for x in (45.812,95.812):
            y=38*sy
            ft(tie,[x,y,106],[3.5,11],'cut')
            a.group='hub screws'
            tag=str(x)+' '+str(y)
            box('M3 hub '+tag,[x,y,104.1],[3,16],STEEL)
            box('Head hub '+tag,[x,y,120.1],[5.5,2.5],STEEL)
            nut=box('Nut hub '+tag,[x,y,104.7],[6.2,2.5],STEEL)
            ft(nut,[x,y,104],[3,5],'cut')
    # Open-center vertical mount clear of all through-hole tails.
    ft(tie,[88,43,107.2],[28,10,8])
    ft(tie,[65,52,58],[56,4,86])
    ft(tie,[73,51,66],[40,7,70],'cut')
    for x in (69,117):
        for z in (62,140):
            ft(tie,[x,56,z],[7.5,6],'join',AY)
            ft(tie,[x,51,z],[3.5,13],'cut',AY)
            a.group='board screws'
            tag=str(x)+' '+str(z)
            box('M3 pcb '+tag,[x,47.51,z],[3,16],STEEL,AY)
            box('Head pcb '+tag,[x,63.51,z],[5.5,2.5],STEEL,AY)
            nut=box('Nut pcb '+tag,[x,49.5,z],[6.2,2.5],STEEL,AY)
            ft(nut,[x,49,z],[3,4],'cut',AY)
    return tie
def design():
    a=Assembly();a.load_core()
    structure(a);tray(a)
    from harness import outfit
    outfit(a)
    return a
if __name__=='__main__':
    a=design();a.view('Test',a.parts.values(),[500,400,300],[0,0,123])
    with NativeCadClient(timeout_seconds=210) as c:
        p=accept(c,a.finish());a.validate(p)
        for n in ('frame','Removable load tie','Sliding shoe'):
            print(n,p[a.parts[n]])
        print('sketches',a.d['counters'])
