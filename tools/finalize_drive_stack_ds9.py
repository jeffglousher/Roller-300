"""Save the native captive-nut candidate while preserving all inherited views."""
import io,json,zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from archive_owned_native_revision import restore
OUT=STUDY/'native-DS9-authoring.json'
DEST=STUDY/'native/Roller-300-DS9-serviceable-candidate.limo'

def main():
 need(not OUT.exists() and not DEST.exists(),'Existing output')
 archive=STUDY/'native/DS8-superseded-native-lossless.zip';data,desc=restore(archive)
 with zipfile.ZipFile(io.BytesIO(data))as z:model=json.loads(z.read('model.json'))
 prev_path=STUDY/'native-DS8-authoring.json';prev=json.loads(prev_path.read_text());scout_path=STUDY/'native-DS9b-joint-hardware-scout.json';scout=json.loads(scout_path.read_text())
 need(scout['run_complete'] and not scout.get('findings') and all(x['empty_Common']for x in scout['checks']),'Scout blockers')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(archive),bind(prev_path),bind(scout_path),bind(__file__)],'parts':dict(prev['parts']),'right_parts':dict(prev['right_parts']),'width_contract':prev['width_contract'],'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'changes':['Native imported replacement rails with open-top keyed M4 nyloc and steel-washer loading wells. Load after rails are mounted in upright open fixture; housing covers wells after axial installation.','Four M4x18 ISO7380 axial screws per vehicle, two per side; 2.5mm external hex drive accessible after wheel removal. Conservative minimum thread projection1.8mm includes screw18+/-0.6, two washers0.9..1.1 and two printed fins3.8..4.2mm each, nut5.0mm maximum. Verify actual purchased hardware and printed dimensions.','Original mounts, housing/bearings, approved shafts/horns, drivetrain and width correction inherited unchanged.']}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   r['source_replay']=replay(c,model,json.dumps(model,separators=(',',':')),'DS8 archived source for DS9')
   a=Inspector(c);a.ids={b['id']for b in a.bodies()};audit=Audit(c,{'native_boolean_ledger':[]});audit.metrics()
   for role in('positive-rail','negative-rail'):
    a.ids=set(audit.metrics());ref=scout['exports'][role]['STEP'];r['inputs'].append(ref);body=a.import_step('DS9 final '+role,bound_path(ref));r['parts'][role]=body;audit.metrics();r['right_parts'][role]=audit.copy(body,mirror=True)
   r['right_mirror_contract']=prev['right_mirror_contract'];selected=list(r['parts'].values())+list(r['right_parts'].values())
   for name,vis,pos,target in [('41 DS9 SELECTED BOTH SIDES',selected,[340,430,310],[0,0,123]),('42 DS9 captive support joints',[r['parts'][k]for k in('candidate-frame','bearing-housing','positive-rail','negative-rail')],[220,280,180],[0,104,68])]:
    c.call('upsert_named_view',{'name':name,'visible_body_ids':vis,'camera':{'position':pos,'target':target,'up':[0,0,1]}})
   native=json.loads(c.call('cad_project_model',{})['value']);audit.metrics()
   c.call('project_set_visibility',{'hidden_body_ids':sorted(set(audit.metrics())-set(selected)),'hidden_sketch_names':[s['name']for s in native['sketches']],'hidden_datum_plane_ids':[s['datum_id']for s in native['datum_planes']]})
   payload=c.call('cad_project_model',{})['value'];final=json.loads(payload);need(final['views'][:len(model['views'])]==model['views'],'Historical views changed');need(c.call('cad_compare_solids',{})['error_count']==0,'Native errors')
   result=io.BytesIO()
   with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED)as z:
    z.writestr('manifest.json',json.dumps({'application':'Limo CAD','format':'limo-cad-project','container_version':1,'model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));z.writestr('model.json',payload)
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(result.getvalue())+BUDGET<=STUDY_BUDGET,'Study cap')
   DEST.write_bytes(result.getvalue());r.update(native_project=bind(DEST),run_complete=True,native_feature_count=len(final['document']['history']['features']),native_error_count=0,named_views_preserved=len(model['views']),new_named_views=2,status='NATIVE CANDIDATE SAVED; complete verification pending')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
