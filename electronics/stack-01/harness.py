"""Mating allowances and swept service volumes in K20 world mm. No production wire lengths."""
from engine import *
PURPLE=(144,96,209); GOLD=(235,172,50); GREEN=(105,198,149)
GRAY=(81,91,111); RED=(217,77,65); LIGHT=(189,218,234); BLUE=(67,154,214)
def outfit(a):
    b=a.solid
    a.group='boots'
    # Rigid exposed envelopes from a connector face or pin tips outward.
    b('J2 C exposed',[73,61.4,144.5],[12,8,22],PURPLE)
    b('J3 A exposed',[35,61.8,67],[29.5,11,16],GOLD)
    b('J1 POWER',[65,69,104.25],[7,10,11.5],GREEN)
    b('J4 CUT',[90,77,133],[10,17,11],RED)
    for j,x,u in [(5,117,44.46),(6,117,55.46),(7,69,42.46),(8,69,53.46),(10,117,9.4)]:
        b('J'+str(j)+' plug',[x-3,73.5,144-u-2.54-4.5],[6,11.5,9],GRAY if j<7 else BLUE)
    a.group='fixture'
    b('J9 SERVICE',[65,69,127.5],[6,14,8],LIGHT)
    # Connector-side planning polylines, not bent-cable solids. Adjacent cylinders touch or overlap.
    a.routes={}
    def route(name,d,col,pts):
        a.group='loom '+name
        ds=list(map(math.dist,pts,pts[1:]))
        a.routes[name]=dict(waypoints_mm=pts,diameter=d,chord_total_mm=round(sum(ds),2))
        for j,(x,y,t) in enumerate(zip(pts,pts[1:],ds)):
            b(name+' '+str(j+1),x,[d,t],col,rotation([(v-u)/t for u,v in zip(x,y)]))
    route('PD',4.6,PURPLE,[[49,0,57],[56,0,57],[61,8,57],[61,43,57],[56,54,67],[56,54,159],[60,56,174],[70,62,181],[79,65.4,175],[79,65.4,166.5]])
    route('PI',3.8,GOLD,[[35,67.3,75],[28,67.3,75],[26,59,75],[33,52,75],[45,52,80],[49,62,87],[48,81,97],[48,81,154],[41,73,168],[26,57,171],[25,-10,171],[29,-17,159],[34.8,-17,159]])
    route('FC',3.5,GREEN,[[68.5,79,110],[68.5,86,110],[55,92,119],[55,92,160],[46,86,176],[18,53,183],[16,14,181],[23,6,165.7],[34.8,6,165.7]])
    route('PWM1',2.6,BLUE,[[69,85,99],[69,94,99],[70,98,145],[74,90,163],[84,69,173],[84,47,173]])
    route('PWM2',2.6,BLUE,[[69,85,88],[69,89,88],[73,94,88],[77,98,145],[81,90,163],[91,69,173],[91,47,173]])
    route('RUN',2.6,BLUE,[[117,85,132.06],[117,94,132.06],[115,96,153],[103,80,172],[98,65,173],[98,47,173]])
    # Keep gauges hidden in all operating views and out of the installed collision set.
    a.group='checks'
    b('Plug corridor',[19,-21,41],[36,42,34],PURPLE)
    b('Plug release',[19,-21,41],[56,42,34],PURPLE)
    b('Shoe travel',[-298,-25,34],[319,50,46],LIGHT)
    b('Cheek travel',[-292,-26.6,34],[269,53.2,9],LIGHT)
    b('Ear travel',[-210,-40,34],[187,80,4],LIGHT)
    b('Bands travel',[-266,-27.4,33.2],[222,54.8,47.6],LIGHT)
    b('Channel',[-20,-27,34],[40,54,48],LIGHT)
    for x in (-11,11):
        for y in (-49,49):
            b('Driver '+str(x)+' '+str(y),[x,y,0],[9,39.4],LIGHT)
    for y in (-34,34):
        b('Shoe key '+str(y),[-31,y,40.6],[8,165],LIGHT)
        socket=b('Shoe socket '+str(y),[-31,y,0],[9,27.5],LIGHT)
        a.feature(socket,[-31,y,20],[4.2,10],'cut')
    for sign in (-1,1):
        for y in (-49,49):
            b('M4 access '+str(sign)+' '+str(y),[6.9 if sign>0 else -47,y-3.5,60.1],[40.1,7,3.2],LIGHT)

