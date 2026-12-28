"""Read-only mechanical challenge tests, DS12 bench against retained interfaces.

Run with py -B screen.py <new-output-name>. Does not save CAD or change inputs.
The filled annuli represent all angles, not a sampled rotation. Exact Common
establishes a collision in the declared envelope, not actual manufactured fit.
"""
import json
from pathlib import Path
import sys
import zipfile
import math
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'DS12-6007-inline-2026-12-05'))
from author import (ROOT, WORK, STUDY, EXPORTS, CANONICAL_HASH, Layout, Audit,
                    NativeCadClient, runtime_receipt, import_part, read_ref, sha)
from verify_drive_stack_hardware import definitions

BASE = WORK/'bench-r4'
PROOF = BASE/'native-receipt.json'
MODEL = BASE/'Roller-300-DS12-6007-inline.limo'
REGISTER = STUDY/'DS10-export-register.json'
DONORS = STUDY/'native-DS10-authoring.json'
CACHE = ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
PINS = {
    PROOF:'32ee5480be3a3d55b2a0dc275ccc19e50c5cb1277d64adf29dbfebb72b9c7583',
    MODEL:'974fa4a23e0366d448e38e4c5dc15bce219b1ef3af0cd6da94e9a8742c15c610',
    REGISTER:'5c3268352e4ad22edb22e12fb5849aa22c6468ec3f11e089bbaaf720efd4a32a',
    DONORS:'2ee3e055d5cf6109709a3efe217b7f9a2d96942f63abe92aa72ac740ea36e1d0',
    ROOT/'tools/verify_drive_stack_hardware.py':'245af96a76b3ab23dc3d6c451281a430b16b1fd17f08331a8b76a8460e34f455',
    ROOT/'Roller-300.nbcad':CANONICAL_HASH, ROOT/EXPORTS['selected_native']['path']:EXPORTS['selected_native']['sha256'],
    WORK/'PARTS.json':'a54e8a1cdf59dd35f584697fecadfb972fb77421358ac46bb8c07297fbad65f5',
    BASE/'offline-slicing.json':'0498aa210e8cb5f681c79369bdaf11fb0891bf776d3b1f3adf49047f8b98aaf0',
    STUDY/'DS10-parts-assembly-register.json':'5442b4a98969d32be5a406591880e83fb176968e58a99d336528aec78554616e'
}

def sources():
    for path, digest in PINS.items():
        assert sha(path.read_bytes()) == digest, path
    return {p.relative_to(ROOT).as_posix():v for p,v in PINS.items()}


def run(path):
    assert __debug__ and not path.exists()
    r = dict(started=datetime.now(timezone.utc).isoformat(), inputs=sources(),
             script=sha(Path(__file__).read_bytes()), runtime=runtime_receipt(),
             scope='Mechanical review only. No changes to any source, no physical release.',
             status='in progress', contexts=[], release=False)
    def save():
        data=json.dumps(r,indent=1)
        assert len(data)<1024**2
        path.write_text(data+'\n',encoding='utf8')
    save()
    try:
        with NativeCadClient(timeout_seconds=100) as cad:
            def start(title):
                nonlocal q, a, block
                cad.call('cad_new_project',{})
                block=dict(title=title,native_boolean_ledger=[],controls=[],bodies={},imports=[])
                r['contexts'].append(block)
                q=Audit(cad,block)
                q.metrics()
                block['imports']=q.imports
                a=Layout(cad)
            def sync():
                q.metrics()
                a.ids=set(q.ids)
            def check(label,s,t,op='intersect',empty=None):
                sync()
                row=q.boolean(s,t,op,label)
                if empty is not None:
                    assert row['empty_native_topology']==empty, label
                    block['controls'].append(row['id'])
                print('empty' if row['empty_native_topology'] else 'SOLID',label,flush=True)
                save()
                return row['scratch_body_id']
            def ident(name,b):
                data=q.metrics()[b]
                assert data['triangle_count']>0
                block['bodies'][name]=data
                check('positive '+name,b,b,empty=False)
                return b
            def part(role):
                sync()
                f=proof['print_parts'][role]['step']
                data=(WORK/f['file']).read_bytes()
                assert sha(data)==f['sha256']
                return ident(role,q.import_step(role,data,dict(path=f['file'],sha256=f['sha256'])))
            def old(name):
                sync()
                return ident(name,import_part(q,name))
            def saved(number):
                name='S31-'+str(number)
                ref=refs[number]
                with zipfile.ZipFile(CACHE) as z:
                    data=z.read(ref['member'])
                assert sha(data)==ref['payload_sha256']
                sync()
                return ident(name,import_part(q,name,data))
            def ring(name,*args):
                sync()
                return ident(name,a.ring(name,*args))
            def clone(b,delta=None,mirror=False):
                sync()
                k=q.copy(b,mirror=mirror)
                if delta is not None:
                    a.move(k,delta)
                return k
            def end():
                actual=q.metrics()
                for v in block['bodies'].values():
                    assert actual[v['id']]==v
                block['original_metrics_unchanged']=True
                save()

            q=a=block=None
            proof=json.loads(PROOF.read_bytes())
            refs={u['s31_source_body_id']:u for u in json.loads(DONORS.read_bytes())['retained_S31_native_imports']}
            with zipfile.ZipFile(MODEL) as z:
                model=z.read('model.json').decode()
            load=cad.call('cad_load_project_model',{'model_json':model})
            assert not load['scene']['errors'] and len(load['document']['features'])==221
            stored=json.loads(model)
            actual=json.loads(cad.call('cad_project_model',{})['value'])
            r['replay']=dict(features=221,errors=0,views=[v['name'] for v in actual['views']],
                             views_identical=actual['views']==stored['views'])
            assert r['replay']['views_identical'] and len(actual['views'])==4
            save()

            start('01 Wheel hardware and stationary bearing parts')
            cap=part('outboard-bearing-cap')
            barrel=part('straight-bearing-barrel')
            hub=part('wheel-hub-35mm')
            check('control separated hub and cap',hub,cap,empty=True)
            wheelbolts=[v for v in definitions() if v['name'].endswith('-M4x16') and v['name'].startswith('wheel')]
            assert len(wheelbolts)==6
            block['wheel_hardware']=wheelbolts
            for i,row in enumerate(wheelbolts):
                assert row['interval_mm']==[128.7,145.3] and row['diameter_mm']==4
                center=(row['x_mm'],row['second_center_mm'])
                assert abs(math.hypot(center[0],center[1]-123)-37)<1e-6
                screw=ring('M4x16 nominal shank '+str(i+1),4,0,129.3,145.3,center)
                check('nominal screw '+str(i+1)+' vs cap',screw,cap)
                check('nominal screw '+str(i+1)+' vs hub clearance bore',screw,hub)
            tips=ring('360 deg M4 shanks worst length',78,70,128.7,145.3)
            check('all angles worst M4 vs cap',tips,cap)
            check('all angles worst M4 vs barrel',tips,barrel)
            short=ring('360 deg M4x14 assumed +0.6',78,70,130.7,145.3)
            check('all angles M4x14 vs cap',short,cap)
            alt=ident('cap moved 3 inward',clone(cap,[0,-3,0]))
            check('all angles worst M4 vs shifted cap',tips,alt)
            check('shifted cap vs hub',alt,hub)
            check('shifted cap vs old barrel shows required redesign',alt,barrel)
            sync()
            head=a.cone('M3 flush envelope 60 deg',129.24,130.64,3,5.8)
            a.move(head,[17.9,0,-35.8*math.sqrt(3)/2])
            ident('M3 flush head',head)
            check('M3 flush head vs cap',head,cap)
            check('M3 flush head vs rotating M4 shanks',head,tips)
            end()

            start('02 Clamp reactions and drive clearances')
            receiver=part('ramped-receiver')
            hub=part('wheel-hub-35mm')
            check('negative separated receiver and hub',receiver,hub,empty=True)
            sync()
            nut=ident('AF10 locknut sharp seat 68.4 to 74.4',a.hexagonal('nut as seated',10,68.4,74.4))
            check('nominal nut vs receiver',nut,receiver)
            for distance in (.1,.4):
                shifted=ident('nut plus '+str(distance),clone(nut,[0,distance,0]))
                check('AF10 nut deeper by '+str(distance),shifted,receiver)
            for offset in (.1,.2):
                shifted=ident('hub deeper '+str(offset),clone(hub,[0,-offset,0]))
                check('hex bottoming at '+str(offset)+' shorter clamp stack',shifted,receiver)
            end()

            start('03 Packaging both sides against the shared frame and fixed references')
            frame=old('candidate-frame')
            barrel=part('straight-bearing-barrel')
            cap=part('inboard-bearing-cap')
            receiver=part('ramped-receiver')
            hood=saved(461)
            tray=saved(505)
            servos={}
            for sign,side,i in [(1,'left',12),(-1,'right',29)]:
                servo=saved(i)
                servos[sign]=ident(side+' coaxial case',clone(servo,[-49.67225647,sign*5.8,0]))
            check('opposite cases',servos[1],servos[-1],empty=True)
            for sign,side,i in [(1,'left',558),(-1,'right',575)]:
                guard=saved(i)
                s=servos[sign]
                b,f,u=(barrel,cap,receiver) if sign==1 else (
                    ident('right '+k,clone(obj,mirror=True)) for k,obj in
                    [('barrel',barrel),('cap',cap),('receiver',receiver)])
                for label,obj in [('case',s),('barrel',b),('front cap',f),('receiver',u)]:
                    check(side+' '+label+' vs DS10 frame',obj,frame)
                    check(side+' '+label+' vs S31 hood',obj,hood)
                    check(side+' '+label+' vs S31 guard',obj,guard)
                    check(side+' '+label+' vs S31 tray',obj,tray)
                for mm in (12.4,12.8):
                    shifted=ident(side+' case inboard '+str(mm),clone(s,[0,-sign*mm,0]))
                    check(side+' case at '+str(mm)+' vs opposite',shifted,servos[-sign])
                    if mm==12.4:
                        check(side+' disengaged case vs frame',shifted,frame)
                        lifted=ident(side+' case lifted 24',clone(shifted,[0,0,24]))
                        check(side+' case lifted 24 vs retained tray',lifted,tray)
            end()
        assert sources()==r['inputs'] and r['runtime']==runtime_receipt()
        r.update(status='review completed with physical hold',sources_preserved=True)
    except BaseException as exc:
        r.update(status='incomplete',error=repr(exc)[:1000])
        raise
    finally:
        save()

if __name__=='__main__':
    dest=Path(sys.argv[1])
    assert dest.name==str(dest) and dest.suffix=='.json'
    run(HERE/dest)

