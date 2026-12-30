from design import *
from common import compact_native_stl,mesh_review
import numpy as np
def mesh(c,i):
    _,r=find_base64(c.call('solid_export_stl',dict(body_ids=[i],scope='definition',linear_deflection=.03,angular_deflection=.15)))
    stl=compact_native_stl(r)[0]
    v=np.frombuffer(stl,offset=84,dtype=[('n','<3f'),('v','<9f'),('attr','<u2')])['v'].astype(float).reshape((-1,3,3))
    mid=v.mean(axis=(0,1))
    signed=np.linalg.det(v-mid)/6
    vol=signed.sum()
    centre=mid+((v-mid).sum(axis=1)*signed[:,None]).sum(axis=0)/(vol*4)
    assert abs(vol)>0 and np.all(v.min(axis=(0,1))-.01<=centre) and np.all(centre<=v.max(axis=(0,1))+.01)
    info=mesh_review(stl)
    return dict(volume_cm3=round(abs(vol)/1000,4),xyz_mm=[round(float(x),3)for x in centre],mesh={k:info[k]for k in ('connected_components','boundary_edge_count','nonmanifold_edge_count')}),v
def export(c,a,write=True):
    data={}
    for n,filename in [('frame','Frame-study'),('Removable load tie','Tie'),('Sliding shoe','Shoe')]:
        i=a.parts[n];row,v=mesh(c,i)
        _,r=find_base64(c.call('solid_export_step',dict(body_ids=[i])))
        row['step_solids']=r.count(b'MANIFOLD_SOLID_BREP(')
        print(n,row,flush=True)
        if write:
            out=D/(filename+'.step')
            out.write_bytes(r);row['file']=ref(out)
        data[n]=row
    return data

