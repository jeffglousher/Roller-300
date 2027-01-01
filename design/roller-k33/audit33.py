"""Check editable geometry, native sources, sliced paths and actual bed membership."""
from plates33 import *
from coupon33 import F,BASE,FIX
from pathlib import Path
import audit30 as u
import hashlib
import re
import math

PART_LAYERS=u.paths25.HEIGHTS|{'frame':207,'lid':173,'bare-128':81,'shelf':15}
GET=u.SLICER.verify_sliced_geometry.__globals__['placed_normal_meshes']
RESULT=D/'slicing.json'


def geometry(src,dst,layout):
    receipt=u.SLICER.verify_sliced_geometry(src,dst)
    st=stock()
    for idx,(entry,mesh,row) in enumerate(zip(receipt['normal_parts'],GET(src),layout,strict=True)):
        name,key,x,y,angle=row
        part=st[key]
        assert abs(entry['placed_xyz_bounds_mm'][2][0])<.0001
        entry.update(name=name)
        if key in ('frame','lid'):
            entry.update(u.compare(part,mesh,x,y,angle,key))
            continue
        k.read(part['stl'])
        tris=u.SLICER.create_project.__globals__['read_stl'](k.ROOT/part['stl']['path'])
        pose=part['pose']
        assert pose in ('assembly Z down','inboard down','outboard down')
        sign=1 if angle==0 else -1
        assert angle in (0,180)
        def orient(a,b,c):
            if pose=='inboard down':
                b,c=-c,b
            elif pose=='outboard down':
                b,c=c,-b
            return sign*a,sign*b,c
        points=[orient(*p) for t in tris for p in t]
        a,b,c=zip(*points)
        offset=307.2 if idx>=len(FIRST) else 0
        delta=(x+offset-(min(a)+max(a))/2,y-(min(b)+max(b))/2,-min(c))
        err=max(abs(v+t-w) for p,q in zip(points,(q for tri in mesh for q in tri),strict=True)
                for v,t,w in zip(p,delta,q,strict=True))
        assert err<.0001,(name,err)
        entry.update(stl=part['stl'],pose=pose,source_error_mm=err)
    return receipt


def separate(g,layout,first):
    out={n:{}for n,*_ in layout}
    header,*layers=g.decode().split('; CHANGE_LAYER\n')
    last=header.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    top=max(PART_LAYERS[r[1]] for r in layout)
    heights=sorted([*range(2,411,2),205,207]) if layout==FIRST else list(range(2,2*top+1,2))
    for j,(z,layer)in enumerate(zip(heights,layers,strict=True),1):
        assert abs(float(re.search(r'^; Z_HEIGHT: ([0-9.]+)',layer,re.M)[1])-z/10)<.001
        ids=sorted(int(i)for i in re.findall(r'^; OBJECT_ID: (\d+)',layer,re.M))
        assert ids==[i for i,(_,key,*_)in enumerate(layout,first) if PART_LAYERS[key]>=j]
        for i in ids:
            marker='; OBJECT_ID: ' if len(layout)==1 else '; start printing object, unique label id: '
            prefix,tail=layer.split(marker+str(i)+'\n')
            role=prefix.rsplit('; FEATURE: ',1)[-1].splitlines()[0] if '; FEATURE: 'in prefix else last
            out[layout[i-first][0]][z]='; FEATURE: '+role+'\n'+tail.split('; stop printing object,')[0]
        last=layer.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    return out


def rim(blocks,x,y):
    assert len(blocks)==81
    for j,body in enumerate(blocks,1):
        segs=[(complex(a-x,b-y),complex(c-x,d-y))for (a,b,c,d),f in u.paths25.lines(body)if f=='Outer wall']
        radii=[abs(a)for a,b in segs]
        if j<=51:
            circle=[(a,b)for a,b in segs if abs(a)>63 and abs(b)>63]
            assert max(radii)<64 and len(circle)>100
            assert 397<sum(abs(a-b)for a,b in circle)<405
            for i in range(6):
                phase=i*math.pi/3
                cen=complex(math.sin(phase)*44,math.cos(phase)*44)
                hole=sum(abs(a-b)for a,b in segs if 12.9<abs(a-cen)<13.6 and 12.9<abs(b-cen)<13.6)
                assert 79<hole<87,(j,i,hole)
        else:
            assert 19<max(radii)<21
    return dict(rim_layers=51,windows=6,socket_layers=30)


def wing(blocks,x,y):
    assert len(blocks)==15
    for j,body in enumerate(blocks):
        ss=[(a-x+28,b-y,c-x+28,d-y)for (a,b,c,d),f in u.paths25.lines(body)if f=='Outer wall']
        for u0,v0 in FIX:
            def near(a,b):
                return 2.35<math.hypot(a-u0,b-v0)<2.75
            length=sum(math.hypot(a-c,b-d) for a,b,c,d in ss if near(a,b) and near(c,d))
            assert 14.9<length<17,(j,length)
        for u0 in (40,61):
            for v0 in (-20.5,20.5):
                for sign in (-1,1):
                    assert any(abs(b-v0-sign*1.96)<.23 and abs(d-b)<.003 and abs(a-c)>10.5
                               and abs((a+c)/2-u0)<.15 for a,b,c,d in ss),(j,u0,v0)
    return dict(hole_layers=15,slots=4,holes=4)


def verify(src,folder,layouts):
    dst=folder/'preview.gcode.3mf'
    record=folder/'slice.json'
    stats=k.load(record)
    assert stats['return_code']==0 and stats['wall_loops']==1 and stats['sparse_infill_density']==5
    layout=sum(layouts,[])
    for path in (src,dst):
        with ZipFile(path)as z:
            assert z.testzip() is None
            cfg=json.loads(z.read(CONF))
            assert all(cfg[n]==v for n,v in u.check25.SETTINGS.items())
            assert float(cfg['infill_direction'])==22.5
            meta=ET.fromstring(z.read(META))
            assert len(meta.findall('object'))==len(meta.findall("object/part[@subtype='normal_part']"))==len(layout)
            assert len(meta.findall('plate'))==len(layouts)
            if path==src:
                assert not any(n.endswith('.gcode')for n in z.namelist())
                assert not any(m.get('key')in set(u.check25.SETTINGS)-{'brim_type','brim_width'}
                               for m in meta.findall('object//metadata'))
            if FIRST in layouts:
                def profile(raw):
                    return [(n,list(map(float,v.split(';')))) for n,v in
                            (s.split('|')for s in raw.decode().strip().splitlines())]
                assert profile(z.read(PROFILE))==profile(height_profile())
    audit=dict(project=k.ref(src),slice=k.ref(record),settings=u.check25.SETTINGS|{'infill_direction':22.5},plates=[])
    first=8
    with ZipFile(dst)as z:
        items=ET.fromstring(z.read('Metadata/slice_info.config')).findall('plate')
        for i,(info,p,rows) in enumerate(zip(items,stats['sliced_plates'],layouts,strict=True),1):
            label=f'Metadata/plate_{i}'
            meta={m.get('key'):m.get('value') for m in info.findall('metadata')}
            bed=json.loads(z.read(label+'.json'))
            assert not info.findall('warning') and meta['support_used']==meta['outside']=='false'
            assert not p['warning_message'] and not p['filament_change_times'] and not bed['is_seq_print']
            assert all(o.get('skipped')=='false'for o in info.findall('object'))
            assert [(int(o.get('identify_id')),o.get('name'))for o in info.findall('object')]==[
                (j,'K33 '+v[0])for j,v in enumerate(rows,first)]
            assert [o['name']for o in bed['bbox_objects']]==['K33 '+v[0]for v in rows]
            assert (folder/f'top-{i}.png').read_bytes()==z.read(f'Metadata/top_{i}.png')
            a,b,c,d=bed['bbox_all']
            margin=min(a,b,256-c,256-d)
            assert margin>=(1.25 if rows==FIRST else 4.99)
            mass=p['filaments'][0]['total_used_g']
            assert abs(float(meta['weight'])-mass)<.01
            code=z.read(label+'.gcode')
            assert hashlib.md5(code).hexdigest()==z.read(label+'.gcode.md5').decode().strip().lower()
            u.check25.temperature(code,70)
            assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
            blocks=separate(code,rows,first)
            first+=len(rows)
            row=dict(margin=margin,grams=mass,seconds=int(meta['prediction']),usd=mass*float(cfg['filament_cost'][0])/1000,
                     gcode_sha256=k.sha(code),parts={})
            if rows==FIRST:
                row['fit']=u.section(blocks)
            for name,key,x,y,angle in rows:
                body=list(blocks[name].values())
                assert all(' E'in s for s in body)
                report=dict(layers=len(body))
                if key=='key':
                    report['slot_half_gap_centerline_mm']=u.paths25.split_pin(body,x,y,angle)
                if key=='bare-128':
                    report.update(rim(body,x,y))
                if key=='shelf':
                    report.update(wing(body,x,y))
                report['bridges']=u.paths25.bridges(body)
                peak=max((v['max_interval_mm']for v in report['bridges']),default=0)
                print(name,len(body),peak,flush=True)
                row['parts'][name]=report
            audit['plates'].append(row)
    audit['geometry']=geometry(src,dst,layout)
    return audit


def run():
    assert __debug__
    old=k.load(D.parent/'roller-k28/slicing.json')
    assert pack.engine()==old['engine']
    tpu=old['TPU']
    for ref in tpu['files']:
        k.read(ref)
    for item in tpu['geometry']['normal_parts']:
        assert item['stl']==BASE['stock'][item['name'].split('-')[0]]['stl']
        k.read(item['stl'])
    checks=dict(script=k.ref(Path(__file__)),builder=k.ref(D/'plates33.py'),engine=pack.engine(),
                both=verify(PROJECT,P/'both',[FIRST,SECOND]),shelf=verify(SHELF,P/'shelf',[EXTRA]),
                inserts={i:tpu[i] for i in ('files','grams','seconds','usd','gcode_sha256')})
    if RESULT.exists():
        assert k.load(RESULT)==checks
    else:
        k.save(RESULT,checks)
    print('Verified',flush=True)


if __name__=='__main__':
    run()
