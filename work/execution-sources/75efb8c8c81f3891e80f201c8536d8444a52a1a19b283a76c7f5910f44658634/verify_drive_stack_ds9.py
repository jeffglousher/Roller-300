"""Bounded native contexts for complete DS9/S31 scope; per-context IDs never escape their receipt."""
import io,json,zipfile,time,re
from native_stl_payload import compare
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from native_box_audit import NativeBoxAudit
from native_cad_project_client import NativeProjectClient
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from verify_drive_stack_ds6 import validate_selection
OUT=STUDY/'native-DS9-chassis-complete.r2.json'
RUNTIME='95eed7b23fe6651b687168d1f3d592763020e74d3a9efb0ed657f374956f65f2'
CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def validate_pair_history(document,mirrors,booleans):
 from collections import Counter
 features=document.get('features',[]);expected=Counter({'import_step':2,'move_copy':mirrors+booleans,'combine':booleans});expected=+expected
 need(Counter(f['kind']for f in features)==expected and len({f['id']for f in features})==len(features)
      and document.get('rollback_index')==len(features)
      and all(f['status']['state']=='ok'and f['suppressed']is False for f in features),'Unaccounted pair-context history')
 return {'feature_count':len(features),'ordered_history_sha256':digest(canonical_json(features))}

def compact_valid_witness(check,keys,offset=0):
 if check.get('valid')is not True:return check
 return {'valid':True,'surface_membership_proved':False,'point_distance_residual_mm':check.get('point_distance_residual_mm'),'source_enclosure_keys':keys,'second_translation_X_mm':offset,'policy':'Raw native pair retained; exact source enclosures and unchanged numerical guards qualify plausibility only.'}

def step_geometry_payload(data):
 blocks=re.findall(br'DATA;(.*?)ENDSEC;',data,re.S)
 need(len(blocks)==1,'Expected one STEP DATA section')
 schema=re.search(br'FILE_SCHEMA\s*\([^;]+;',data)
 need(schema is not None,'STEP schema absent')
 return schema.group(0)+blocks[0]

def main():
 need(not OUT.exists(),'Existing report')
 author_path=STUDY/'native-DS9-authoring.json';author=json.loads(author_path.read_text(encoding='utf-8'));need(author['run_complete'],'Authoring incomplete');roles=validate_selection(author['parts']);source=bound_path(author['native_project']);canonical=ROOT/'Roller-300.nbcad'
 need(sha(DEFAULT_EXECUTABLE)==RUNTIME and sha(canonical)==SOURCE_SHA and sha(DONOR)==DONOR_SHA,'Runtime/source changed')
 donor=json.loads(DONOR.read_text(encoding='utf-8'));params_path=ROOT/'parameters.json';params=json.loads(params_path.read_text(encoding='utf-8'))['assembly_parts'];moving=set(params['input moving bodies L']+params['input moving bodies R'])
 r={'revision':'DS9','run_complete':False,'physical_release':'HOLD','status':'IN PROGRESS','inputs':[bind(author_path),bind(source),bind(canonical),bind(DONOR),bind(params_path),bind(__file__),bind(ROOT/'tools/native_cad_project_client.py'),bind(ROOT/'tools/native_box_audit.py'),bind(ROOT/'tools/verify_drive_stack_chassis_complete.py'),bind(ROOT/'tools/native_cad_client.py')],'native_runtime_sha256':RUNTIME,'source_contexts':[],'pair_contexts':[],'nominal_pairs':[],'input_travel_pairs':[],'generated_export_receipts':[],'expected_nominal_pairs':1326,'expected_travel_pairs':756,'method':'Fresh native exports; one small owned native document per source enclosure or queried pair. Every reused body ID is explicitly scoped to its context index and payload/transform binding. Independent unconditional Common remains mandatory unless exact source-containing boxes prove separation. Invalid distances never certify contact or continuous motion. Full source enclosure contexts include exact history suffix accounting; paired contexts allow only enumerated imports, mirrors, scratch copies and Common.'}
 def save():save_or_diagnose(r,OUT)
 save()
 try:
  generated={};changed={'wheel-core','tread','tread-ring','bearing-housing','positive-rail','negative-rail'};new_exports={'bearing-housing','positive-rail','negative-rail'};package=io.BytesIO()
  selected,raw=project(source)
  with NativeProjectClient(source,timeout_seconds=300)as c,zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as archive:
   r['candidate_replay']=c.wait_for_project(expected_features=author['native_feature_count']);need(c.call('cad_compare_solids',{})['error_count']==0,'Candidate native errors')
   for role,body in author['parts'].items():
    _,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}));generated[role]=payload;r['generated_export_receipts'].append({'role':role,'source_body_id':body,'sha256':digest(payload),'bytes':len(payload)})
    if role in changed:
     _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[body],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Not one closed changed part:'+role);r.setdefault('changed_mesh_reviews',{})[role]=review
     if role in {'wheel-core','tread','tread-ring'}:
      with zipfile.ZipFile(STUDY/'native/DS7-changed-parts-native.zip')as inherited:
       equality=compare(inherited.read('DS7-'+role+'.stl'),stl);need(equality['ordered_float32_vertices_match'],'Inherited mesh differs:'+role);need(step_geometry_payload(inherited.read('DS7-'+role+'.step'))==step_geometry_payload(payload),'Inherited STEP differs:'+role);r.setdefault('inherited_export_geometry_equal',{})[role]=True
     if role in new_exports:
      binary,_=compact_native_stl(stl);archive.writestr('DS9-'+role+'.step',payload);archive.writestr('DS9-'+role+'.stl',binary)
    print('DS9 source export '+role,flush=True)
  archive_path=STUDY/'native/DS9-support-native-exports.zip';need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+(0 if archive_path.exists()else len(package.getvalue()))+BUDGET<STUDY_BUDGET,'Study cap');
  if archive_path.exists():
   with zipfile.ZipFile(archive_path)as existing,zipfile.ZipFile(package)as current:
    need(set(existing.namelist())==set(current.namelist()),'Export package roster differs')
    for role in new_exports:
     need(step_geometry_payload(existing.read('DS9-'+role+'.step'))==step_geometry_payload(current.read('DS9-'+role+'.step')),'Support STEP geometry differs:'+role)
     need(compare(existing.read('DS9-'+role+'.stl'),current.read('DS9-'+role+'.stl'))['ordered_float32_vertices_match'],'Support mesh differs:'+role)
    r['existing_support_export_geometry_equal']=True
   r['usable_support_exports']=bind(archive_path)
  else:archive_path.write_bytes(package.getvalue());r['usable_support_exports']=bind(archive_path)
  inherited=STUDY/'native/DS7-changed-parts-native.zip';r['unchanged_wheel_tread_ring_exports']=bind(inherited);r['inputs'].append(bind(inherited));save()
  if CACHE.exists():
   with zipfile.ZipFile(CACHE)as z:
    manifest=json.loads(z.read('manifest.json'));need(manifest['source_sha256']==SOURCE_SHA and manifest['runtime_sha256']==RUNTIME,'Cache provenance differs')
    need(manifest['retained_source_occurrences']==donor['retained_source_occurrences'],'Cache roster differs')
    for row in manifest['exports']:
     payload=z.read(row['member']);need(digest(payload)==row['sha256'],'Cache content differs');generated[row['role']]=payload
   r['canonical_replay']={'reused_unchanged_source_certificate':manifest['native_replay'],'cache':bind(CACHE)}
  else:
   CACHE.parent.mkdir(parents=True,exist_ok=True);manifest={'owner':'Roller resume539d3482','source_sha256':SOURCE_SHA,'runtime_sha256':RUNTIME,'output_budget_bytes':32*1024*1024,'release_condition':'Transient native export cache, release after selected verification settles and no consumers; source and final reports preserved separately.','exports':[]}
   with NativeProjectClient(canonical,timeout_seconds=300)as c:
    manifest['native_replay']=c.wait_for_project(expected_features=2818);scene=Audit(c,{'native_boolean_ledger':[]}).metrics();need(len(scene)==75,'S31 active count');retained=[x for x in occurrences(c,set(scene))if x['body_id']in ROSTER];need(retained==donor['retained_source_occurrences'],'Fresh39 roster differs');manifest['retained_source_occurrences']=retained
    for row in retained:
     body=row['body_id'];_,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}));key='retained:'+str(body);generated[key]=payload;manifest['exports'].append({'role':key,'member':str(body)+'.step','sha256':digest(payload),'bytes':len(payload)});print('S31 retained '+str(body),flush=True)
   cache_data=io.BytesIO()
   with zipfile.ZipFile(cache_data,'w',zipfile.ZIP_DEFLATED)as z:
    for row in manifest['exports']:z.writestr(row['member'],generated[row['role']])
    z.writestr('manifest.json',json.dumps(manifest))
   need(len(cache_data.getvalue())<=32*1024*1024,'Transient cache cap');CACHE.write_bytes(cache_data.getvalue());r['canonical_replay']={'native_file_replay':manifest['native_replay'],'cache':bind(CACHE)}
  r['inputs'].append(bind(CACHE));need(sum(map(len,generated.values()))<128*1024*1024,'Generated in-memory cap');r['generated_bytes']=sum(map(len,generated.values()));save()
  specs={};boxes={};source_receipts={}
  for old in ROSTER:specs['retained:'+str(old)]=(generated['retained:'+str(old)],False)
  specs['frame']=(generated['candidate-frame'],False)
  for side in('left','right'):
   for role in roles:specs[side+':'+role]=(generated[role],side=='right')
  with BoundedNativeClient(timeout_seconds=300,max_duration_seconds=10800)as c:
   counter=0
   def context(keys):
    nonlocal counter
    counter+=1;c.call('cad_new_project',{});empty=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);a.metrics();bodies={}
    for key in keys:
     payload,mirror=specs[key];ref={'path':'memory/'+key.replace(':','-')+'.step','sha256':digest(payload),'bytes':len(payload),'storage':'transient native export cache or current candidate in-memory export'};left=a.import_step(key,payload,ref);body=left
     if mirror:
      body=a.copy(left,mirror=True);a.mirrors.append({'role':key,'left_body_id':left,'right_body_id':body})
     bodies[key]=body
    return counter,empty,local,a,bodies
   for key in specs:
    index,empty,local,a,bodies=context([key]);body=bodies[key];positive=a.boolean(body,body,'intersect','positive:'+key);need(not positive['empty_native_topology'],'Source positive failed:'+key);scene=a.metrics();a.certify_box(body,scene[body]);final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(empty,final,known,local['actual_filled_box_receipts']);enclosure=local['native_enclosures'][0]
    if enclosure['enclosure_certified']:boxes[key]=enclosure['box']
    receipt={'index':index,'key':key,'input_sha256':digest(specs[key][0]),'mirror':specs[key][1],'actual_body_id':body,'positive_control_pass':True,'enclosure':enclosure,'native_boolean_ledger':local['native_boolean_ledger'],'actual_filled_box_receipts':local['actual_filled_box_receipts'],'exact_history_accounted':True,'history_sha256':digest(canonical_json(final['document']['history']['features']))};r['source_contexts'].append(receipt);source_receipts[key]=index
    print('Source enclosure '+str(len(r['source_contexts']))+'/'+str(len(specs)),flush=True)
    if len(r['source_contexts'])%8==0:save()
   pairs=[]
   for side in('left','right'):
    for role in roles:
     key=side+':'+role;pairs.extend((key+':retained:'+str(old),key,'retained:'+str(old),False,old)for old in ROSTER);pairs.append((key+':frame',key,'frame',role.endswith('-rail'),None))
   pairs.extend(('frame:retained:'+str(old),'frame','retained:'+str(old),False,old)for old in ROSTER)
   for i,role in enumerate(roles):
    for other in roles[i+1:]:
     allowed=frozenset((role,other))in INTENDED_MODULE_CONTACTS or('bearing-housing'in(role,other)and any(x.endswith('-rail')for x in(role,other)))
     pairs.append(('module:left:'+role+':'+other,'left:'+role,'left:'+other,allowed,None))
   pairs.extend(('opposite:'+left+':'+right,'left:'+left,'right:'+right,False,None)for left in roles for right in roles)
   need(len(pairs)==1326,'Scope must not shrink')
   for i,(label,first_key,second_key,allow,old)in enumerate(pairs):
    cert=box_certificate(boxes[first_key],boxes[second_key])if first_key in boxes and second_key in boxes else None
    swept=box_certificate(boxes[first_key],translated_box(boxes[second_key],[-2,1]))if old in moving and cert else None
    if cert and cert['margin_qualified']and(old not in moving or swept['margin_qualified']):
     row={'label':label,'source_keys':[first_key,second_key],'enclosure_contexts':[source_receipts[first_key],source_receipts[second_key]],'method':'CERTIFIED_ENCLOSURE_GAP','distance_lower_bound_mm':cert['distance_lower_bound_mm'],'nominal_containment_closed':True,'nominal_margin_or_allowed_contact_pass':True};r['nominal_pairs'].append(row)
     if old in moving:r['input_travel_pairs'].append({'nominal_pair_label':label,'domain_X_mm':[-2,1],'method':'CERTIFIED_SWEPT_ENCLOSURE_GAP','distance_lower_bound_mm':swept['distance_lower_bound_mm'],'qualified':True})
    else:
     index,empty,local,a,bodies=context([first_key,second_key]);ids=set(bodies.values());occ={x['body_id']:x for x in occurrences(c,ids)};scene=a.metrics();a.boxes={bodies[k]:boxes[k]for k in bodies if k in boxes};first,second=occ[bodies[first_key]],occ[bodies[second_key]];row=a.pair(first,second,label,scene,allow_contact=allow);row['context_index']=index;row['source_keys']=[first_key,second_key]
     if 'boundary'in row:row['boundary']['spatial_witness_check']=compact_valid_witness(row['boundary']['spatial_witness_check'],row['source_keys'])
     r['nominal_pairs'].append(row)
     if old in moving:
      travel=a.travel(first,second,row,scene,[-2,1]);travel['context_index']=index
      for sample in travel.get('samples',[]):sample['spatial_witness_check']=compact_valid_witness(sample['spatial_witness_check'],[first_key,second_key],sample['X_mm'])
      r['input_travel_pairs'].append(travel)
     need(occurrences(c,ids)==list(occ.values()),'Pair poses not restored')
     history=validate_pair_history(c.call('cad_document',{}),sum(specs[k][1]for k in bodies),len(local['native_boolean_ledger']))
     r['pair_contexts'].append({'index':index,'source_keys':[first_key,second_key],'input_sha256s':[digest(specs[k][0])for k in(first_key,second_key)],'mirrored':[specs[k][1]for k in(first_key,second_key)],'actual_body_ids':[bodies[first_key],bodies[second_key]],'native_boolean_ledger':local['native_boolean_ledger'],'final_history':history,'poses_restored':True})
    if i%32==0:print('DS9 pairs '+str(i+1)+'/1326',flush=True);save()
   need(len(r['nominal_pairs'])==1326 and len(r['input_travel_pairs'])==756,'Incomplete matrix')
  need(all(sha(ROOT[x['path']])==x['sha256']for x in r['inputs']),'Bound source changed');need(sha(DEFAULT_EXECUTABLE)==RUNTIME,'Runtime changed')
  r.update(run_complete=True,status='SCREEN COMPLETE; findings retained; physical HOLD',source_files_unchanged=True,owned_helpers_closed=True,nominal_findings=[x['label']for x in r['nominal_pairs']if not x['nominal_margin_or_allowed_contact_pass']],unqualified_travel=[x['nominal_pair_label']for x in r['input_travel_pairs']if not x['qualified']]);save()
 except BaseException as e:
  r.update(run_complete=False,status='FAILED/INCOMPLETE',failure={'type':type(e).__name__,'message':str(e)[:1600]})
  if not isinstance(e,ReportBudgetError):save()
  raise
if __name__=='__main__':main()
