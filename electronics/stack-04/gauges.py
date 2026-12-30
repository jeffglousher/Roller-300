"""Standalone STEP round-trip. Bound the available nominal slip fit, with deliberate interference controls."""
from package04 import *

def run():
    assert __debug__
    doc=load(D4/'assembly.json')
    a=Package()
    a.group='reference'
    def imported(name,row):
        b=a.add(name,TIE)
        a.action('import_step',name,file_name=name+'.step',body_id=b,data_base64=base64.b64encode(read(row)).decode())
        return b
    old=imported('K22',doc['inputs']['carrier'])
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
    box('Open centre',[-123,-16.99,28],[132.99,33.98,10])
    for x in (-91,-49):
        box('Recess '+str(x),[x-5,-30.4,30.6],[10,60.8,.8])
        box('Recess overtravel '+str(x),[x-5,-30.4,30.7],[10,60.8,.8],True)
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
        change=round(100*(oldrow['volume_cm3']-newrow['volume_cm3'])/oldrow['volume_cm3'],2)
        save(D4/'gauges.json',dict(source=ref(D4/'assembly.json'),script=ref(D4/'gauges.py'),original=oldrow,slot=newrow,solid_volume_reduction_pct=change,tests=checks))
        print(len(checks),'verified,',change,'% less solid volume')
if __name__=='__main__':run()
