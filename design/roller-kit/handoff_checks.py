"""Check fasteners again on K3 and prove sample, old journal and guide interfaces."""
from verify_kit import *
from exchange import pilot

def bench(c,r):
    extra={k:v['step']for k,v in load(K/'station/build.json')['parts'].items()}
    extra['previous-center']=m5.selected()['wheel-center']
    r['gauge']=extra
    r['files'].update(extra)
    g=Group(c,r,'Fit station and common drive geometry','nut-slot strap-end strap frame servo-keeper wheel-center previous-center')
    g.clear('strap/nut-slot strap/strap-end')
    g.check('nut sample actual','nut-slot','frame',op='cut')
    g.check('keeper sample actual','strap-end','servo-keeper',op='cut')
    a=g.a
    g.check('same drive section','wheel-center','previous-center',op='cut')
    change=g.check('old end removed','previous-center','wheel-center',False,op='cut',ctrl=True)
    g.check('outboard of driver',change,a.ring('Outside land',42,0,139.55,144),op='cut')
    for k in extra:del r['files'][k]

if __name__=='__main__':probe(K/sys.argv[1],[bench,pilot,load_slots],('relief','rim-b'))
