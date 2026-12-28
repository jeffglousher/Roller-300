"""Both actual input-side bodies, temporarily at carrierX+1, against the complete conservative pulley withdrawal sweep."""
import json,zipfile
from verify_drive_stack_chassis_complete import *
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor
from native_reference_payload import read_reference
OUT=STUDY/'native-DS10-pulley-input-service.r2.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def main():
 need(not OUT.exists(),'Existing proof');params=json.loads((ROOT/'parameters.json').read_text())['assembly_parts'];ref=json.loads((STUDY/'native-DS4-export-handoff.json').read_text())['exports']['candidate-frame']['STEP'];r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(__file__),bind(CACHE),ref],'native_boolean_ledger':[],'checks':[],'service_carrier_position_X_mm':1.0,'method':'Complete filledD49.2 cylinder covers every pulley cross-section throughout inboard0..16mm. After releasing the belt/input-shaft retention, move the input carrier group to its verified globalX+1 adjustment stop. Actual global left and right input bodies and frame are tested independently; no presumed input symmetry. Belt freed and input24T pulley may be removed, but is conservatively included. Hub removed or separately cleared by shaped sweep proof.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as z:
   for side in('left','right'):
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();author=ExactWitnessAuthor(c);author.ids=set(a.ids);mask=author.ring(side+' complete pulley swept cylinder',49.2,0,*((49.25,94)if side=='left'else(-94,-49.25)));a.metrics();need(not a.boolean(mask,mask,'intersect','sweep positive')['empty_native_topology'],'Positive failed')
    for role in ['frame']+params['input moving bodies L'if side=='left'else'input moving bodies R']:
     payload=read_reference(ref)if role=='frame'else z.read(str(role)+'.step');body=a.import_step(str(role),payload,{'path':'memory/'+str(role)+'.step','sha256':digest(payload)})
     if role!='frame':c.call('solid_move_copy',{'body_ids':[body],**IDENTITY,'translation':{'x':1,'y':0,'z':0},'copy':False});a.metrics()
     need(not a.boolean(body,body,'intersect','target positive'+str(role))['empty_native_topology'],'Target positive failed');q=a.boolean(mask,body,'intersect',side+str(role));r['checks'].append({'side':side,'input_source_id':role,'pass':q['empty_native_topology'],'ledger_id':q['id']});save_or_diagnose(r,OUT);need(q['empty_native_topology'],'Pulley service collision:'+side+str(role))
   need(len(r['checks'])==30,'Scope shrank');r.update(run_complete=True,status='COMPLETE PULLEY INBOARD SWEEP CLEARS BOTH ACTUAL INPUT STACKS AND FRAME',native_runtime_sha256=sha(DEFAULT_EXECUTABLE))
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1500]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
