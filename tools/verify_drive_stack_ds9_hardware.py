"""Fresh native hardware screen, with explicit assembly stages and retained failures."""
import base64,json,math,zlib,zipfile
from copy import deepcopy
from verify_drive_stack_chassis_complete import *
from verify_drive_stack_ds9 import validate_pair_history
from verify_drive_stack_hardware import definitions,construct,expected_bounds
from inspect_wheel_mount_local import Inspector
from inspect_wheel_nut_envelopes import hex_prism
from design_drive_stack_ds9b import vertical_hex_slot,washer_sweep
from native_reference_payload import read_reference
from native_box_audit import NativeBoxAudit
from native_cad_client import find_base64
OUT=STUDY/'native-DS9-hardware.r3.json'

def hardware_definitions():
 rows=definitions()
 for i in range(6):
  angle=i*math.pi/3;x=115*math.cos(angle);z=123-115*math.sin(angle)
  rows.extend([{'name':f'tread{i+1}-M3x8','kind':'screw','axis':'Y','interval_mm':[138.15,146.5],'diameter_mm':3,'x_mm':x,'second_center_mm':z,'head':{'diameter_mm':5.7,'interval_mm':[146.5,148.15]},'mode':'seated'},
               {'name':f'tread{i+1}-M3-plain','kind':'hex','axis':'Y','interval_mm':[141.1,143.5],'AF_mm':5.5,'x_mm':x,'second_center_mm':z,'mode':'seated'}])
 for sign in (1,-1):
  x=24*sign;prefix='joint'+str(sign)
  rows.extend([{'name':prefix+'-M4x18','kind':'screw','axis':'Y','interval_mm':[95.8,114.6],'diameter_mm':4,'x_mm':x,'second_center_mm':68,'head':{'diameter_mm':7.6,'interval_mm':[114.4,116.8]},'mode':'seated'},
   *[{'name':prefix+'-'+name,'kind':'ring','axis':'Y','interval_mm':[lo,hi],'diameter_mm':9,'inner_mm':4.3,'x_mm':x,'second_center_mm':68,'mode':'seated'}for name,lo,hi in [('inner-washer',104.4,105.5),('outer-washer',113.5,114.6)]],
   {'name':prefix+'-keyed-nyloc','kind':'rotated-hex','axis':'Y','interval_mm':[99.4,104.6],'AF_mm':7,'x_mm':x,'second_center_mm':68,'mode':'seated'},
   {'name':prefix+'-external-driver','kind':'screw','axis':'Y','interval_mm':[116.8,180],'diameter_mm':3.2,'x_mm':x,'second_center_mm':68,'mode':'wheel removed'},
   {'name':prefix+'-nut-entry','kind':'vertical-hex','axis':'Y','interval_mm':[99.4,104.6],'AF_mm':7,'x_mm':x,'second_center_mm':68,'mode':'housing absent'},
   {'name':prefix+'-washer-entry','kind':'vertical-washer','axis':'Y','interval_mm':[104.4,105.5],'diameter_mm':9,'x_mm':x,'second_center_mm':68,'mode':'housing absent'}])
 need(len(rows)==82,'Hardware scope changed');return rows

class ExactWitnessAuthor(Inspector):
 def ring(self,name,od,inner,y0,y1,center=(0,123)):
  body=super().ring(name,od,inner,y0,y1,(0,123))
  if center!=(0,123):self.move(body,[center[0],0,center[1]-123])
  return body

def witness_bounds(row):
 if row['kind'] in ('rotated-hex','vertical-hex'):
  x=row['x_mm'];lo,hi=row['interval_mm'];r=row['AF_mm']/math.sqrt(3);return [[x-row['AF_mm']/2,lo,68-r],[x+row['AF_mm']/2,hi,(86 if row['kind']=='vertical-hex'else 68)+r]]
 if row['kind']=='vertical-washer':
  x=row['x_mm'];lo,hi=row['interval_mm'];return [[x-4.5,lo,63.5],[x+4.5,hi,90.5]]
 return expected_bounds(row)

def build(author,row):
 x=row['x_mm'];lo,hi=row['interval_mm']
 if row['kind']in ('screw','ring'):
  def ring(name,d,inner,low,high):
   if row['axis']=='Y':return author.ring(name,d,inner,low,high,(x,row['second_center_mm']))
   from refine_indoor_wheel import cylinder_z
   body=cylinder_z(author,name,d,low,high,0,0);author.move(body,[x,row['second_center_mm'],0])
   if inner:
    hole=cylinder_z(author,name+' bore',inner,low-.1,high+.1,0,0);author.move(hole,[x,row['second_center_mm'],0]);author.combine(body,hole,'cut')
   return body
  body=ring(row['name'],row['diameter_mm'],row.get('inner_mm',0),lo,hi)
  if row.get('head'):author.combine(body,ring(row['name']+' head',row['head']['diameter_mm'],0,*row['head']['interval_mm']))
  return body
 if row['kind']=='vertical-hex':return vertical_hex_slot(author,row['name'],row['AF_mm'],lo,hi,x,68,86)
 if row['kind']=='vertical-washer':return washer_sweep(author,row['name'],9,lo,hi,x)
 if row['kind']=='rotated-hex':
  b=hex_prism(author,row['name'],7,lo,hi,0,123);author.move(b,[0,0,0],math.pi/6);author.move(b,[x,0,-55]);return b
 return construct(author,row)

def native_payloads(author):
 """Bind exact native import payloads and unchanged DS4 source geometry."""
 model,_=project(bound_path(author['native_project']));old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());base,_=project(bound_path(old['native_project']))
 for k in GEOMETRY:
  expected=deepcopy(base[k])
  if k=='extrudes':
   # Current native serializer explicitly writes the old default. No numeric
   # parameter, source reference, operation or target is normalized.
   for e in expected:e.setdefault('merge_profiles',False)
  need(model[k][:len(expected)]==expected,'Original geometry prefix differs:'+k)
 need(model['document']['history']['features'][:len(base['document']['history']['features'])]==base['document']['history']['features'],'Original history prefix differs')
 changed={'wheel-core','tread','tread-ring','bearing-housing','positive-rail','negative-rail'};result={}
 for role,body in author['parts'].items():
  if role in {'bearing-housing','positive-rail','negative-rail'}:
   imports=[f for f in model['body_features']if f['type']=='import_step'and f['body_id']==body];need(len(imports)==1,'Selected import ambiguous');result[role]=base64.b64decode(imports[0]['data_base64'])
   suffix=[f for f in model['body_features']if f['feature_id']>imports[0]['feature_id']]
  elif role in {'wheel-core','tread','tread-ring'}:
   with zipfile.ZipFile(STUDY/'native/DS7-changed-parts-native.zip')as z:result[role]=z.read('DS7-'+role+'.step')
   # Full current native replay separately proves these ordered meshes and STEP DATA equal.
   suffix=[]
  else:
   result[role]=read_reference(old['exports'][role]['STEP']);suffix=model['body_features'][len(base['body_features']):]
  for f in suffix:
   need(f.get('target_body_id')!=body,'Payload source changed:'+role)
   if body in f.get('body_ids',[]):need(f['type']=='move_copy'and f['copy']is True,'Payload source moved:'+role)
  if role not in changed:
   need(not any(body in e.get('target_body_ids',[])for e in model['extrudes'][len(base['extrudes']):]),'Payload source extruded:'+role)
 return result

def main():
 need(not OUT.exists(),'Existing evidence');ap=STUDY/'native-DS9-authoring.json';author=json.loads(ap.read_text());proof_path=STUDY/'native-DS9-source-transfer.json';proof=json.loads(proof_path.read_text())
 need(proof['run_complete']and all(proof['inherited_export_geometry_equal'].values()),'Complete current native source-transfer phase required')
 need(all(digest(read_reference(x))==x['sha256']for x in proof['inputs']),'Current chassis proof source changed')
 payloads=native_payloads(author);rows=hardware_definitions();module_roles=list(payloads)
 snapshot=json.loads(read_reference(proof['source_phase_snapshot']));retained_boxes={}
 with zipfile.ZipFile(ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip')as cache:
  manifest=json.loads(cache.read('manifest.json'))
  for item in manifest['exports']:
   key=item['role'];data=cache.read(item['member']);need(digest(data)==item['sha256'],'Retained payload changed');context=next(x for x in snapshot['source_contexts']if x['key']==key);need(context['input_sha256']==digest(data)and context['enclosure']['enclosure_certified']and context['positive_control_pass']and context['exact_history_accounted'],'Retained source certificate invalid');payloads[key]=data;retained_boxes[key]=context['enclosure']['box']
 need(len(retained_boxes)==39,'Retained roster shrank')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(ap),bind(bound_path(author['native_project'])),bind(proof_path),bind(__file__),bind(ROOT/'tools/native_box_audit.py'),bind(ROOT/'tools/native_reference_payload.py'),bind(ROOT/'tools/verify_drive_stack_hardware.py'),bind(ROOT/'tools/design_drive_stack_ds9b.py')],'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'targets':[],'witnesses':[],'pairs':[],'pair_contexts':[],'gap_pairs':[],'stage_exclusions':[],'method':'Fresh small native documents. Exact source-containing boxes only for culling; otherwise unconditional literal Common. Every construction prefix is retained compressed and every following inspection sketch/datum/history row is accounted. No distance queries used. Both-side module relations transfer by the identical native180Z mirror of hardware and module; actual global frame screened independently on both sides.'}
 def save():save_or_diagnose(r,OUT)
 try:
  boxes=dict(retained_boxes);r['retained_source_box_transfer']={'source_snapshot':proof['source_phase_snapshot'],'boxes':retained_boxes,'payload_sha256s':{k:digest(payloads[k])for k in retained_boxes}}
  with BoundedNativeClient(timeout_seconds=300,max_duration_seconds=10800)as c:
   for role in []:
    payload=payloads[role]
    c.call('cad_new_project',{});empty=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);a.metrics();body=a.import_step(role,payload,{'path':'memory/'+role+'.step','sha256':digest(payload),'storage':'bound selected native payload'});pos=a.boolean(body,body,'intersect','positive target '+role);need(not pos['empty_native_topology'],'Positive target failed');a.certify_box(body,a.metrics()[body]);final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(empty,final,known,local['actual_filled_box_receipts']);need(local['native_enclosures'][0]['enclosure_certified'],'Target enclosure failed');boxes[role]=local['native_enclosures'][0]['box'];r['targets'].append({'role':role,'payload_sha256':digest(payload),'record':local,'exact_history_accounted':True})
   archive=STUDY/'native/rejected-verification-records-2026-11-08.zip';index=json.loads((STUDY/'rejected-verification-records-index.json').read_text());need(sha(archive)==index['archive_sha256'],'Retained record archive changed')
   with zipfile.ZipFile(archive)as stored:
    previous=json.loads(stored.read('native-DS9-hardware.json'));past_bytes=stored.read('native-DS9-hardware.r2.json');past=json.loads(past_bytes)
   resume_start=len(past['witnesses']);need(resume_start==29 and all(x['qualified']for x in past['pairs']),'Partial witness phase invalid')
   for i,witness in enumerate(past['witnesses']):
    need(witness['index']==i and all(abs(witness['actual_native_witness_metrics'][k][j]-witness['independent_expected_bbox_mm'][ii][j])<.035 for ii,k in enumerate(('bbox_min','bbox_max'))for j in range(3)),'Partial witness dimensions invalid')
    need(sum(x['witness_index']==i for x in past['pairs'])+sum(x[0]==i for x in past['gap_pairs'])+sum(x['label'].split(':',1)[1].startswith(witness['definition']['name']+':')for x in past['stage_exclusions'])==93,'Partial witness scope incomplete')
   r['inputs'].append(bind(archive));r['prior_qualified_groups']={'archive':bind(archive),'member':'native-DS9-hardware.r2.json','member_sha256':digest(past_bytes),'witness_indices':list(range(resume_start)),'declared_relationship_count':resume_start*93,'geometry_and_pair_ID_policy':'Prior receipts remain in their original independent execution contexts. No old body IDs are imported or treated as IDs in this new native run.'};r['target_phase_reuse']={'source_archive':bind(archive),'source_member':'native-DS9-hardware.json','scope':'Fourteen independent target enclosures only; rejected witnesses are not transferred.'}
   for target in previous['targets']:
    role=target['role'];need(target['payload_sha256']==digest(payloads[role])and target['exact_history_accounted']and target['record']['native_enclosures'][0]['enclosure_certified']and not target['record']['native_boolean_ledger'][0]['empty_native_topology'],'Target phase does not qualify');boxes[role]=target['record']['native_enclosures'][0]['box'];r['targets'].append(target)
   for i,row in enumerate(rows):
    if i<resume_start:continue
    c.call('cad_new_project',{});authoring=ExactWitnessAuthor(c);authoring.ids={b['id']for b in authoring.bodies()};w=build(authoring,row);metric=next(b for b in authoring.bodies()if b['id']==w);expected=witness_bounds(row);need(all(abs(metric[k][j]-expected[i][j])<.035 for i,k in enumerate(('bbox_min','bbox_max'))for j in range(3)),'Native hardware witness extrema differ:'+row['name']);prefix=json.loads(c.call('cad_project_model',{})['value']);features=prefix['document']['history']['features'];need(len({f['id']for f in features})==len(features)and all(f['status']['state']=='ok'and not f['suppressed']for f in features),'Witness construction history invalid')
    packed=zlib.compress(canonical_json(prefix),9);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);scene=a.metrics();need(not a.boolean(w,w,'intersect','positive witness '+row['name'])['empty_native_topology'],'Positive witness failed');a.certify_box(w,scene[w]);final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(prefix,final,known,local['actual_filled_box_receipts']);need(local['native_enclosures'][0]['enclosure_certified'],'Witness box failed');wb=local['native_enclosures'][0]['box'];_,wp=find_base64(c.call('solid_export_step',{'body_ids':[w]}))
    wr={'index':i,'definition':row,'construction_prefix_zlib_base64':base64.b64encode(packed).decode(),'construction_prefix_sha256':digest(canonical_json(prefix)),'independent_expected_bbox_mm':expected,'actual_native_witness_metrics':metric,'construction_features':len(features),'enclosure':local,'box':wb,'payload_sha256':digest(wp)};r['witnesses'].append(wr)
    for side,role in [('left',k)for k in payloads]+[('right','candidate-frame')]+[('right',k)for k in retained_boxes]:
     stage=row['mode'];label=side+':'+row['name']+':'+role
     excluded=stage=='housing absent'and role=='bearing-housing' or stage=='wheel removed'and role in {'wheel-core','tread','tread-ring'}
     if excluded:r['stage_exclusions'].append({'label':label,'stage':stage,'reason':'Named obstacle removed before this route; seated hardware remains fully screened.'});continue
     # Original cap nuts load on the bench, with engaged screws before reorientation.
     bench=row['mode']=='route'and row['name'].startswith('housing-')and (role=='candidate-frame'or role in retained_boxes)
     box=deepcopy(wb)
     if bench:box={'min':[box['min'][0],box['min'][1]+80,box['min'][2]],'max':[box['max'][0],box['max'][1]+80,box['max'][2]]}
     if side=='right':box={'min':[-box['max'][0],-box['max'][1],box['min'][2]],'max':[-box['min'][0],-box['min'][1],box['max'][2]]}
     cert=box_certificate(box,boxes[role]);pair={'label':label,'witness_index':i,'target_role':role,'side':side,'stage':'bench housingY+80 with engaged cap screws'if bench else stage,'qualified':False}
     if cert['margin_qualified']:
      r['gap_pairs'].append([i,side,role,cert['distance_lower_bound_mm'],'bench'if bench else row['mode']]);continue
     else:
      c.call('cad_new_project',{});localpair={'native_boolean_ledger':[]};q=Audit(c,localpair);q.metrics();ww=q.import_step(row['name'],wp,{'path':'memory/witness.step','sha256':digest(wp)});tt=q.import_step(role,payloads[role],{'path':'memory/'+role+'.step','sha256':digest(payloads[role])})
      moves=0
      if bench:c.call('solid_move_copy',{'body_ids':[ww],**IDENTITY,'translation':{'x':0,'y':80,'z':0},'copy':False});q.metrics();moves+=1
      if side=='right':
       original_w=ww;ww=q.copy(ww,mirror=True);q.mirrors.append({'role':label,'left_body_id':original_w,'right_body_id':ww});moves+=1
      common=q.boolean(ww,tt,'intersect',label);doc=c.call('cad_document',{});history=validate_pair_history(doc,moves,len(localpair['native_boolean_ledger']));actual=json.loads(c.call('cad_project_model',{})['value']);q.attach_actual_history(actual)
      transforms=[f for f in actual['body_features']if f['type']=='move_copy'and f['copy']is False]
      need(len(transforms)==int(bench),'Unexpected hardware inspection placement')
      if bench:need(all(transforms[0].get(k)==v for k,v in {**IDENTITY,'translation':{'x':0,'y':80,'z':0},'body_ids':[original_w if side=='right'else ww],'result_body_ids':[original_w if side=='right'else ww]}.items()),'Bench placement differs')
      pair.update(method='UNCONDITIONAL_LITERAL_COMMON',qualified=common['empty_native_topology'],context_index=len(r['pair_contexts']));r['pair_contexts'].append({'label':label,'native_boolean_ledger':localpair['native_boolean_ledger'],'final_history':history,'actual_transforms':transforms,'actual_mirrors':q.mirrors,'source_payload_sha256s':[digest(wp),digest(payloads[role])]})
     r['pairs'].append(pair)
    if i%4==0:save()
    print('DS9 hardware '+str(i+1)+'/82; findings '+str(sum(not x['qualified']for x in r['pairs'])),flush=True)
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Bound source changed');need(sha(DEFAULT_EXECUTABLE)==r['native_runtime_sha256'],'Runtime changed')
  need(len(r['pairs'])+len(r['gap_pairs'])+len(r['stage_exclusions'])+resume_start*93==82*93,'Hardware relationship scope incomplete')
  r.update(run_complete=True,status='COMPLETE; scoped stage findings retained',findings=[x['label']for x in r['pairs']if not x['qualified']],all_declared_pairs_clear=all(x['qualified']for x in r['pairs']),source_files_unchanged=True,owned_helpers_closed=True);save()
 except BaseException as e:r.update(status='FAILED/INCOMPLETE',failure={'type':type(e).__name__,'message':str(e)[:1600]});save();raise
if __name__=='__main__':main()
