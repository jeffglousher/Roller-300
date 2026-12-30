"""Check S03 attachment tooling with the two external STEP inputs, read-only."""
from service22 import *
E3=E.parent/'stack-03'

def run():
    dest=D/'s03-mount.json'
    assert __debug__ and not dest.exists() and runtime_receipt()==K['runtime']
    src=E3/'assembly.json'
    s=load(src)
    assert s['inputs']['frame']==files()['frame']
    pair={k+'-arm':s['geometry'][n]['file']for k,n in [('left','Arm 1'),('right','Arm -1')]}
    r=dict(runtime=K['runtime'],files=files()|pair,script=ref(Path(__file__)),electrical=ref(src),
           helper=ref(D/'service22.py'),source=ref(D/'carrier/build.json'),groups=[],status='started')
    try:
        with NativeCadClient(timeout_seconds=240)as c:mount(c,r)
        for v in [*r['files'].values(),r['electrical'],r['helper'],r['source']]:read(v)
        r['findings']=[x['label']for d in r['groups']for x in d['native_boolean_ledger']if x['empty_native_topology']!=d['expect_empty'][x['label']]]
        r['status']='findings'if r['findings']else'completed'
        print('S03',r['status'],r['findings'],flush=True)
    except BaseException as e:
        r['error']=repr(e)[:480]
        raise
    finally:save(dest,r)
if __name__=='__main__':run()
