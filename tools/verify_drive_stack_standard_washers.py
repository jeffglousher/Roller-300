"""Close the joint stack for commercially standard0.8mm M4 flat washers."""
import json,zipfile
from copy import deepcopy
from verify_drive_stack_chassis_complete import *
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor,build,witness_bounds,native_payloads
from native_box_audit import NativeBoxAudit
from native_cad_client import find_base64
OUT=STUDY/'native-DS10-standard-joint-washers.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def main():
 need(not OUT.exists(),'Existing proof');ap=STUDY/'native-DS9-authoring.json';author=json.loads(ap.read_text());author['native_project']={**author['native_project'],'path':'work/native-verifier-cache/DS9-source-cb80534b.limo'};payloads=native_payloads(author);base_path=STUDY/'native-DS9-hardware.r3.json';base=json.loads(base_path.read_text());need(base['run_complete']and base['all_declared_pairs_clear'],'Hardware baseline incomplete');boxes={x['role']:x['record']['native_enclosures'][0]['box']for x in base['targets']};boxes.update(base['retained_source_box_transfer']['boxes']);retained=list(base['retained_source_box_transfer']['boxes'])
 with zipfile.ZipFile(CACHE)as z:
  manifest=json.loads(z.read('manifest.json'))
  for row in manifest['exports']:payloads[row['role']]=z.read(row['member']);need(digest(payloads[row['role']])==row['sha256'],'Source payload differs')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(ap),bind(ROOT/author['native_project']['path']),bind(base_path),bind(CACHE),bind(__file__)],'pairs':[],'contexts':[],'witnesses':[],'selected_washer':{'catalogue_reference':'pgb000125B0000403 DIN125A M4 A4','source':'https://www.pgb-europe.com/en-gb/9781','nominal_ID_OD_t_mm':[4.3,9,.8],'receiving_thickness_window_mm':[.7,.9],'window_is_inspection_requirement_not_supplier_tolerance':True,'quantity_per_drive':4},'thread_stack':{'M4x18_inspection_length_mm':[17.4,18.6],'printed_fin_each_inspection_mm':[3.8,4.2],'two_washer_max_total_mm':1.8,'nyloc_max_height_mm':5,'minimum_thread_projection_mm':2.2,'nominal_projection_mm':3.4},'method':'Native full screw and nut envelopes expanded for standard0.8mm washers. Old washer envelopes already contain new washers. Both actual-frame sides and all39 retained references checked; same native mirror transfers internal module relations. DS10 housing/caps are independently proved material subsets of these conservatively reused DS9 targets.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   for sign in [1,-1]:
    x=24*sign
    for kind in ['screw','rotated-hex']:
     row={'name':'standard washer joint '+str(sign)+' '+kind,'kind':kind,'axis':'Y','interval_mm':[95.6,114.4]if kind=='screw'else[99.6,104.8],'diameter_mm':4,'AF_mm':7,'x_mm':x,'second_center_mm':68,'mode':'seated'}
     if kind=='screw':row['head']={'diameter_mm':7.6,'interval_mm':[114.2,116.6]}
     c.call('cad_new_project',{});builder=ExactWitnessAuthor(c);builder.ids={b['id']for b in builder.bodies()};body=build(builder,row);metric=next(b for b in builder.bodies()if b['id']==body);expected=witness_bounds(row);need(all(abs(metric[k][j]-expected[i][j])<.035 for i,k in enumerate(('bbox_min','bbox_max'))for j in range(3)),'Actual witness differs');prefix=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);a.metrics();need(not a.boolean(body,body,'intersect','witness positive')['empty_native_topology'],'Positive failed');a.certify_box(body,metric);final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(prefix,final,known,local['actual_filled_box_receipts']);box=local['native_enclosures'][0]['box'];need(local['native_enclosures'][0]['enclosure_certified'],'Witness enclosure failed');_,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}));wi=len(r['witnesses']);r['witnesses'].append({'definition':row,'actual_metrics':metric,'expected_bbox':expected,'enclosure_context':local,'construction_prefix_sha256':digest(canonical_json(prefix))})
     for side,role in [('left',k)for k in payloads]+[('right','candidate-frame')]+[('right',k)for k in retained]:
      wb=deepcopy(box)
      if side=='right':wb={'min':[-wb['max'][0],-wb['max'][1],wb['min'][2]],'max':[-wb['min'][0],-wb['min'][1],wb['max'][2]]}
      cert=box_certificate(wb,boxes[role]);pair={'witness_index':wi,'side':side,'target':role,'qualified':False}
      if cert['margin_qualified']:pair.update(method='CERTIFIED_ENCLOSURE_GAP',lower_bound_mm=cert['distance_lower_bound_mm'],qualified=True)
      else:
       c.call('cad_new_project',{});native={'native_boolean_ledger':[]};audit=Audit(c,native);audit.metrics();w=audit.import_step(row['name'],payload,{'path':'memory/witness.step','sha256':digest(payload)});target=audit.import_step(role,payloads[role],{'path':'memory/target.step','sha256':digest(payloads[role])})
       if side=='right':w=audit.copy(w,mirror=True)
       result=audit.boolean(w,target,'intersect',row['name']+side+role);pair.update(method='LITERAL_NATIVE_COMMON',qualified=result['empty_native_topology'],context_index=len(r['contexts']));r['contexts'].append({'label':row['name']+side+role,'native_boolean_ledger':native['native_boolean_ledger'],'payload_sha256s':[digest(payload),digest(payloads[role])]})
      r['pairs'].append(pair)
     save_or_diagnose(r,OUT)
   need(len(r['pairs'])==4*93 and all(x['qualified']for x in r['pairs']),'Standard washer stack finding');r.update(run_complete=True,status='STANDARD0.8mm M4 WASHER STACK NATIVE FIT CLOSED',minimum_thread_projection_verified_arithmetic_mm=17.4-8.4-1.8-5)
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
