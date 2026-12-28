"""Localize flagged extrusion endpoints on exact, axis-vertical plates. No printing."""
from pathlib import Path
import json
import math
import re
import tempfile
import zipfile
from screen import HERE, BASE, PROOF, sha, WORK
import orientation_review as slicer

wheel=HERE.parent/'DS11-support-free-inline-2026-12-05/wheel-plane'
cup=HERE/'cup'
diag=HERE/'diagnostics'

def radii(raw):
    layer=0
    feature=''
    results={}
    wanted={'Bridge','Overhang wall','Floating vertical shell','Internal bridge'}
    x=y=None
    for line in raw.splitlines():
        if line==b'; CHANGE_LAYER':
            layer+=1
        elif line.startswith(b'; FEATURE: '):
            feature=line[11:].decode().strip()
        if not line.startswith((b'G0 ',b'G1 ',b'G2 ',b'G3 ')):
            continue
        if layer<1 or feature not in wanted:
            if line.startswith((b'G0 ',b'G1 ',b'G2 ',b'G3 ')) and layer and (b' X' in line or b' Y' in line):
                for name,n in re.findall(rb' ([XY])(-?[0-9.]+)',line):
                    if name==b'X': x=float(n)
                    else:y=float(n)
            continue
        word={k:float(v) for k,v in re.findall(rb' ([XYE])(-?[0-9.]+)',line)}
        x=word.get(b'X',x)
        y=word.get(b'Y',y)
        if not ({b'X',b'Y'}&word.keys()) or word.get(b'E',0)<=0 or x is None or y is None:
            continue
        key=(layer,feature)
        r=math.hypot(x-128,y-128)
        results.setdefault(key,[]).append(r)
    rows=[]
    for (n,key),values in sorted(results.items()):
        groups=[]
        for v in sorted(values):
            if not groups or v-groups[-1][-1]>1.0: groups.append([])
            groups[-1].append(v)
        rows.append(dict(layer=n,feature=key,endpoint_radius_bands_mm=[
            [round(g[0],2),round(g[-1],2),len(g)]for g in groups]))
    return rows

def main():
    diag.mkdir()
    result=diag/'diagnostics.json'
    source=json.loads((cup/'trial.json').read_bytes())
    assert source['slicer']=={k:sha((slicer.INSTALL/k).read_bytes()) for k in source['slicer']}
    adapter=json.loads(PROOF.read_bytes())['print_parts']['donor-servo-adapter']['stl']
    wheel_src=json.loads((wheel/'native-receipt-all-wall-slices.json').read_bytes())['results'][0]
    r=dict(slicer=source['slicer'],script=sha(Path(__file__).read_bytes()),complete=False,submit=False,plates=[])
    cases=[('hub',cup/'extended-land-hub.stl',source['exports']['extended-land-hub']['stl']['sha256'],True),
           ('adapter',WORK/adapter['file'],adapter['sha256'],True),
           ('cup-five',cup/'one-ended-cup.stl',source['exports']['one-ended-cup']['stl']['sha256'],False),
           ('coplanar',wheel/'coplanar-wheel-core.stl',wheel_src['source_sha256'],True)]
    slicer.WORK=diag
    try:
        for name,f,h,all_wall in cases:
            stl=f.read_bytes()
            assert sha(stl)==h
            with tempfile.TemporaryDirectory(dir=diag,prefix='plate-') as tmp:
                p=Path(tmp)
                row=slicer.slice_one(name,stl,'outboard down',p,all_wall=all_wall)
                assert row['status']=='zero-support slice'
                assert sum(t.stat().st_size for t in p.rglob('*') if t.is_file())<64*1024**2
                with zipfile.ZipFile(p/'sliced.3mf') as z:
                    ends=radii(z.read('Metadata/plate_1.gcode'))
                assert {(x['layer'],x['feature']) for x in ends}=={(n,k)for k,ls in row['toolpaths']['flagged_layers'].items() for n in ls}
                print(name,row['estimate_g'],row['estimate_s'],ends,flush=True)
                row['flagged_extrusion_endpoints']=ends
                r['plates'].append(row)
                result.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8')
        r['complete']=True
    except BaseException as exc:
        r.update(error=repr(exc)[:600])
        raise
    finally:
        result.write_text(json.dumps(r,indent=1)+'\n',encoding='utf8')


if __name__=='__main__':
    main()

