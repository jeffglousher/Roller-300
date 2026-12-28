"""Inspect declared output fastener approach volumes."""
import json,zipfile,math
from copy import deepcopy
from verify_drive_stack_chassis_complete import *
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor,build,witness_bounds,native_payloads
from native_box_audit import NativeBoxAudit
from native_cad_client import find_base64
OUT=STUDY/'native-DS10-tool-access.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def main():
 need(not OUT.exists(),'Existing proof');ap=STUDY/'native-DS9-authoring.json';author=json.loads(ap.read_text());author['native_project']={**author['native_project'],'path':'work/native-verifier-cache/DS9-source-cb80534b.limo'};payloads=native_payloads(author);base_path=STUDY/'native-DS9-hardware.r3.json';base=json.loads(base_path.read_text());need(base['run_complete']and base['all_declared_pairs_clear'],'Hardware baseline incomplete');boxes={x['role']:x['record']['native_enclosures'][0]['box']for x in base['targets']};boxes.update(base['retained_source_box_transfer']['boxes']);retained=list(base['retained_source_box_transfer']['boxes'])
 with zipfile.ZipFile(CACHE)as z:
  manifest=json.loads(z.read('manifest.json'))
  for row in manifest['exports']:payloads[row['role']]=z.read(row['member']);need(digest(payloads[row['role']])==row['sha256'],'Source payload differs')
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(ap),bind(ROOT/author['native_project']['path']),bind(base_path),bind(CACHE),bind(__file__)],'pairs':[],'contexts':[],'witnesses':[],'method':'Full straight tool-shaft approach volumes, both actual-frame sides and39 retained references. Cap work is on the withdrawn bench cartridge; rear cap work additionally removes wheel/hub/pulley. Installed wheel/tread/central screws and underside mounts have direct approaches. Source superset parts conservatively cover DS10 material-removal revisions. These are shaft approaches up to the screw head, not complete handle/hand qualification.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   definitions=[]
   def tool(name,axis,lo,hi,d,x,z,stage='installed'):
    definitions.append({'name':name,'kind':'screw','axis':axis,'interval_mm':[lo,hi],'diameter_mm':d,'x_mm':x,'second_center_mm':z,'mode':stage})
   for i in range(6):
    angle=i*math.pi/3;tool('wheel M4 driver'+str(i),'Y',147.5,190,3.2,37*math.cos(angle),123-37*math.sin(angle));tool('tread M3 driver'+str(i),'Y',148.15,190,2.6,115*math.cos(angle),123-115*math.sin(angle))
   tool('central M6 driver','Y',148.9,190,5,0,123)
   for i,(xx,yy)in enumerate([(-19,57.5),(19,57.5),(-19,92.5),(19,92.5)]):tool('underside mount M4 driver'+str(i),'Z',10,38.4,3.8,xx,yy)
   for angle in [60,180,300]:
    xx=28.2*math.cos(math.radians(angle));zz=123-28.2*math.sin(math.radians(angle));tool('front cap M3 driver'+str(angle),'Y',60,90.45,2.6,xx,zz,'bench');tool('rear cap M3 driver'+str(angle),'Y',131.85,175,2.6,xx,zz,'bench hub removed')
   need(len(definitions)==23,'Tool scope changed')
   for row in definitions:
    c.call('cad_new_project',{});builder=ExactWitnessAuthor(c);builder.ids={b['id']for b in builder.bodies()};body=build(builder,row);metric=next(b for b in builder.bodies()if b['id']==body);expected=witness_bounds(row);need(all(abs(metric[k][j]-expected[i][j])<.035 for i,k in enumerate(('bbox_min','bbox_max'))for j in range(3)),'Actual witness differs');prefix=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);a.metrics();need(not a.boolean(body,body,'intersect','witness positive')['empty_native_topology'],'Positive failed');a.certify_box(body,metric);final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(prefix,final,known,local['actual_filled_box_receipts']);box=local['native_enclosures'][0]['box'];need(local['native_enclosures'][0]['enclosure_certified'],'Witness enclosure failed');_,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}));wi=len(r['witnesses']);r['witnesses'].append({'definition':row,'actual_metrics':metric,'expected_bbox':expected,'enclosure_context':local,'construction_prefix_sha256':digest(canonical_json(prefix))})
    for side,role in [('left',k)for k in payloads]+[('right','candidate-frame')]+[('right',k)for k in retained]:
     wb=deepcopy(box)
     bench=row['mode'].startswith('bench')and(role=='candidate-frame'or role in retained)
     excluded=row['mode']=='bench hub removed'and role in ('wheel-core','tread','tread-ring','rotating-hub','wheel-pulley')
     if excluded:
      r.setdefault('stage_exclusions',[]).append({'witness_index':wi,'side':side,'target':role,'reason':'Wheel and inner rotating stack removed before rear-cap bench service'});continue
     if bench:wb={'min':[wb['min'][0],wb['min'][1]+80,wb['min'][2]],'max':[wb['max'][0],wb['max'][1]+80,wb['max'][2]]}
     if side=='right':wb={'min':[-wb['max'][0],-wb['max'][1],wb['min'][2]],'max':[-wb['min'][0],-wb['min'][1],wb['max'][2]]}
     cert=box_certificate(wb,boxes[role]);pair={'witness_index':wi,'side':side,'target':role,'qualified':False}
     if cert['margin_qualified']:pair.update(method='CERTIFIED_ENCLOSURE_GAP',lower_bound_mm=cert['distance_lower_bound_mm'],qualified=True)
     else:
      c.call('cad_new_project',{});native={'native_boolean_ledger':[]};audit=Audit(c,native);audit.metrics();w=audit.import_step(row['name'],payload,{'path':'memory/witness.step','sha256':digest(payload)});target=audit.import_step(role,payloads[role],{'path':'memory/target.step','sha256':digest(payloads[role])})
      if bench:c.call('solid_move_copy',{'body_ids':[w],**IDENTITY,'translation':{'x':0,'y':80,'z':0},'copy':False});audit.metrics()
      if side=='right':w=audit.copy(w,mirror=True)
      result=audit.boolean(w,target,'intersect',row['name']+side+role);pair.update(method='LITERAL_NATIVE_COMMON',qualified=result['empty_native_topology'],context_index=len(r['contexts']));r['contexts'].append({'label':row['name']+side+role,'native_boolean_ledger':native['native_boolean_ledger'],'payload_sha256s':[digest(payload),digest(payloads[role])]})
     r['pairs'].append(pair)
    save_or_diagnose(r,OUT)
  need(len(r['pairs'])+len(r.get('stage_exclusions',[]))==23*93 and all(x['qualified']for x in r['pairs']),'Tool access finding');r.update(run_complete=True,status='TWENTY THREE OUTPUT TOOL APPROACHES CLEAR; TWO JOINT DRIVER APPROACHES REUSE ORIGINAL HARDWARE PROOF',physical_tool_handle_and_hand_access_qualified=False)
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
