"""Continuous side-access requirements, with today's frame as negative design evidence."""
from pathlib import Path
import json
import zipfile
import sys
from screen import (sources, sha, CACHE, DONORS, HERE, Layout, NativeCadClient,
                    Audit, runtime_receipt, import_part, MODEL)
from native_cad_client import find_base64

CUP=HERE/'cup/Roller-300-mechanical-review.limo'
CUP_HASH='cb7c54948098d059557bfa4be0be55778bda33adaddf210e14b59158ef20ff1f'

def main(dest):
    assert not dest.exists() and sha(CUP.read_bytes())==CUP_HASH
    r=dict(status='working',source=sources(),runtime=runtime_receipt(),model=CUP_HASH,
           script=sha(Path(__file__).read_bytes()),release=False,contexts=[])
    def save():
        data=json.dumps(r,indent=1)
        assert len(data)<1024**2
        dest.write_text(data+'\n',encoding='utf8')
    def start(title):
        nonlocal a,q,ctx
        cad.call('cad_new_project',{})
        ctx=dict(title=title,native_boolean_ledger=[],controls=[])
        r['contexts'].append(ctx)
        a=Layout(cad)
        q=Audit(cad,ctx)
        q.metrics()
        ctx['imports']=q.imports
    def sync():
        q.metrics()
        a.ids=set(q.ids)
    def test(label,x,y,op='intersect',expected=None):
        sync()
        row=q.boolean(x,y,op,label)
        print('empty' if row['empty_native_topology'] else 'SOLID',label,flush=True)
        if expected is not None:
            assert row['empty_native_topology']==expected,label
            ctx['controls'].append(row['id'])
        save()
        return row['scratch_body_id']
    def ctrl(label,b):
        test('positive '+label,b,b,expected=False)
        return b
    def saved(i):
        with zipfile.ZipFile(CACHE) as z:
            ref=refs[i]
            raw=z.read(ref['member'])
        assert sha(raw)==ref['payload_sha256']
        sync()
        return ctrl('S31 '+str(i),import_part(q,str(i),raw))
    def load(label,data):
        sync()
        k=import_part(q,label,data)
        return ctrl(label,k)
    def mirror(b):
        sync()
        return q.copy(b,mirror=True)

    a=q=ctx=None
    try:
        refs={v['s31_source_body_id']:v for v in json.loads(DONORS.read_bytes())['retained_S31_native_imports']}
        with NativeCadClient(timeout_seconds=100) as cad:
            with zipfile.ZipFile(CUP) as z:
                raw=z.read('model.json').decode()
            doc=json.loads(raw)
            replay=cad.call('cad_load_project_model',{'model_json':raw})
            assert not replay['scene']['errors'] and len(replay['document']['features'])==329
            assert doc['views'][5]['visible_body_ids']==[1,10,34,38,52,54,62,63,64,65,68,70,72,74,76,78]
            parts={}
            for key,k in [('peg',1),('receiver',10),('left case',52),('right case',53),('front',34),
                          ('cup',54),('inner',62),('outer',63),('bearing1',38),('bearing2',64),('hub',65)]:
                _,parts[key]=find_base64(cad.call('solid_export_step',{'body_ids':[k]}))
            start('A. Shape containment, wheel and six fasteners removed first')
            objs={k:load(k,v) for k,v in parts.items()}
            sync()
            # Moving +Y 64 mm puts receiver mouth Y119.9 past Y105. Case follows
            # only after the cartridge has been completely taken away.
            narrow=a.ring('Socket side access',43,0,55.8,154)
            wide=a.ring('Cartridge removal channel',81,0,81.2,192)
            skirt=a.ring('External flange free space',87,0,130.9,211)
            for label,b in [('narrow',narrow),('wide',wide),('skirt',skirt)]:
                ctrl(label,b)
            for role in ['receiver','cup','front','bearing1','bearing2','inner','outer']:
                test(role+' within removal envelope',objs[role],narrow if role=='receiver' else wide,'cut',True)
            remain=test('hub outside receiver channel',objs['hub'],narrow,'cut',False)
            remain=test('hub material requiring space outside cup',remain,wide,'cut',False)
            test('hub remainder inside external cover',remain,skirt,'cut',True)
            sync()
            case=a.box('Servo route from centre',[-10.5,6,84.75],[21,153,57])
            flange=a.ring('Adapter route',29,0,44,178)
            for label,b in [('case',case),('flange',flange)]:
                ctrl(label,b)
            test('left case included',objs['left case'],case,'cut',True)
            test('right case included',objs['right case'],mirror(case),'cut',True)
            test('adapter included',objs['peg'],flange,'cut',True)
            test('case and opposite',case,objs['right case'],expected=True)
            test('right case and opposite',mirror(case),objs['left case'],expected=True)
            test('flange and opposite',flange,objs['right case'],expected=True)
            sync()
            # Receiver exits +Y relative to the peg, equivalent to peg -Y motion.
            # All prismatic sections of the peg are included by constant profiles.
            cover=a.rounded_square('Peg relative sweep during first 12.4',1,43,67.1001)
            a.combine(cover,a.ring('Flange relative sweep',28.02,0,31.79,55.501))
            ctrl('peg sweep',cover)
            test('adapter inside sweep',objs['peg'],cover,'cut',True)
            test('relative peg sweep and receiver',cover,objs['receiver'],expected=True)
            test('seated case vs receiver channel',objs['left case'],narrow,expected=True)
            test('seated adapter vs cup channel',objs['peg'],wide,expected=True)
            sync()
            # Continuous union volume, including 0.5 mm nominal radial cover over cup.
            # Keep masks separate so a new bracket can re-use the exact staging.
            exported={}
            for name,k in [('case',case),('adapter',flange),('receiver',narrow),('cup',wide),('external',skirt)]:
                _,exported[name]=find_base64(cad.call('solid_export_step',{'body_ids':[k]}))
            r['masks']={k:sha(v) for k,v in exported.items()}
            start('B. Fixed references vs conservative outward routes on both sides')
            obstacles={'frame':ctrl('frame',import_part(q,'candidate-frame')),
                       'hood':saved(461),'tray':saved(505),'cradle':saved(664),'battery':saved(689)}
            for name,data in exported.items():
                l=load(name,data)
                if name=='external':
                    # Independent mask to bound everything retained inside the wheel's inner edge.
                    sync()
                    bound=a.box('Chassis enclosure',[-82,-106,40],[164,212,168])
                    ctrl('enclosure',bound)
                    for key,body in obstacles.items():
                        test(key+' contained by Y106 bounds',body,bound,'cut',True)
                    test('external beyond frame',l,bound,expected=True)
                    test('external beyond right frame',mirror(l),bound,expected=True)
                    continue
                right=ctrl('right '+name,mirror(l))
                for side,mask in [('left',l),('right',right)]:
                    for key,body in obstacles.items():
                        test(side+' '+name+' vs '+key,mask,body)
            r['status']='screened, fixture required'
        assert sources()==r['source'] and sha(CUP.read_bytes())==CUP_HASH and runtime_receipt()==r['runtime']
        r['sources_preserved']=True
    except BaseException as exc:
        r.update(status='incomplete',error=repr(exc)[:1000])
        raise
    finally:
        save()


if __name__=='__main__':
    assert __debug__ and Path(sys.argv[1]).name==sys.argv[1] and sys.argv[1].endswith('.json')
    main(HERE/sys.argv[1])

