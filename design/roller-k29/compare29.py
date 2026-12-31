"""Compare the K26 job to the K29 reprint without any printer connection."""
from zipfile import ZipFile
from lid29 import k, D, Path
import audit28
import plates26


def original():
    j=k.load(k.D/'slicing.json')
    reference=j['files'][2]
    k.read(reference)
    with ZipFile(k.ROOT/reference['path']) as z:
        code=z.read('Metadata/plate_1.gcode')
    assert k.sha(code)==j['jobs'][0]['gcode_sha256']
    layers=code.decode().split('; CHANGE_LAYER\n')[1:]
    report={}
    for i,(name,part,x,y,t) in enumerate(plates26.DRIVE,8):
        if part not in ('frame','lid'):
            continue
        frame=part=='frame'
        z=205 if frame else 155
        _,tail=layers[z-1].split('; start printing object, unique label id: '+str(i)+'\n')
        ss=audit28.local_segments(tail.split('; stop printing object,')[0],x,y,t,frame)
        walls=[]
        for hand in ([-1,1] if frame else [1]):
            for side in (-1,1):
                # K26 has a continuous wall at bearing radius. The top has only end lips.
                (a,b,c,d),=[s for s in ss if max(abs(side*u-27.807)for u in (s[0],s[2]))<.01
                           and min(hand*s[1],hand*s[3])>78 and abs(s[1]-s[3])>40]
                lo,hi=sorted([b*hand,d*hand])
                assert abs(lo-(80.01 if frame else 82.79))<.08
                assert abs(hi-(127.29 if frame else 124.51))<.08
                walls.append([round(q,4)for q in (a,b,c,d)])
                if not frame:
                    for end in (82.79,124.51):
                        assert any(abs(u-v)>2.25 and max(abs(r-end),abs(s-end))<.01
                                   and min(u*side,v*side)>25.3 for u,r,v,s in ss)
        report[name]=dict(layer=z,uninterrupted_paths_mm=walls)
    assert set(report)=={'frame','lid-L','lid-R'}
    return dict(job=reference,sha256=k.sha(code),split=report)


if __name__=='__main__':
    assert __debug__
    value=dict(script=k.ref(Path(__file__)),K26=original(),K29=k.ref(D/'slicing.json'))
    dest=D/'compare.json'
    if dest.exists():
        assert k.load(dest)==value
    else:
        k.save(dest,value)
    print('K26 frame and both lids verified against original job')
