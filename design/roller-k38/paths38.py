"""Check the actual object paths for the grooves and the servo step on a fresh offline slice."""
from plate38 import *


def sections(tag,code):
    by_layer={}
    before,*layers=code.decode().split('; CHANGE_LAYER\n')
    last=before.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    for block in layers:
        z=float(re.search(r'^; Z_HEIGHT: ([0-9.]+)',block,re.M)[1])
        if z in (.6,3.44,3.56,10.,20.5,20.6,26.,30.,30.2,31.,35.8,36.2):
            for i in re.findall(r'^; OBJECT_ID: (\d+)',block,re.M):
                prefix,tail=block.split('; start printing object, unique label id: '+i+'\n')
                role=prefix.rsplit('; FEATURE: ',1)[-1].splitlines()[0] if '; FEATURE: ' in prefix else last
                body='; FEATURE: '+role+'\n'+tail.split('; stop printing object,')[0]
                by_layer[int(i),z]=list(paths25.lines(body))
        last=block.rsplit('; FEATURE: ',1)[-1].splitlines()[0]
    ids=sorted({i for i,z in by_layer})
    assert len(ids)==len(LAYOUT[tag]),ids
    results={}
    for obj,(name,role,x,y,angle) in zip(ids,LAYOUT[tag],strict=True):
        if role not in ('bed','base','cover','top'):
            continue
        cy={'base':0,'top':63.95,'cover':103.65,'bed':103.65}[role]
        spin=complex(math.cos(math.radians(angle)),-math.sin(math.radians(angle)))
        def inv(a,b):
            p=complex(a-x,b-y)*spin
            return (p.real,cy-p.imag)
        def lines(z,which='Outer wall'):
            return [(*inv(a,b),*inv(c,d)) for (a,b,c,d),f in by_layer[obj,z] if f==which]
        def covers(ss,pos,lo,hi,tol=.065):
            spans=sorted((min(b,d),max(b,d)) for a,b,c,d in ss if max(abs(a-pos),abs(c-pos))<tol)
            p=lo
            for u,v in spans:
                if u<=p+.02:
                    p=max(p,v)
            return p>=hi
        receipt=[]
        if role in ('base','bed'):
            for hand in ((1,-1) if role=='base' else (1,)):
                for lo,hi in h.SEATS:
                    a,b=sorted([hand*(lo+.45),hand*(hi-.45)])
                    for z in (.6,10.,26.,35.8):
                        t=z-.1
                        r=math.sqrt(R*R-t*t) if t<R/math.sqrt(2) else math.sqrt(2)*R-t
                        for s in (-1,1):
                            assert covers(lines(z),s*(r+.21),a,b),(role,hand,z,s,r)
                    bridges=[abs(u-w) for u,v,w,b2 in lines(36.2,'Bridge')if a<(v+b2)/2<b and min(u,w)<-3 and max(u,w)>3]
                    assert bridges,(role,hand,lo)
                    receipt.append(dict(y=[a,b],bridge_lines=len(bridges),longest_mm=max(bridges)))
                if role=='base':
                    for s in (-1,1):
                        for z in (30.,30.2):
                            assert covers(lines(z),s*10.29,*sorted([hand*7,hand*29]))==(z==30.)
        else:
            for lo,hi in h.SEATS:
                for s in (-1,1):
                    assert covers(lines(31.),s*(R+h.OFFSET+.21),lo,hi),(role,31,s)
                # Where the first roof opening appears, both sides have an outline.
                for z in (3.44,3.56):
                    seg=[(a,b,c,d)for a,b,c,d in lines(z)if max(abs(a),abs(c))<4 and abs(b-d)>6
                         and lo<(b+d)/2<hi]
                    assert (len(seg)>=2)==(z==3.56),(name,z,lo,seg)
                receipt.append(dict(y=[lo,hi],last_closed=3.44,first_open=3.56))
            if role=='top':
                for z in (20.5,20.6):
                    for pos in (12.21,25.79):
                        assert covers([(b,a,d,c)for a,b,c,d in lines(z)],pos,-9,9)==(z==20.5)
        results[name]=receipt
    return results


def run(tag):
    folder=FILES/tag
    path=folder/'paths.json'
    assert not path.exists()
    ev=k.load(folder/'evidence.json')
    k.read(ev['project'])
    project=k.ROOT/ev['project']['path']
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        job=Path(tmp)/'check.gcode.3mf'
        res=pack.slice_project(project,Path(tmp),job)
        assert res['return_code']==0 and not res['sliced_plates'][0]['warning_message']
        with ZipFile(job) as z:
            code=z.read('Metadata/plate_1.gcode')
        assert not re.search(rb'^; FEATURE: (Support|Prime tower|Inner wall)',code,re.M)
        results=sections(tag,code)
        print(tag,results,flush=True)
        k.save(path,dict(project=ev['project'],engine=pack.engine(),script=k.ref(Path(__file__)),
               observations=results,gcode_sha256=k.sha(code)))


if __name__=='__main__':
    for tag in sys.argv[1:]:
        run(tag)
