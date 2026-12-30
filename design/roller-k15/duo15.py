"""Two changed parts only. Offline X2D print by object, PETG."""
from slice_flush15 import *
LAYOUT=[('cap',53,35),('frame-coupon',203,180)]
NAME='K15-holder-only'

def main():
    folder=D/'pair'
    assert __debug__ and sys.argv[1:]in ([],['--build'])
    orig=load(D/'pack/verified.json')
    assert ams.digest(ams.EXE)==orig['exe'] and ams.digest(ams.EXE.parent/'BambuStudio.dll')==orig['engine']
    for helper in (print11,audit11):
        helper.D=D
        helper.JOBS={NAME:LAYOUT}
        helper.SLOTS=SLOTS
        helper.stock=stock
    project=folder/(NAME+'.3mf')
    out=folder/(NAME+'.gcode.3mf')
    if sys.argv[1:]:
        folder.mkdir()
        with tempfile.TemporaryDirectory(dir=D)as t:
            make(project,LAYOUT,Path(t))
            result=ams.slice(project,Path(t),out)
            save(folder/(NAME+'.json'),result)
            with ZipFile(out)as z:
                for k,j in [('plate',''),('top','-top')]:
                    (folder/(NAME+j+'.png')).write_bytes(z.read('Metadata/'+k+'_1.png'))
            print(result['sliced_plates'][0]['warning_message'],flush=True)
    rec=audit14.check(folder,NAME,LAYOUT,stock,SLOTS)
    data=dict(job=rec,script=ref(Path(__file__)),parent=ref(D/'pack/verified.json'))
    if sys.argv[1:]:save(folder/'verified.json',data)
    assert load(folder/'verified.json')==data
    print(rec['grams'],rec['seconds'],rec['estimated_USD'],rec['bed_bbox_mm'])
if __name__=='__main__':main()
