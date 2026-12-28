"""Native DS10 integration: corrected bearing housing/caps plus all39 retained S31 references."""
import io,json,zipfile,time
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from native_cad_project_client import NativeProjectClient
OUT=STUDY/'native-DS10-authoring.json';DEST=STUDY/'native/Roller-300-DS10-unpowered-fit-prototype.limo'
CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip';SOURCE=ROOT/'work/native-verifier-cache/DS9-source-cb80534b.limo'

class StableProjectClient(NativeProjectClient):
 def call(self,tool,arguments=None):
  for attempt in range(4):
   try:return super().call(tool,arguments)
   except RuntimeError as error:
    if tool not in ('cad_compare_solids','cad_project_model')or 'attachment_unavailable'not in str(error)or attempt==3:raise
    time.sleep(.5)
    for refresh_attempt in range(4):
     try:super().call('cad_refresh',{});break
     except RuntimeError:
      if refresh_attempt==3:raise
      time.sleep(.5)

def main():
 need(not OUT.exists()and not DEST.exists(),'Existing output');previous_path=STUDY/'native-DS9-authoring.json';prev=json.loads(previous_path.read_text());need(sha(SOURCE)==prev['native_project']['sha256'],'DS9 reader source differs');model,_=project(SOURCE);cap_path=STUDY/'native-DS10-cap-corners.json';house_path=STUDY/'native-DS10-housing-clearance.json';caps=json.loads(cap_path.read_text());house=json.loads(house_path.read_text());need(caps['run_complete']and house['run_complete'],'Correction proof incomplete')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(SOURCE),bind(previous_path),bind(cap_path),bind(house_path),bind(CACHE),bind(__file__),bind(ROOT/'Roller-300.nbcad')],'parts':dict(prev['parts']),'right_parts':dict(prev['right_parts']),'width_contract':prev['width_contract'],'canonical_s31_preserved':True,'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'selected_scope':'Unpowered open one-drive receiving/fit prototype. Both-side output/input geometry and39 retained S31 reference bodies integrated for review. Physical receiving, strength, quietness and powered child use remain separate gates.'}
 try:
  with StableProjectClient(SOURCE,timeout_seconds=300)as c,zipfile.ZipFile(bound_path(house['native_exports']))as hz,zipfile.ZipFile(bound_path(caps['native_exports']))as cz,zipfile.ZipFile(CACHE)as cache:
   r['source_replay']=c.wait_for_project(expected_features=2103);a=Audit(c,{'native_boolean_ledger':[]});a.metrics();r['parts']['bearing-housing']=a.import_step('DS10 cleared bearing housing',hz.read('DS10-bearing-housing.step'),{'path':'memory/DS10-bearing-housing.step','sha256':digest(hz.read('DS10-bearing-housing.step')),'archive':house['native_exports']});r['right_parts']['bearing-housing']=a.copy(r['parts']['bearing-housing'],mirror=True)
   for side,parts in [('left',r['parts']),('right',r['right_parts'])]:parts['inboard-housing-cap']=a.import_step('DS10 '+side+' relieved front cap',cz.read('DS10-'+side+'-inboard-housing-cap.step'),{'path':'memory/DS10-'+side+'-inboard-housing-cap.step','sha256':digest(cz.read('DS10-'+side+'-inboard-housing-cap.step')),'archive':caps['native_exports']})
   manifest=json.loads(cache.read('manifest.json'));need(manifest['source_sha256']==SOURCE_SHA and manifest['runtime_sha256']==r['native_runtime_sha256'],'S31 cache provenance differs');retained={};receipts=[]
   for item in manifest['exports']:
    payload=cache.read(item['member']);need(digest(payload)==item['sha256'],'S31 payload differs');source_id=int(item['role'].split(':')[1]);body=a.import_step('S31 reference '+str(source_id),payload,{'path':'memory/S31-'+str(source_id)+'.step','sha256':digest(payload)});retained[source_id]=body;receipts.append({'s31_source_body_id':source_id,'ds10_body_id':body,'payload_sha256':digest(payload),'member':item['member']});print('DS10 integrate S31 '+str(source_id),flush=True)
   need(len(retained)==39,'Retained scope shrank');r['retained_S31_native_imports']=receipts;r['actual_native_part_imports']=a.imports;r['inputs'].extend([house['native_exports'],caps['native_exports']])
   params=json.loads((ROOT/'parameters.json').read_text())['assembly_parts'];left_input=[retained[x]for x in params['input moving bodies L']]+[retained[11]];right_input=[retained[x]for x in params['input moving bodies R']]+[retained[28]];both=list(r['parts'].values())+list(r['right_parts'].values())+left_input+right_input;one=list(r['parts'].values())+left_input;all_fit=list(r['parts'].values())+list(r['right_parts'].values())+list(retained.values())
   for name,vis,pos,target in [('43 DS10 BOTH DRIVE STACKS',both,[340,430,310],[0,0,123]),('44 DS10 front bearing and cap interfaces',[r['parts'][x]for x in('bearing-housing','inboard-housing-cap','bearing-reference-1')]+[retained[378]],[160,230,210],[12,100,119]),('45 DS10 low service joints',[r['parts'][x]for x in('candidate-frame','bearing-housing','positive-rail','negative-rail')],[220,280,180],[0,105,68]),('46 DS10 UNPOWERED ONE DRIVE FIT',one,[310,380,290],[15,65,123]),('47 DS10 FULL39 FIT REFERENCES',all_fit,[340,430,310],[0,0,123])]:c.call('upsert_named_view',{'name':name,'visible_body_ids':vis,'camera':{'position':pos,'target':target,'up':[0,0,1]}})
   native=json.loads(c.call('cad_project_model',{})['value']);selected=set(one);c.call('project_set_visibility',{'hidden_body_ids':sorted(set(a.metrics())-selected),'hidden_sketch_names':[s['name']for s in native['sketches']],'hidden_datum_plane_ids':[s['datum_id']for s in native['datum_planes']]})
   c.call('cad_set_document_name',{'name':'Roller-300 DS10 unpowered fit prototype - RECEIVING HOLD'})
   payload=c.call('cad_project_model',{})['value'];final=json.loads(payload);need(final['views'][:len(model['views'])]==model['views'],'Inherited named views changed');need(final['document']['history']['features'][:len(model['document']['history']['features'])]==model['document']['history']['features'],'Inherited history changed');need(c.call('cad_compare_solids',{})['error_count']==0,'Native errors')
   data=io.BytesIO()
   with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED)as z:z.writestr('manifest.json',json.dumps({'application':'Limo CAD','container_version':1,'format':'limo-cad-project','model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));z.writestr('model.json',payload)
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data.getvalue())+32768<STUDY_BUDGET,'Study cap');DEST.write_bytes(data.getvalue());r.update(run_complete=True,native_project=bind(DEST),native_feature_count=len(final['document']['history']['features']),native_error_count=0,named_views_preserved=len(model['views']),new_named_views=5,total_named_views=len(final['views']),retained_source_count=39,status='NATIVE INTEGRATED DS10 SAVED; acceptance closure and receiving gates separately recorded')
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed during authoring')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
