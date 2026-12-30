"""Extract original, installed S05 geometry for a lightweight local interactive viewer."""
from display import A,FILES,p,full,wheels,shell,module,group,named
from package05 import *
import collections,base64,zlib

dest=FILES/'shapes.json'
def run():
    assert __debug__
    d=native(A['model'])
    by={v:k for k,v in p.items()}
    colours={v["body_id"]:tuple(v["color"][n] for n in "rgb") for v in d['body_appearances']}
    buckets=collections.defaultdict(list)
    for i in sorted(full):
        key='hardware'
        if i in wheels:key='left' if by[i].startswith('left ') else 'right'
        elif i in shell:key='shell'
        elif i in named('hub Pi','hub Pi header','hub Pi packages'):key='pi'
        elif i in named('hub Pro','hub Flight processor','hub Flight lower parts'):key='fc'
        elif i in named('G PCB'):key='power'
        elif i in named('hub PCB'):key='board'
        elif i in module:key='hub'
        elif i in group('battery','straps','bank cable'):key='battery'
        elif i in group('tie'):key='frame'
        elif i in group('drive'):key='drive'
        elif by[i].startswith('PD '):key='input'
        buckets[(key,colours[i])].append(i)
    print(len(buckets),'batches',flush=True)
    a=package(inputs())
    a.view('01 Slot',a.parts.values(),[-440,505,282],[0,0,99])
    batches=[]
    with NativeCadClient(timeout_seconds=250) as c:
        q=accept(c,a.finish());a.validate(q)
        a.complete(c,True)
        q=pose(c);a.validate(q)
        assert a.parts==p
        for n,i in p.items():
            assert all(math.dist(x,y)<.002 for x,y in zip(A['poses'][n],pair(q[i]))),n
        def group_mesh(key,colour,ids):
            _,raw=find_base64(c.call('solid_export_stl',dict(body_ids=ids,scope='definition',linear_deflection=.12,angular_deflection=.32)))
            buf=compact_native_stl(raw)[0]
            raw=np.frombuffer(buf,dtype=[('n','<3f'),('v','<9f'),('attr','<u2')],offset=84)['v'].reshape(-1,3).astype(float)
            low,high=np.array([A['poses'][by[i]] for i in ids]).transpose(1,0,2)
            err=max(np.max(abs(low.min(axis=0)-raw.min(axis=0))),np.max(abs(high.max(axis=0)-raw.max(axis=0))))
            if err>.7:
                if len(ids)>1:
                    for i in ids:group_mesh(key,colour,[i])
                    return
                raise ValueError((key,ids,err))
            v,t=np.unique(np.round(raw*100),axis=0,return_inverse=True)
            assert np.max(np.abs(v))<32767
            enc='uint16' if len(v)<65536 else 'uint32'
            packed=v.astype('<i2').tobytes()+t.astype('<u2' if enc=='uint16' else '<u4').tobytes()
            batches.append(dict(key=key,colour=colour,ids=ids,num=len(v),triangles=int(t.size//3),index=enc,error=round(float(err),4),mesh=base64.b64encode(zlib.compress(packed,6)).decode()))
        for j,((key,colour),ids) in enumerate(buckets.items()):
            group_mesh(key,colour,ids)
            if j%10==0:print(j,key,len(ids),sum(len(b['mesh']) for b in batches),flush=True)
    assert sorted(i for b in batches for i in b['ids'])==sorted(full)
    info=dict(source=A['model'],script=ref(Path(__file__)),scale=100,batches=batches)
    data=json.dumps(info,separators=(',',':'))
    print('triangles',sum(b['triangles']for b in batches),'bytes',len(data),flush=True)
    assert len(data)<5400000
    dest.write_text(data,encoding='utf8')
if __name__=='__main__':run()
