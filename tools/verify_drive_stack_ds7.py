"""Fresh DS7/S31 screen through native export/import, with per-source positive controls."""
import io,json,zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from native_cad_project_client import NativeProjectClient
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
OUT=STUDY/'native-DS7-chassis-complete.json'
RUNTIME='95eed7b23fe6651b687168d1f3d592763020e74d3a9efb0ed657f374956f65f2'
def validate_selection(parts):
 need(set(parts)==set(ROLES)|{'positive-rail','negative-rail','candidate-frame'},'Incomplete or extra DS7 role roster')
 need(len(set(parts.values()))==len(parts),'Duplicate DS7 selected bodies')
 return tuple(x for x in parts if x!='candidate-frame')

def main():
 need(not OUT.exists(),'Existing report')
 author_path=STUDY/'native-DS7-authoring.json';author=json.loads(author_path.read_text(encoding='utf-8'));need(author['run_complete'],'Incomplete authoring')
 source=bound_path(author['native_project']);canonical=ROOT/'Roller-300.nbcad'
 need(sha(DEFAULT_EXECUTABLE)==RUNTIME and sha(canonical)==SOURCE_SHA,'Runtime/source differs')
 roles=validate_selection(author['parts'])
 moving=set(json.loads((ROOT/'parameters.json').read_text(encoding='utf-8'))['assembly_parts']['input moving bodies L']+json.loads((ROOT/'parameters.json').read_text(encoding='utf-8'))['assembly_parts']['input moving bodies R'])
 donor=json.loads(DONOR.read_text(encoding='utf-8'));need(sha(DONOR)==DONOR_SHA,'Donor changed')
 r={'revision':'DS7','run_complete':False,'status':'IN PROGRESS / no completed clearance claim','physical_release':'HOLD','inputs':[bind(author_path),bind(source),bind(canonical),bind(DONOR),bind(ROOT/'parameters.json'),bind(ROOT/'tools/native_cad_project_client.py'),bind(__file__)],'native_runtime_sha256':RUNTIME,'native_boolean_ledger':[],'native_enclosures':[],'nominal_pairs':[],'input_travel_pairs':[],'source_positive_controls':[],'generated_export_receipts':[],'method':'Fresh source native replay/export, then import into empty owned document. No reuse of prior process IDs. Exact native enclosure differences; otherwise unconditional Common plus bounded valid witness distances. Every imported source passes identity Common control.','not_qualified':['Physical fit/strength/noise/child-use','Continuous wheel rotation','Flexible belt manipulation']}
 def save():save_or_diagnose(r,OUT)
 save()
 try:
  with BoundedNativeClient(timeout_seconds=300,max_duration_seconds=10800) as c:
   generated={};changed={'wheel-core','tread','tread-ring','bearing-housing','positive-rail','negative-rail'};package=io.BytesIO()
   with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as archive:
    selected,raw=project(source);r['candidate_replay']=replay(c,selected,json.dumps(selected,separators=(',',':')),'DS7')
    for role,body in author['parts'].items():
     _,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}));generated[role]=payload
     r['generated_export_receipts'].append({'role':role,'source_body_id':body,'sha256':digest(payload),'bytes':len(payload),'origin':'native DS7 export; retained in memory until exact native import'})
     if role in changed:
      archive.writestr('DS7-'+role+'.step',payload)
      _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[body],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}))
      review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Not one closed changed part:'+role)
      binary,_=compact_native_stl(stl);archive.writestr('DS7-'+role+'.stl',binary);r.setdefault('changed_mesh_reviews',{})[role]=review
     print('DS7 exported '+role,flush=True)
    original,raw=project(canonical)
    with NativeProjectClient(canonical,timeout_seconds=300)as source_client:
     r['canonical_replay']=source_client.wait_for_project(expected_features=len(original['document']['history']['features']))
     scene=Audit(source_client,r).metrics();need(len(scene)==75,'Canonical active body count')
     baseline=occurrences(source_client,set(scene));retained=[x for x in baseline if x['body_id']in ROSTER]
     need(retained==donor['retained_source_occurrences'],'Retained39 source poses differ');r['retained_source_occurrences']=retained
     for row in retained:
      body=row['body_id'];_,payload=find_base64(source_client.call('solid_export_step',{'body_ids':[body]}));generated['retained:'+str(body)]=payload
      r['generated_export_receipts'].append({'role':'retained:'+str(body),'source_body_id':body,'sha256':digest(payload),'bytes':len(payload),'origin':'fresh canonical native file-loader export, memory only'})
      need(sum(map(len,generated.values()))<128*1024*1024,'In-memory native export ceiling128MiB')
      print('S31 retained export '+str(body),flush=True)
    r['in_memory_generated_bytes']=sum(map(len,generated.values()))
   archive_path=STUDY/'native/DS7-changed-parts-native.zip';need(not archive_path.exists(),'Existing export archive')
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(package.getvalue())+BUDGET<=STUDY_BUDGET,'Study cap before export archive')
   archive_path.write_bytes(package.getvalue());r['usable_changed_native_exports']=bind(archive_path);save()
   c.call('cad_new_project',{});empty=json.loads(c.call('cad_project_model',{})['value']);a=Audit(c,r);a.metrics()
   ids={}
   for role,payload in generated.items():
    ref={'path':'generated-native-exports/'+role.replace(':','-')+'.step','sha256':digest(payload),'bytes':len(payload),'storage':'memory; native payload hash checked against imported history'}
    body=a.import_step(role,payload,ref);ids[role]=body
    control=a.boolean(body,body,'intersect','positive:'+role);need(not control['empty_native_topology'],'Positive source control failed:'+role)
    r['source_positive_controls'].append({'role':role,'body_id':body,'ledger_id':control['id'],'pass':True})
   del generated
   frame=ids['candidate-frame'];module={'left':{k:ids[k]for k in roles},'right':{}}
   for role in roles:
    right=a.copy(ids[role],mirror=True);module['right'][role]=right;a.mirrors.append({'role':role,'left_body_id':ids[role],'right_body_id':right})
   actual=set(module['left'].values())|set(module['right'].values())|{frame}|{ids['retained:'+str(x)]for x in ROSTER}
   occ={x['body_id']:x for x in occurrences(c,actual)};source_occ=list(occ.values());boxes=a.metrics()
   r['actual_role_ids']=module;r['actual_frame_id']=frame;r['actual_retained_ids']={str(x):ids['retained:'+str(x)]for x in ROSTER}
   for body in sorted(actual):a.certify_box(body,boxes[body])
   far=a.primitive('DS7 negative control',[2000,2000,2000],[1,1,1]);negative=a.boolean(far,frame,'intersect','negative:far');need(negative['empty_native_topology'],'Negative control failed')
   pairs=[]
   for side in ('left','right'):
    for role in roles:
     first=occ[module[side][role]]
     pairs.extend((side+':'+role+':retained:'+str(old),first,occ[ids['retained:'+str(old)]],False,old)for old in ROSTER)
     pairs.append((side+':'+role+':candidate-frame',first,occ[frame],role.endswith('-rail'),None))
   pairs.extend(('candidate-frame:retained:'+str(old),occ[frame],occ[ids['retained:'+str(old)]],False,old)for old in ROSTER)
   for i,role in enumerate(roles):
    for other in roles[i+1:]:
     allowed=frozenset((role,other))in INTENDED_MODULE_CONTACTS or('bearing-housing'in(role,other)and any(x.endswith('-rail')for x in(role,other)))
     pairs.append(('module:left:'+role+':'+other,occ[module['left'][role]],occ[module['left'][other]],allowed,None))
   pairs.extend(('opposite:'+left+':'+right,occ[module['left'][left]],occ[module['right'][right]],False,None)for left in roles for right in roles)
   expected=2*len(roles)*39+2*len(roles)+39+len(roles)*(len(roles)-1)//2+len(roles)**2
   need(len(pairs)==expected,'Scope count');r['expected_nominal_pairs']=expected;r['expected_travel_pairs']=(2*len(roles)+1)*len(moving)
   for i,(label,first,second,contact,old)in enumerate(pairs):
    row=a.pair(first,second,label,boxes,allow_contact=contact);r['nominal_pairs'].append(row)
    if old in moving:r['input_travel_pairs'].append(a.travel(first,second,row,boxes,[-2,1]))
    if i%32==0:print('DS7 pairs '+str(i+1)+'/'+str(expected),flush=True);save()
   need(occurrences(c,actual)==source_occ,'Final source poses not restored')
   final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(empty,final,known,r['actual_filled_box_receipts'])
   for key in GEOMETRY:
    if key not in('sketches','extrudes','datum_planes','body_features'):need(final[key]==empty[key],'Unaccounted native table:'+key)
   r['final_native_history']={'exact_suffix_accounting':True,'feature_count':len(final['document']['history']['features']),'history_sha256':digest(canonical_json(final['document']['history']['features'])),'input_poses_restored':True}
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Bound source changed')
  need(sha(DEFAULT_EXECUTABLE)==RUNTIME,'Runtime changed')
  need(len(r['nominal_pairs'])==r['expected_nominal_pairs'] and len(r['input_travel_pairs'])==r['expected_travel_pairs'],'Incomplete scope')
  r.update(run_complete=True,status='SCREEN COMPLETE; findings retained / physical HOLD',source_files_unchanged=True,owned_helper_closed=True,nominal_findings=[x['label']for x in r['nominal_pairs']if not x['nominal_margin_or_allowed_contact_pass']],unqualified_travel=[x['nominal_pair_label']for x in r['input_travel_pairs']if not x['qualified']]);save()
 except BaseException as e:
  r.update(run_complete=False,status='FAILED/INCOMPLETE',failure={'type':type(e).__name__,'message':str(e)[:1600]})
  if not isinstance(e,ReportBudgetError):save()
  raise
if __name__=='__main__':main()
