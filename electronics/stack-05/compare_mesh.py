"""Embed real Limo CAD triangle meshes in the comparison view. No network or external JS."""
from package05 import *
import base64
def indexed(stl):
    raw=np.frombuffer(stl,dtype=[('n','<3f'),('v','<9f'),('attr','<u2')],offset=84)['v'].reshape(-1,3).astype(float)
    v,i=np.unique(np.round(raw*200),axis=0,return_inverse=True)
    assert len(v)<65536 and np.max(np.abs(v))<32767
    packed=np.array([len(v)],'<u2').tobytes()+v.astype('<i2').tobytes()+i.astype('<u2').tobytes()
    return base64.b64encode(packed).decode()

def run():
    a=load(D4/'assembly.json')
    b=load(D5/'frame.json')
    read(a['slot']['file'])
    with NativeCadClient(timeout_seconds=180) as c:
        c.call('cad_new_project',{})
        h=Tool(c);h.ids=set()
        i=h.import_ref('Previous',ROOT/a['slot']['file']['path'])
        _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=[i],scope='definition',linear_deflection=.03,angular_deflection=.15)))
        old=compact_native_stl(raw)[0]
    new=read(b['frame']['stl'])
    data=[indexed(m) for m in (old,new)]
    save(D5/'meshes.json',dict(geometry=data,sources=[ref(Path(__file__)),a['slot']['file'],b['frame']['stl']]))
    print([len(v) for v in data])
if __name__=='__main__':run()
