"""Check each locator in actual diagonal chassis and inverted lid toolpaths."""
from review24 import *
from bridges24 import lines

def layers(folder):
    r=load(folder/'verified.json')['job']
    with ZipFile(ROOT/r['files'][1]['path'])as z:raw=z.read('Metadata/plate_1.gcode')
    assert sha(raw)==r['gcode_sha256']
    blocks=raw.decode().split('; CHANGE_LAYER\n')[1:]
    obj=r['paths']['order'][-1]
    return obj['center_mm'],blocks[-obj['layers']:],r['files'][1]

def perimeter(paths,x,y,w,h):
    # A diagonal perimeter can be split across separate straight moves. Cover
    # the entire side, rejecting missing segments and displaced outer walls.
    for i,length in enumerate((h,w)):
        for sign in (1,-1):
            axis=sign*(w,h)[i]/2
            spans=[]
            for s in paths:
                a,b,c,d=(s[0]-x,s[1]-y,s[2]-x,s[3]-y) if not i else (s[1]-y,s[0]-x,s[3]-y,s[2]-x)
                if max(abs(a-axis),abs(c-axis))>.003:continue
                if max(abs(b),abs(d))>length/2+.08:continue
                spans.append((min(b,d),max(b,d)))
            end=-length/2+.08
            for lo,hi in sorted(spans):
                assert lo<=end+.003,(x,y,i,sign,spans)
                end=max(hi,end)
            assert end>=length/2-.08,(x,y,i,sign,spans)

def check():
    result=dict(source=ref(Path(__file__)),reader=ref(D/'bridges24.py'),parts={},scope='Commanded toolpath centerlines in mm. Physical fit and actual deposited widths remain unmeasured.')
    for name,path in [('frame',K21/'chassis'),('lid',D/'side')]:
        (cx,cy),blocks,toolpath=layers(path)
        frame=name=='frame'
        def local(x,y,u,v):
            x,y,u,v=x-cx,y-cy,u-cx,v-cy
            if frame:return [(x+y)/math.sqrt(2),(y-x)/math.sqrt(2),(u+v)/math.sqrt(2),(v-u)/math.sqrt(2)]
            return [x,69.75-y,u,69.75-v]
        checks=[]
        first,last=(206,216)if frame else(138,155)
        for j in range(first,last+1):
            paths=[local(*coords)for coords,role in lines(blocks[j-1])if role=='Outer wall']
            for hand in ([1,-1]if frame else [1]):
                for sign in (1,-1):
                    w,h=(6.58,11.58) if frame else ((7.72 if sign>0 else 8.42),12.72)
                    perimeter(paths,sign*34.5,hand*104,w,h)
                    if j==first:checks.append(dict(center=[sign*34.5,hand*104],span=[w,h]))
        report=dict(slice=toolpath,locators=checks,first=first,last=last,perimeters=len(checks)*(last-first+1))
        if not frame:
            cross=[]
            for coords,role in lines(blocks[0]):
                x,y,u,v=local(*coords)
                if role=='Bottom surface' and x*u<=0 and x!=u:cross.append(y+x/(x-u)*(v-y))
            cross.sort()
            spacing=max(b-a for a,b in zip(cross,cross[1:]))
            assert cross[0]<15 and cross[-1]>124 and spacing<.75
            report.update(roof_crossings=len(cross),max_spacing=round(spacing,4),clamp_paths=[])
            for start,x,y in [(56,16.5,19),(107,35,87.65),(107,35,119.65)]:
                for sign in (-1,1):
                    for j in range(start,start+3):
                        moves=[]
                        for coords,role in lines(blocks[j-1]):
                            a,b,c,d=local(*coords)
                            if role=='Overhang wall' and abs(c-sign*x)<6.6 and abs(d-y)<6.6:
                                moves.append([abs(a-c),abs(b-d)])
                        assert 0<len(moves)<30
                        if j==start:assert any(dx<.01 and dy>6 for dx,dy in moves)
                        elif j==start+1:assert any(dy<.01 and dx>4 for dx,dy in moves)
                        else:assert max(math.hypot(*v)for v in moves)<1
                    report['clamp_paths'].append(dict(center=[sign*x,y],layers=[start,start+1,start+2]))
        result['parts'][name]=report
        print(name,report['perimeters'],report.get('roof_crossings'),report.get('max_spacing'))
    return result
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]in ([],['--record'])
    p=D/'locations.json'
    result=check()
    if sys.argv[1:]:
        assert not p.exists()
        save(p,result)
    assert result==load(p)
