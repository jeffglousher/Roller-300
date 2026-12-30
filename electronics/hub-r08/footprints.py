from design import *
def package(name,w,h,pads,blocks,mark=0):
    shapes=['#VRML V2.0 utf8']
    for x,y,z,l,d,t,color in blocks:
        shapes.append(f'Transform {{ translation {x/2.54} {-y/2.54} {z/2.54} children [ Shape {{ appearance Appearance {{material Material {{diffuseColor {color}}}}} geometry Box {{size {l/2.54} {d/2.54} {t/2.54}}} }} ] }}')
    out('Roller.pretty/'+name+'.wrl','\n'.join(shapes))
    t=f'(footprint "{name}" (version 20241229)(generator "pcbnew")(layer "F.Cu")(attr smd)\n'
    for key,v,y in [('Reference','REF**',-h/2-1),('Value',name,h/2+1)]:
        t+=f'(property "{key}" "{v}"(at 0 {y} 0)(layer "F.Fab")(hide yes)(effects(font(size 1 1)(thickness 0.15))))\n'
    for x,y,layer,stroke in [(w/2,h/2,'F.Fab',.1),(w/2+.25,h/2+.25,'F.CrtYd',.05)]:
        t+=f'(fp_rect(start {-x} {-y})(end {x} {y})(stroke(width {stroke})(type default))(fill no)(layer "{layer}"))\n'
    if mark:
        t+=f'(fp_line(start {mark} -.8)(end {mark} .8)(stroke(width .22)(type default))(layer "F.SilkS"))'
    for num,x,y,l,d,*slot in pads:
        typ='smd rect'
        layers='"F.Cu" "F.Paste" "F.Mask"'
        dr=''
        if slot:
            typ='thru_hole oval' if num else 'np_thru_hole oval'
            layers='"*.Cu" "*.Mask"'
            dr=f'(drill oval {slot[0]} {slot[1]})'
        t+=f'(pad "{num}" {typ}(at {x} {y})(size {l} {d}){dr}(layers {layers}))\n'
    t+='(model "${KIPRJMOD}/Roller.pretty/'+name+'.wrl"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))'
    out('Roller.pretty/'+name+'.kicad_mod',t)
def generate():
    (here/'Roller.pretty').mkdir(exist_ok=True)
    out('fp-lib-table','(fp_lib_table (version 7)(lib (name "Roller")(type "KiCad")(uri "${KIPRJMOD}/Roller.pretty")(options "")(descr "R08 dock and emitters")))')
    white='0.97 0.94 0.85';yellow='1 0.76 0.08';metal='0.58 0.62 0.68'
    # Face points down the drawing (+board Y). Terminal 1 is cathode.
    package('Front',5,2.75,[('1',-1.75,0,1.5,1.5),('2',1.75,0,1.5,1.5)],
            [(0,0,.5,3,1,1,white),(0,.97,.5,1.9,.95,.96,yellow)],-2.85)
    package('Floor',5.1,2.4,[('1',-1.95,0,1.2,1.6),('2',1.95,0,1.2,1.6)],
            [(0,0,.16,3.2,1.6,.25,white),(0,0,-.36,1.4,1.6,.80,yellow)],-2.95)
    pads=[]
    for t,ns in [(-1,'A1 A4 A5 A6 A7 A8 A9 A12'),(1,'B12 B9 B8 B7 B6 B5 B4 B1')]:
        for num,x in zip(ns.split(),[-2.75,-1.25,-.75,-.25,.25,.75,1.25,2.75]):
            pads.append((num,x,1.43*t,.3,1.15))
        for x in [-4,4]:pads.append(('SH',x,1.43*t,1.6,1.1,1.10,.60))
    pads.extend([('',-4,0,.71,.71,.71,.71),('',4,0,1.01,.71,1.01,.71)])
    package('USB4145',10.5,5,pads,[(0,0,.7,9.9,4.3,1.4,metal),(0,0,4,7.6,.55,5.2,'0.12 0.14 0.17')]+
            [(0,2*i,4.43,9.6,.35,6.06,metal) for i in (-1,1)]+[(4.65*i,0,4.43,.35,4,6.06,metal) for i in (-1,1)])
if __name__=='__main__':generate()
