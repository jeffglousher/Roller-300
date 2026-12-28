"""Review exact exported bodies in owned native scratch documents."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile

from slice_review import MODEL_HASH, ROOT, STUDY, WORK, payload, read_ref, sha
from native_cad_client import DEFAULT_EXECUTABLE, NativeCadClient
from verify_drive_stack_chassis_complete import Audit
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor

MANIFEST = DEFAULT_EXECUTABLE.with_name('runtime-manifest.json')
EXPORTS = json.loads((STUDY/'DS10-export-register.json').read_text(encoding='utf-8'))
STEPS = {r['role']:next(f for f in r['files'] if f['format']=='STEP')
         for r in EXPORTS['rows'] if r['side']=='left'}


def runtime_receipt():
    raw = MANIFEST.read_bytes()
    manifest = json.loads(raw)
    for row in manifest['payload']:
        member = (MANIFEST.parent/row['path']).resolve()
        assert member.is_relative_to(MANIFEST.parent.resolve())
        with member.open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'], member
    return {'build':manifest['source']['revision'],'executable_sha256':manifest['executable_sha256'],
            'manifest_sha256':sha(raw),'payloads_verified':len(manifest['payload'])}


def import_part(audit, role, content=None):
    raw = payload(STEPS[role]) if content is None else content
    return audit.import_step(role,raw,{'path':'memory/'+role+'.step','sha256':sha(raw)})


def interface_probes(client):
    record = {'native_boolean_ledger':[]}
    audit = Audit(client,record)
    audit.metrics()
    wheel = import_part(audit,'wheel-core')
    tread = import_part(audit,'tread')
    author = ExactWitnessAuthor(client)

    def ring(name,d,inside,lo,hi):
        author.ids=set(audit.ids)
        body=author.ring(name,d,inside,lo,hi)
        audit.metrics()
        return body

    def add_join(target,other):
        client.call('solid_combine',{'target_body_id':target,'tool_body_ids':[other],
                                    'operation':'join','keep_tools':True})
        audit.metrics()

    def common(body,fixture,label):
        return audit.boolean(body,fixture,'intersect',label)['empty_native_topology']

    # A full tread tube plus six extended key boxes contains the actual tread
    # and every translated pose from seated to 40 mm outboard. The 40 mm
    # endpoint is past the wheel Ymax. Retaining ring removed first.
    profile=ring('tread tube static cover',246.004,242,111.349,145.151)
    swept=ring('tread tube outward sweep',246.004,242,111.349,185.151)
    for i in range(6):
        angle=(i+.5)*math.pi/3
        for target,length in [(profile,32.01),(swept,72.01)]:
            author.ids=set(audit.ids)
            key=author.box(f'tread key {i} cover {target}',[120.198,113.095,119.997],[1.106,length,6.006],angle)
            audit.metrics()
            add_join(target,key)
    assert not common(wheel,wheel,'positive wheel control')
    assert not common(tread,tread,'positive tread control')
    assert not common(swept,swept,'positive tread swept solid control')
    record['as_seated_wheel_tread_empty_common']=common(wheel,tread,'actual wheel and tread at installed pose')
    record['static_cover_complete']=audit.boolean(tread,profile,'cut','actual tread minus static profile cover')['empty_native_topology']
    record['full_sweep_clear']=common(swept,wheel,'wheel versus continuous 0..40 mm outward tread sweep')
    if not record['full_sweep_clear']:
        for mm in [.1,.5,1,3,10,20,35,40]:
            moved=audit.copy(tread)
            author.move(moved,[0,mm,0]);audit.metrics()
            record.setdefault('actual_pose_checks',[]).append({'displacement_mm':mm,'empty_common':common(moved,wheel,'actual tread at outward '+str(mm))})
    record['method']='Exact native CAD solids imported from hash-verified DS10 STEP. Design intent sweep confirmed only when actual tread lies in cover and the whole cover sweep has empty Common.'
    return record


def assembly_scene(client, folder):
    client.call('cad_new_project',{})
    audit = Audit(client,{'native_boolean_ledger':[]})
    audit.metrics()
    roles = ['wheel-core','tread','tread-ring','rotating-hub','bearing-reference-1',
             'inner-spacer','bearing-reference-2','bearing-housing','inboard-housing-cap',
             'outboard-housing-cap','positive-rail','negative-rail','wheel-pulley','input-24T-pulley',
             'input-carrier','input-inboard-input-retainer','input-outboard-input-retainer',
             'input-horn-REX-adapter','input-servo-bridge']
    cache=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
    merge=json.loads((STUDY/'native-DS10-authoring.json').read_text(encoding='utf-8'))
    retained={r['s31_source_body_id']:r for r in merge['retained_S31_native_imports']}
    ids={role:import_part(audit,role) for role in roles}
    with zipfile.ZipFile(cache) as source:
        for role,i in [('608 pair',5),('belt envelope',11),('servo',12),('metal horn',445),('48 mm REX',447),
                       ('input spacer',449),('input shim',451),('input washer',453),('input end screw',455)]:
            row=retained[i]
            raw=source.read(row['member'])
            assert sha(raw)==row['payload_sha256']
            ids[role]=import_part(audit,role,raw)

    def view(name, visible, position, target, offsets=None):
        args={'name':name,'visible_body_ids':[ids[k] for k in visible],
              'camera':{'position':position,'target':target,'up':[0,0,1]}}
        if offsets:
            args['part_offsets']=[{'body_id':ids[k],'translation':v} for k,v in offsets.items()]
        client.call('upsert_named_view',args)

    view('wheel', ['wheel-core','tread','tread-ring','rotating-hub'],
         [300,530,340],[0,155,126], {'tread':[0,42,0],'tread-ring':[0,86,0],'rotating-hub':[0,-45,0]})
    view('bearing', ['rotating-hub','bearing-reference-1','inner-spacer','bearing-reference-2',
         'bearing-housing','inboard-housing-cap','outboard-housing-cap','positive-rail','negative-rail','wheel-pulley'],
         [216,375,245],[0,116,108], {'rotating-hub':[0,125,0],'outboard-housing-cap':[0,55,0],
         'bearing-reference-2':[0,34,0],'inner-spacer':[0,16,0],'inboard-housing-cap':[0,-26,0],'wheel-pulley':[0,-55,0]})
    view('drive',['wheel-pulley','input-24T-pulley','belt envelope','608 pair','48 mm REX','input-carrier',
         'input-inboard-input-retainer','input-outboard-input-retainer','servo','input-horn-REX-adapter','metal horn','input-servo-bridge'],
         [185,229,244],[28,60,119])
    view('servo',['input-24T-pulley','608 pair','48 mm REX','servo','metal horn','input-horn-REX-adapter','input-servo-bridge',
         'input spacer','input shim','input washer','input end screw'],[159,210,214],[49,49,124],
         {'servo':[0,-42,0],'input-servo-bridge':[0,-42,0],'metal horn':[0,-22,0],'input-horn-REX-adapter':[0,-9,0],
         'input spacer':[0,18,0],'input shim':[0,25,0],'input washer':[0,32,0],'input end screw':[0,45,0]})
    native=client.call('cad_project_model',{})['value']
    model=json.loads(native)
    dest=folder/'Review.limo'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json',json.dumps({'application':'Limo CAD','container_version':1,'format':'limo-cad-project',
                                              'model':'model.json','model_schema_version':model['schema_version']}))
        z.writestr('model.json',native)
    return dest,len(model['document']['history']['features'])


def captures(project, expected, folder):
    from native_cad_project_client import NativeProjectClient
    # Reuse its owned desktop launch protocol, but confine the private spool to
    # the review's temp directory. No replay of the large production model.
    original = subprocess.Popen
    def launch(args, **opts):
        if len(args)==2 and args[0]==str(DEFAULT_EXECUTABLE) and args[1]==str(project):
            opts['env']['LIMO_CAD_SESSION_DIR']=str(folder/'session')
        return original(args,**opts)

    class ReviewProject(NativeProjectClient):
        def __init__(self):
            self.session_directory=folder/'session'
            self.session_directory.mkdir()
            def start(args,**opts):
                assert args==[str(DEFAULT_EXECUTABLE),'--headless']
                env=os.environ.copy();env['LIMO_CAD_SESSION_DIR']=str(self.session_directory)
                startup=subprocess.STARTUPINFO()
                startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
                return launch([str(DEFAULT_EXECUTABLE),str(project)],env=env,startupinfo=startup,**opts)
            with patch('native_cad_client.subprocess.Popen',side_effect=start):
                NativeCadClient.__init__(self,timeout_seconds=35)

    rows=[]
    with ReviewProject() as desktop:
        ready=desktop.wait_for_project(timeout_seconds=45,expected_features=expected)
        session=ready['session_id']
        for view in ('wheel','bearing','drive','servo'):
            desktop.call('recall_named_view',{'name':view})
            desktop.call('cad_interface',{'action':'view','view':'current','fit':True,'session_id':session})
            file=WORK/(view+'-native-review.png')
            result=desktop.call('cad_interface',{'action':'capture','path':str(file),'overwrite':False,'session_id':session})
            assert result.get('status')=='applied' and file.is_file()
            print('Captured',view,flush=True)
            rows.append({'view':view,'name':file.name,'sha256':sha(file.read_bytes())})
            assert sum(p.stat().st_size for p in folder.rglob('*') if p.is_file()) < 160*1024*1024, 'Scratch CAD spool ceiling'
    return rows


def main():
    assert EXPORTS['selected_native']['sha256']==MODEL_HASH
    read_ref(EXPORTS['selected_native'])
    record={'native_runtime':runtime_receipt(),'source_model_sha256':MODEL_HASH,'physical_fit':False}
    out=WORK/('native-review-r2.json' if '--r2' in sys.argv else 'native-review.json')
    assert not out.exists()
    with tempfile.TemporaryDirectory(prefix='native-scratch-',dir=WORK) as temp:
        folder=Path(temp).resolve()
        assert folder.parent==WORK.resolve()
        with NativeCadClient(timeout_seconds=90) as c:
            if '--visuals-only' not in sys.argv:
                try:
                    record['tread_withdrawal']=interface_probes(c)
                    print('Tread sweep',[(k,v) for k,v in record['tread_withdrawal'].items() if isinstance(v,bool)],flush=True)
                except Exception as exc:
                    record['tread_probe_error']=str(exc)[:2000]
            out.write_text(json.dumps(record,indent=2),encoding='utf-8')
            if '--probes-only' not in sys.argv:
                project,count=assembly_scene(c,folder)
        if '--probes-only' not in sys.argv:
            record['captures']=captures(project,count,folder)
    read_ref(EXPORTS['selected_native'])
    out.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
