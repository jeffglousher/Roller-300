"""Adaptive continuous coverage for the six nearby module/input relationships."""
import json,zipfile
from verify_drive_stack_chassis_complete import *
from native_reference_payload import read_reference
OUT=STUDY/'native-DS10-near-input-travel.r2.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip';CAPS=STUDY/'native/DS10-inboard-cap-native-exports.zip'
def gaps(samples):
 certificate=valid_coverage(samples,[-2,1])
 if certificate['qualified']:return []
 intervals=sorted(certificate['candidate_witness_intervals'],key=lambda x:x['interval_X_mm'][0]);cursor=-2;out=[]
 for row in intervals:
  low,high=row['interval_X_mm']
  if low>cursor:out.append([cursor,low])
  cursor=max(cursor,high)
 if cursor<1:out.append([cursor,1])
 return out
def main():
 need(not OUT.exists(),'Existing proof');housing=json.loads((STUDY/'native-DS8b-service-scout.json').read_text())['exports']['bearing-housing'];r={'run_complete':False,'physical_release':'HOLD','inputs':[housing,bind(CACHE),bind(CAPS),bind(__file__),bind(ROOT/'tools/verify_drive_stack_chassis_complete.py')],'pairs':[],'method':'Fresh source imports and positive/negative Common controls per context. Nominal unconditional empty Common plus positive validated native-distance intervals cover every point of X-2..+1. Invalid distances are never used. Adaptive samples fill actual interval gaps; endpoint poses are always restored.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as cache,zipfile.ZipFile(CAPS)as caps:
   for side,role,retained in [('left','bearing-housing',378),('left','bearing-housing',437),('left','inboard-housing-cap',378),('right','bearing-housing',382),('right','bearing-housing',440),('right','inboard-housing-cap',382)]:
    c.call('cad_new_project',{});empty=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[]};a=Audit(c,local);a.metrics();payload=read_reference(housing)if role=='bearing-housing'else caps.read('DS10-'+side+'-inboard-housing-cap.step');first=a.import_step(side+role,payload,{'path':'memory/'+role+'.step','sha256':digest(payload)});
    if side=='right'and role=='bearing-housing':left=first;first=a.copy(first,mirror=True);a.mirrors.append({'role':side+role,'left_body_id':left,'right_body_id':first})
    second_payload=cache.read(str(retained)+'.step');second=a.import_step(str(retained),second_payload,{'path':'memory/'+str(retained)+'.step','sha256':digest(second_payload)});need(not a.boolean(first,first,'intersect','first positive')['empty_native_topology']and not a.boolean(second,second,'intersect','second positive')['empty_native_topology'],'Source positive failed');cube=a.primitive('disjoint negative cube',[0,0,0],[1,1,1]);need(a.boolean(cube,first,'intersect','negative control')['empty_native_topology'],'Negative control failed');nominal=a.boolean(first,second,'intersect','nominal Common');need(nominal['empty_native_topology'],'Nominal penetration')
    ids={first,second};occ={x['body_id']:x for x in occurrences(c,ids)};scene=a.metrics();samples=[];entry={'side':side,'role':role,'retained_source_id':retained,'source_payload_sha256s':[digest(payload),digest(second_payload)],'samples':samples,'native_context':local,'qualified':False};r['pairs'].append(entry)
    try:
     pending=[-2,0,1]
     while pending:
      x=pending.pop(0);set_pose(c,occ[second]['occurrence_id'],x);q=a.boundary(occ[first],occ[second],scene,x);samples.append({'X_mm':x,'native_pair':q['pair'],'boundary_query_valid':q['boundary_query_valid'],'spatial_witness_check':q['spatial_witness_check']});save_or_diagnose(r,OUT);need(q['boundary_query_valid']and not q['pair']['interfering']and q['pair']['overlap_volume_mm3']==0 and q['pair']['minimum_clearance_mm']>=MARGIN,'Invalid, touching or colliding adaptive witness')
      if not pending:
       uncovered=gaps(samples)
       if uncovered:
        need(len(samples)<96,'Adaptive bound exhausted');x=sum(uncovered[0])/2;need(all(abs(x-s['X_mm'])>1e-7 for s in samples),'Adaptive coverage stalled');pending=[x]
    finally:set_pose(c,occ[second]['occurrence_id'],0)
    entry['poses_restored']=occurrences(c,ids)==list(occ.values());need(entry['poses_restored'],'Pose not restored');entry['coverage']=valid_coverage(samples,[-2,1]);entry['qualified']=entry['coverage']['qualified'];need(entry['qualified'],'Continuous cover incomplete');final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(empty,final,known,local['actual_filled_box_receipts']);entry['exact_history_accounted']=True;print(side+':'+role+':'+str(retained)+' qualified with'+str(len(samples))+' samples',flush=True);save_or_diagnose(r,OUT)
   need(len(r['pairs'])==6 and all(x['qualified']for x in r['pairs']),'Nearby scope incomplete');r['run_complete']=True;r['status']='SIX COMPLETE NEARBY CONTINUOUS INPUT-TRAVEL PROOFS'
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
