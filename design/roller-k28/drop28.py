"""Apply the existing servo ear, coupling and parking sweep to the K28 frame."""
from parts28 import D, F, k, preflight, BASE, parts
from pathlib import Path
import service15


def verify():
    preflight()
    path=D/'drop.json'
    assert __debug__ and not path.exists()
    stock=parts()
    files=k.load(D.parent/'roller-k24/fasteners.json')['files'] | {
        'frame':stock['frame']['step'],'frame-coupon':stock['frame-coupon']['step'],'cap':stock['lid']['step']}
    r=dict(model=k.ref(F/'Roller-300-K28.limo'),runtime=BASE['runtime'],script=k.ref(Path(__file__)),
           method=k.ref(Path(service15.__file__)),groups=[],files=files,status='started')
    try:
        with k.NativeCadClient(timeout_seconds=210)as c:
            service15.drop(c,r)
        preflight()
        k.read(r['model'])
        g,=r['groups']
        assert g['source_metrics_preserved']
        for item in g['imports']:
            k.read(item['file'])
        r['findings']=[v['label']for v in g['native_boolean_ledger']
                       if v['empty_native_topology']!=g['expect_empty'][v['label']]]
        r['status']='findings'if r['findings']else'completed'
        print('drop',len(g['native_boolean_ledger']),r['status'],r['findings'])
    except BaseException as e:
        r.update(status='failed',error=repr(e)[:350])
        raise
    finally:
        k.save(path,r)


if __name__=='__main__':
    verify()
