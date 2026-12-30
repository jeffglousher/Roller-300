"""Cross-check commanded extrusion midlines at the sample and at both production stations."""
from plate20 import *
from check19 import first_layer,order

def perimeter(lines,cx,cy,dx,dy):
    # Collinear extents and midpoints of all four long outside passes.
    xy={}
    role=''
    expected={('X',-1),('X',1),('Y',-1),('Y',1)}
    for l in lines.splitlines():
        if l.startswith('; FEATURE: '):role=l[11:].strip()
        if not re.match('^G[0123] ',l):continue
        prev=xy.copy()
        v={k:float(t)for k,t in re.findall(r'\b([XYE])([-.0-9]+)',l.split(';')[0])}
        xy.update({k:t for k,t in v.items() if k!='E'})
        if role!='Outer wall' or v.get('E',0)<=0 or len(prev)<2 or not l.startswith('G1 '):continue
        for axis,a,b,da,db in [('X',cx,cy,dx,dy),('Y',cy,cx,dy,dx)]:
            other='Y' if axis=='X' else 'X'
            if abs(prev[axis]-xy[axis])>.001:continue
            if abs(abs(xy[axis]-a)-da/2)>.002:continue
            ends=sorted([prev[other]-b,xy[other]-b])
            if abs(ends[0]+db/2)>.08 or abs(ends[1]-db/2)>.08:continue
            expected.discard((axis,1 if xy[axis]>a else -1))
    assert not expected,(cx,cy,dx,dy,expected)

def check():
    result={'source':ref(Path(__file__)),'inspections':[],'units':'mm. Commanded outer wall centerlines only. No physical size result.'}
    for key in ['fit','holder']:
        plate=load(D/key/'verified.json')['job']
        with ZipFile(ROOT/plate['files'][1]['path'])as z:raw=z.read('Metadata/plate_1.gcode')
        assert sha(raw)==plate['gcode_sha256']
        blocks=raw.decode().split('; CHANGE_LAYER\n')[1:]
        if key=='holder':
            order(plate)
            result['roof']=first_layer(plate)
        for part in plate['paths']['order']:
            name=part['name']
            layers=blocks[:part['layers']]
            blocks=blocks[part['layers']:]
            if name not in ('test-base','test-lid','frame-coupon','lid'):continue
            bx,by=part['center_mm']
            top=name.endswith('lid')
            xmin,xmax,ymin,ymax=(28.2,41.5,80.6 if top else 80,113) if key=='fit' else (-41.5,41.5,12 if top else 0,127.5)
            for side in ([1] if key=='fit' else [1,-1]):
                cx=bx+34.5*side-(xmin+xmax)/2
                cy=by+(104-(ymin+ymax)/2)*(-1 if top else 1)
                # Width 0.42. Pocket paths surround the void, the pad paths run inside.
                dx,dy=((7.72 if side==1 else 8.42),12.72) if top else (6.58,11.58)
                start=138 if top else (71 if key=='fit' else 346)
                count=18 if top else 11
                for n in range(start,start+count):
                    try:perimeter(layers[n-1],cx,cy,dx,dy)
                    except AssertionError:
                        print(key,name,side,n)
                        raise
                result['inspections'].append(dict(plate=key,part=name,side=side,xy=[round(cx,3),round(cy,3)],
                    commanded_spans=[dx,dy],first_layer=start,count=count,gcode=plate['files'][1]))
        assert not blocks
    assert len(result['inspections'])==6
    return result

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in ([],['--record'])
    result=check()
    out=D/'paths.json'
    if sys.argv[1:]:
        assert not out.exists()
        save(out,result)
    assert result==load(out)
    print(result['roof'],sum(row['count'] for row in result['inspections']),'locator perimeters')
