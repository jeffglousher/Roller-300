"""Measure the two interference bounds against the actual K19 frame source in private Limo."""
import base64
from fit import ROOT,D,NativeCadClient,Probe,read,ref,load,save,box,runtime_receipt,math
def main():
    assert __debug__
    src=load(D/'fit.json')
    info=load(ROOT/'design/roller-k19/final/views.json')
    assert src['runtime']==runtime_receipt() and info['model']==src['K19']
    for row in src['sources']:read(row)
    frame=info['files']['frame']
    body=read(frame)
    results={'fit':ref(D/'fit.json'),'script':ref(D/'intersection.py'),'frame':frame,'scope':'Temporary Boolean common, not a cut instruction. Dimensions in mm.','bounds':{}}
    with NativeCadClient(timeout_seconds=100) as c:
        c.call('solid_import_step',dict(file_name='frame.step',data_base64=base64.b64encode(body).decode()))
        m=Probe(c)
        before=m.bodies()
        assert len(before)==1
        f=before[0]['id']
        assert box(before[0])==box(info['poses'][str(info['singles']['frame'])])
        m.ids={f}
        for n in ['bank','C1_reservation']:
            a,b=src['gauges'][n]
            g=m.box(n,a,[v-u for u,v in zip(a,b)])
            m.combine(g,f,'intersect',keep=True)
            bs={x['id']:x for x in m.bodies()}
            assert bs[f]==before[0]
            bb=box(bs[g])
            full=math.prod(v-u for u,v in zip(*bb))
            actual=src['against_K19'][n]['frame']['overlap']
            assert 0<actual<=full+.01
            print(n,bb,full,actual,flush=True)
            results['bounds'][n]=dict(mm=bb,overlap_mm3=actual,box_mm3=full)
    save(D/'intersection.json',results)
if __name__=='__main__':main()
