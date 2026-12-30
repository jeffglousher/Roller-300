"""Standalone STEP round-trip. Bound the available nominal slip fit, with deliberate interference controls."""
from package05 import *

def run():
    assert __debug__
    doc=load(D5/'assembly.json')
    a=Package()
    a.group='reference'
    def imported(name,row):
        b=a.add(name,TIE)
        a.action('import_step',name,file_name=name+'.step',body_id=b,data_base64=base64.b64encode(read(row)).decode())
        return b
    old=imported('S04',load(D4/'assembly.json')['slot']['file'])
    new=imported('New frame',doc['slot']['file'])
    tests={}
    def box(label,xyz,dims,blocked=False):
        tests[label]=(a.solid(label,xyz,dims,MINT),blocked)
    box('Nominal seat',[-128,-25,36],[147,50,44])
    box('USB stop plus 0.1',[-127.9,-25,36],[147,50,44],True)
    box('Rearward motion 1',[-129,-25,36],[147,50,44])
    box('Side ledges minus 0.1',[-128,-25,35.9],[147,50,44],True)
    for sign in (-1,1):
        for offset in (.69,.71):
            box('Side shift '+str(sign*offset),[-128,-25+sign*offset,36],[147,50,44],offset>.70)
    box('Open centre',[-109.99,-16.99,28],[121.98,33.98,10])
    for x in (-91,-49):
        box('Recess '+str(x),[x-5,-30.4,30.6],[10,60.8,.8])
        box('Recess overtravel '+str(x),[x-5,-30.4,30.7],[10,60.8,.8],True)
    # Check both abutments with solid interference controls. Contact at the normal
    # depth is checked in the full assembly against the real rigid stop gauges.
    box('Base overtravel 0.5',[-150.5,-51.5,6.5],[23,103,103])
    for s in (-1,1):
        box('Stop advance '+str(s),[-150.9,s*58-5,30],[23,10,14],True)
        box('Open flank '+str(s),[-109,29 if s>0 else -63,28],[89,34,26])
        for x in (-11,11):
            tag=str((x,s))
            for name,y,d,z0,z1,interference in (
                 ('Washer path ',49,9,29,71,False),('Washer seat ',49,9,70.2,71.1,True),
                 ('M4 fit ',49,4.4,70,83,False),('Arm screw ',34,4.4,29,35,False),
                 ('Post OD ',49,15.8,81.9,82.1,True)):
                label=name+tag
                tests[label]=(a.solid(label,[x,s*y,z0],[d,z1-z0],MINT),interference)
    a.view('Slot check',[new],[-250,246,125],[-55,0,55])
    with NativeCadClient(timeout_seconds=180)as c:
        p=accept(c,a.finish());a.validate(p)
        occ={v['body_id']:v for v in occurrences(c,set(p))}
        oldrow=mesh(c,old)[0];newrow=mesh(c,new)[0]
        assert newrow['mesh']==doc['slot']['mesh'] and abs(newrow['volume_cm3']-doc['slot']['volume_cm3'])<.01
        checks={}
        for n,(i,blocked) in tests.items():
            q=query(c,occ[i],occ[new])['pair']
            vol=round(q['overlap_volume_mm3'],6)
            checks[n]=dict(expect_interference=blocked,volume_mm3=vol)
            assert (vol>1e-5)==blocked,(n,vol)
            if n.startswith('Stop advance'):assert abs(vol-14)<.001,vol
        change=round(100*(oldrow['volume_cm3']-newrow['volume_cm3'])/oldrow['volume_cm3'],2)
        save(D5/'gauges.json',dict(source=ref(D5/'assembly.json'),script=ref(D5/'gauges.py'),original=oldrow,slot=newrow,solid_volume_reduction_pct=change,tests=checks))
        print(len(checks),'verified,',change,'% less solid volume')
if __name__=='__main__':run()


