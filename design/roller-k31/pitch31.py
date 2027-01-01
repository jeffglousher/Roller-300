"""Bracket contact of the rear S05 carrier with a level floor on the full-size tires."""
from integrate31 import *


def rock(c,r):
    g=Proof(c,r,'Rear carrier pitch about the wheel axis','slot pack')
    floor=g.positive('ground',g.a.box('Floor',[-260,-160,-80],[520,320,80]))
    for angle in (0,10,14.9,15.2,18):
        for name,z in [('slot',30),('pack',36)]:
            a=math.radians(angle)
            gap=123-128*math.sin(a)-(123-z)*math.cos(a)
            r['lowest_corner'].append([name,angle,gap])
            g.check(f'{name} rear down {angle}',g.transform(name,angle=-angle),floor,gap>0,ctrl=gap<0)
    g.preserved()


if __name__=='__main__':
    path=P/'pitch.json'
    assert __debug__ and not path.exists()
    files={n:q for n,q in sources().items()if n in ('slot','pack')}
    r=dict(runtime=k.runtime_receipt(),files=files,script=k.ref(Path(__file__)),lowest_corner=[],groups=[],status='started')
    try:
        with k.NativeCadClient(timeout_seconds=150) as c:
            rock(c,r)
        for ref in [*files.values(),r['script']]:
            k.read(ref)
        g,=r['groups']
        r['findings']=[row['label']for row in g['native_boolean_ledger']
                       if row['empty_native_topology'] != g['expect_empty'][row['label']]]
        r['status']='findings' if r['findings'] else 'completed'
        print(r['status'],r['findings'],r['lowest_corner'])
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:400])
        raise
    finally:
        k.save(path,r)
