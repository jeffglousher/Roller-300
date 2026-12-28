"""Two axial TPU sleeves. Export free-state prints and distinct installed contact limits."""
from base import *

def inserts(a,export,r):
    r['inputs'].append(ref(OUT/'base.py'))
    for active in (True,False):
        t='free' if active else 'contact'
        # Relieve the broad centers of all faces to allow the corner bands to yield.
        sq=a.rounded_square('Socket insert '+t,3.55 if active else 3.5,56.8,64.8)
        a.combine(sq,a.rounded_square('Input '+t,.85 if active else 1,56.4,65),'cut')
        for sign in (-1,1):
            for i in (0,1):
                theta=math.pi/4+i*math.pi/2
                x=6.4 if sign==1 else -7.45
                a.combine(sq,a.box('Input recess '+str((t,i,sign)),[x,56.6,120.5],[1.05,8.4,5],theta),'cut')
        export('cushion' if active else 'square_seated',sq,'inboard down' if active else None)
        hx=a.hexagonal('Wheel liner '+t,27.1 if active else 27,78.5,86.5)
        a.combine(hx,a.hexagonal('Wheel plug '+t,21.7 if active else 22,78.3,86.7),'cut')
        a.repeats(hx,a.box('Plug recess '+t,[-2.5,78.2,133.5],[5,8.7,.95]))
        export('liner' if active else 'hex_seated',hx,'outboard down' if active else None)

def socket(a,export,r):
    r['inputs'].append(ref(OUT/'base.py'))
    body=a.ring('M4 through receiver',41,0,56.3,89)
    # First close over the short cushion. Keep room for the rigid square up to 67.1.
    a.combine(body,a.rounded_square('Insert well',3.5,56.1,65.2),'cut')
    a.combine(body,a.rounded_square('Hard limit',1.45,64.8,67.6),'cut')
    a.combine(body,a.hexagonal('Head key',10.35,67.5,72.6),'cut')
    a.bore(body,'Clamp shank',6.7,72.5,77.3)
    a.combine(body,a.hexagonal('Liner seat',27,76.95,87.1),'cut')
    a.bore(body,'Journal',35.4,87,89.1)
    export('receiver',body,'inboard down')

if __name__=='__main__':author(OUT/sys.argv[1],socket if sys.argv[1].startswith('socket') else inserts)
