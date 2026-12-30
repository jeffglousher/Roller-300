"""Inspect one-wall G-code, including slot openings and all lid and frame locators."""
from packed25 import *
from collections import Counter, defaultdict
from locations24 import perimeter
from bridges24 import lines, cells, score

HEIGHTS={'frame':256,'lid':155,'receiver':452,'wheel-center':81,'inner':105,'key':16,'nut':85,'tool':26,'donor-servo-adapter':114}
LABELS={i:n for i,(n,*_)in enumerate(LAYOUT,8)}

def separate(raw):
    by_part={n:[]for n in LABELS.values()}
    layers=raw.decode().split('; CHANGE_LAYER\n')[1:]
    assert len(layers)==452
    for j,l in enumerate(layers,1):
        assert abs(float(re.search('^; Z_HEIGHT: ([0-9.]+)',l,re.M)[1])-j*.2)<.001
        delim=re.split(r'^; OBJECT_ID: (\d+)\n',l,flags=re.M)[1:]
        ids=[int(i)for i in delim[::2]]
        assert sorted(ids)==[i for i,(_,k,*_)in enumerate(LAYOUT,8)if HEIGHTS[k]>=j]
        for i,s in zip(ids,delim[1::2],strict=True):
            marker='; start printing object, unique label id: '+str(i)+'\n'
            assert s.count(marker)==1
            body=s.split(marker)[1].split('; stop printing object,')[0]
            assert '; FEATURE: 'in body and ' E'in body
            by_part[LABELS[i]].append(body)
    return by_part

def split_pin(blocks,x,y,angle):
    # Local origin is the pin datum, 1.2 mm toward its head from bed box center.
    # Test the full straight portion, excluding the semicircular slot root.
    assert angle in [0,180] and len(blocks)==16
    sign=1 if angle==0 else -1
    checks=[]
    for layer,block in enumerate(blocks,1):
        upper=lower=0
        gap=99.
        assert not re.search(r'^G[23] .* E[0-9.]',block,re.M)
        for (a,b,c,d),role in lines(block):
            a,c=sign*(a-x)-1.2,sign*(c-x)-1.2
            b,d=sign*(b-y),sign*(d-y)
            if min(a,c)>8 or max(a,c)<-29:continue
            if abs(c-a)>1e-8:
                u,v=sorted(((-29-a)/(c-a),(8-a)/(c-a)))
                b,d=b+(d-b)*max(0,u),b+(d-b)*min(1,v)
            assert b*d>0 and role!='Brim',(layer,role,a,b,c,d)
            gap=min(gap,abs(b),abs(d))
            if role=='Outer wall' and abs(c-a)>8 and max(abs(b),abs(d))<2.1:
                if b>0:upper+=1
                else:lower+=1
        assert upper==lower==1 and 1.56<gap<(1.92 if layer==1 else 1.8),(layer,gap,upper,lower)
        checks.append(round(gap,4))
    return checks

def seats(blocks,x,y,angle,frame):
    co,si=math.cos(math.radians(angle)),math.sin(math.radians(angle))
    def local(a,b,c,d):
        def undo(u,v):
            i,j=u-x,v-y
            ax=i*co+j*si
            ay=-i*si+j*co
            return ax,ay if frame else 69.75-ay
        return *undo(a,b),*undo(c,d)
    start,stop=(206,216)if frame else(138,155)
    checks=0
    for j in range(start,stop+1):
        paths=[local(*s)for s,f in lines(blocks[j-1])if f=='Outer wall']
        for hand in ([1,-1]if frame else [1]):
            for side in (1,-1):
                w,h=(6.58,11.58) if frame else ((7.72 if side>0 else 8.42),12.72)
                perimeter(paths,side*34.5,hand*104,w,h)
                checks+=1
    report=dict(perimeters=checks,layers=[start,stop])
    if frame:return report
    # The rotated lids run their first skin parallel to the long axis.
    # Require uninterrupted longitudinal lines down the entire central web.
    positions=[]
    for s,f in lines(blocks[0]):
        a,b,c,d=local(*s)
        if f=='Bottom surface' and abs(a-c)<.002 and abs(a)<6 and min(b,d)<15 and max(b,d)>124:
            positions.append((a+c)/2)
    positions.sort()
    assert len(positions)>=25 and positions[0]<-5.4 and positions[-1]>5.4,positions
    space=max(b-a for a,b in zip(positions,positions[1:]))
    assert space<.50
    report.update(roof_continuous_lines=len(positions),roof_max_spacing_mm=round(space,4),washer_paths=[])
    for layer,dx,dy in [(56,16.5,19),(107,35,87.65),(107,35,119.65)]:
        for sign in (-1,1):
            groups=[]
            for j in range(layer,layer+3):
                moves=[]
                for coords,role in lines(blocks[j-1]):
                    a,b,c,d=local(*coords)
                    if role=='Overhang wall' and abs(c-sign*dx)<6.6 and abs(d-dy)<6.6:
                        moves.append([abs(a-c),abs(b-d)])
                assert 0<len(moves)<30,(j,dx,dy,sign,moves[:5])
                if j==layer:assert any(u<.01 and v>6 for u,v in moves),(j,moves)
                elif j==layer+1:assert any(v<.01 and u>4 for u,v in moves),(j,moves)
                else:assert max(math.hypot(*v)for v in moves)<1,(j,moves)
                groups.append(len(moves))
            report['washer_paths'].append(dict(x=sign*dx,y=dy,start_layer=layer,counts=groups))
    return report

def bridges(blocks):
    values=[]
    for j,s in enumerate(blocks):
        if '; FEATURE: Bridge\n' not in s:continue
        assert j>0
        grid=defaultdict(list)
        for seg,_ in lines(blocks[j-1]):
            for k in cells(seg):grid[k].append(seg)
        rows=[score(seg,grid)for seg,role in lines(s)if role=='Bridge']
        if rows:values.append(dict(layer=j+1,paths=len(rows),max_interval_mm=max(v['interval_mm']for v in rows),
                                   longest_mm=max(v['move_mm']for v in rows)))
    return values

def inspect(raw):
    pieces=separate(raw)
    result={}
    for n,k,x,y,a in LAYOUT:
        layers=pieces[n]
        flags=Counter(re.findall(r'^; FEATURE: (.*)',''.join(layers),re.M))
        assert not any(m.startswith('Support')or m=='Prime tower'for m in flags)
        assert flags['Outer wall'] and not flags['Inner wall']
        assert ('Brim'in flags)==(k in ('frame','receiver'))
        report=dict(layers=len(layers),feature_blocks=dict(flags))
        if k=='key':report['slot_half_gap_centerline_mm']=split_pin(layers,x,y,a)
        if k in ('lid','frame'):report['seats']=seats(layers,x,y,a,k=='frame')
        report['bridges']=bridges(layers)
        peak=max(report['bridges'],key=lambda v:v['max_interval_mm'],default=None)
        print(n,len(layers),peak,flush=True)
        result[n]=report
    return result

def run(record=False):
    f=D/'twin'
    path=f/'paths.json'
    sliced=f/(NAME+'.gcode.3mf')
    with ZipFile(sliced)as z:raw=z.read('Metadata/plate_1.gcode')
    assert __debug__
    info=dict(script=ref(Path(__file__)),parents=[ref(old.D/n)for n in ('locations24.py','bridges24.py')],
              slice=ref(sliced),gcode=sha(raw),order='by layer',parts=inspect(raw))
    if record:
        assert not path.exists()
        save(path,info)
    assert load(path)==info
if __name__=='__main__':
    assert sys.argv[1:]in ([],['--record'])
    run(bool(sys.argv[1:]))
