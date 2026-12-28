"""Native final candidate with axial service bolts and both assembled sides."""
import io,json,zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from archive_owned_native_revision import restore
OUT=STUDY/'native-DS8-authoring.json';DEST=STUDY/'native/Roller-300-DS8-serviceable-candidate.limo'
def main():
 need(not OUT.exists()and not DEST.exists(),'Existing output')
 archive=STUDY/'native/DS7-rejected-native-lossless.zip';data,desc=restore(archive)
 with zipfile.ZipFile(io.BytesIO(data))as z:model=json.loads(z.read('model.json'))
 prev_path=STUDY/'native-DS7-authoring.json';prev=json.loads(prev_path.read_text(encoding='utf-8'));scout_path=STUDY/'native-DS8b-service-scout.json';scout=json.loads(scout_path.read_text(encoding='utf-8'));need(scout['run_complete']and all(x['empty_Common']for x in scout['poses']),'Scout blockers')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(archive),bind(prev_path),bind(scout_path),bind(__file__)],'parts':dict(prev['parts']),'width_contract':prev['width_contract'],'source_native_original_sha256':desc['original']['sha256'],'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'changes':['Two M4x18 axial housing/rail joint screws at X+/-24,Z68, underheadY114.5; washersY113.5..114.5 and104.5..105.5, nylocsY99.5..104.5. Nominal tipY96.5, minimum2.4mm nut projection for +/-0.6mm screw tolerance. Wheel removed before straight external driver access.','Joint fins stand above original mounting screw tips and behind their axes; original four M4x25 mount screws remain.','Right module explicitly mirrored natively; inherited views and history preserved.']}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   r['source_replay']=replay(c,model,json.dumps(model,separators=(',',':')),'DS7 archived source for DS8')
   a=Inspector(c);a.ids={b['id']for b in a.bodies()}
   for role in('bearing-housing','positive-rail','negative-rail'):
    ref=scout['exports'][role];r['inputs'].append(ref);r['parts'][role]=a.import_step('DS8 final '+role,bound_path(ref))
   audit=Audit(c,{'native_boolean_ledger':[]});audit.metrics();right={}
   for role,body in r['parts'].items():
    if role=='candidate-frame':continue
    copied=audit.copy(body,mirror=True);right[role]=copied
   r['right_parts']=right;r['right_mirror_contract']={'rotation':[0,0,1,0],'pivot':{'x':0,'y':0,'z':123},'translation':{'x':0,'y':0,'z':0},'copy':True}
   selected=list(r['parts'].values())+list(right.values())
   for name,vis,pos,target in [('39 DS8 SELECTED BOTH SIDES',selected,[340,430,310],[0,0,123]),('40 DS8 axial support joints',[r['parts'][k]for k in('candidate-frame','bearing-housing','positive-rail','negative-rail')],[220,280,180],[0,98,68])]:
    c.call('upsert_named_view',{'name':name,'visible_body_ids':vis,'camera':{'position':pos,'target':target,'up':[0,0,1]}})
   native=json.loads(c.call('cad_project_model',{})['value'])
   c.call('project_set_visibility',{'hidden_body_ids':sorted(set(audit.metrics())-set(selected)),'hidden_sketch_names':[s['name']for s in native['sketches']],'hidden_datum_plane_ids':[s['datum_id']for s in native['datum_planes']]})
   payload=c.call('cad_project_model',{})['value'];final=json.loads(payload);need(final['views'][:len(model['views'])]==model['views'],'Historical views changed');need(c.call('cad_compare_solids',{})['error_count']==0,'Native errors')
   result=io.BytesIO()
   with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED)as z:z.writestr('manifest.json',json.dumps({'application':'Limo CAD','format':'limo-cad-project','container_version':1,'model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));z.writestr('model.json',payload)
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(result.getvalue())+BUDGET<=STUDY_BUDGET,'Study cap')
   DEST.write_bytes(result.getvalue());r.update(native_project=bind(DEST),run_complete=True,native_feature_count=len(final['document']['history']['features']),native_error_count=0,named_views_preserved=len(model['views']),new_named_views=2,status='NATIVE CANDIDATE SAVED; full qualification pending')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
