"""Continuous first5mm housing withdrawal with input carrier/retainer still installed."""
import json,zipfile
from copy import deepcopy
from verify_drive_stack_chassis_complete import *
from native_box_audit import NativeBoxAudit
OUT=STUDY/'native-DS10-housing-input-service.r2.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip';HOUSE=STUDY/'native/DS10-housing-native-exports.zip'
def main():
 need(not OUT.exists(),'Existing proof');r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(__file__),bind(CACHE),bind(HOUSE)],'pairs':[],'method':'Unconditional nominal Common and positive controls. Native positive validated distances cover rigid outwardY0..5 through1-Lipschitz intervals. Occurrence translations and certified containing boxes translate together; invalid distances excluded. Past5mm the certified housing minimum outwardY exceeds every carrier/retainer maximum. Wheel/hub/pulley removed; input carrier returned to nominal0 after belt release.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as cache,zipfile.ZipFile(HOUSE)as z:
   payload=z.read('DS10-bearing-housing.step')
   for side,refid in [('left',437),('left',378),('right',440),('right',382)]:
    c.call('cad_new_project',{});empty=json.loads(c.call('cad_project_model',{})['value']);local={'native_boolean_ledger':[],'native_enclosures':[]};a=NativeBoxAudit(c,local);a.metrics();h=a.import_step('housing',payload,{'path':'memory/housing.step','sha256':digest(payload)})
    if side=='right':
     left=h;h=a.copy(h,mirror=True);a.mirrors.append({'role':'right housing','left_body_id':left,'right_body_id':h})
    target=a.import_step('input'+str(refid),cache.read(str(refid)+'.step'),{'path':'memory/input.step','sha256':digest(cache.read(str(refid)+'.step'))})
    for b in(h,target):need(not a.boolean(b,b,'intersect','source positive')['empty_native_topology'],'Positive failed');need(a.certify_box(b,a.metrics()[b]),'Source enclosure failed')
    need(a.boolean(h,target,'intersect','nominal unconditional Common')['empty_native_topology'],'Nominal interference');ids={h,target};occ={x['body_id']:x for x in occurrences(c,ids)};scene=deepcopy(a.metrics());original_boxes=deepcopy(a.boxes);samples=[];row={'side':side,'input_source_id':refid,'samples':samples,'native_context':local,'qualified':False};r['pairs'].append(row)
    sign=1 if side=='left'else-1
    try:
     pending=[0,5]
     while pending:
      q=pending.pop(0);pose={'translation':[0,sign*q,0],'rotation':[0,0,0,1]};result=c.call('assembly_set_occurrence_pose',{'occurrence_id':occ[h]['occurrence_id'],'local_pose':pose});need(next(x for x in result['component_structure']['occurrences']if x['id']==occ[h]['occurrence_id'])['local_pose']==pose,'Pose differs')
      a.boxes=deepcopy(original_boxes);a.boxes[h]={'min':[v+(sign*q if j==1 else 0)for j,v in enumerate(original_boxes[h]['min'])],'max':[v+(sign*q if j==1 else 0)for j,v in enumerate(original_boxes[h]['max'])]};translated=deepcopy(scene)
      for k in('bbox_min','bbox_max'):translated[h][k][1]+=sign*q
      result=a.boundary(occ[h],occ[target],translated);samples.append({'X_mm':q,'outward_Y_mm':q,'native_pair':result['pair'],'boundary_query_valid':result['boundary_query_valid'],'spatial_witness_check':result['spatial_witness_check']});need(result['boundary_query_valid']and not result['pair']['interfering']and result['pair']['overlap_volume_mm3']==0 and result['pair']['minimum_clearance_mm']>=MARGIN,'Invalid or colliding service distance');save_or_diagnose(r,OUT)
      if not pending:
       cert=valid_coverage(samples,[0,5])
       if not cert['qualified']:
        cursor=0;gap=None
        for interval in sorted(cert['candidate_witness_intervals'],key=lambda x:x['interval_X_mm'][0]):
         lo,hi=interval['interval_X_mm']
         if lo>cursor:gap=[cursor,lo];break
         cursor=max(cursor,hi)
        if gap is None:gap=[cursor,5]
        need(len(samples)<96 and gap[1]>gap[0],'Service cover stalled');pending=[sum(gap)/2]
    finally:c.call('assembly_set_occurrence_pose',{'occurrence_id':occ[h]['occurrence_id'],'local_pose':{'translation':[0,0,0],'rotation':[0,0,0,1]}});a.boxes=original_boxes
    need(occurrences(c,ids)==list(occ.values()),'Pose not restored');b=original_boxes[h];t=original_boxes[target];past=(b['min'][1]+5-t['max'][1])if side=='left'else(t['min'][1]-(b['max'][1]-5));need(past>MARGIN,'Past5mm separation not established');final=json.loads(c.call('cad_project_model',{})['value']);known=a.attach_actual_history(final);exact_suffix_accounting(empty,final,known,local['actual_filled_box_receipts']);row.update(qualified=True,continuous_outward_Y_domain_mm=[0,5],coverage_parameter_X_means_outward_Y=True,coverage=valid_coverage(samples,[0,5]),past5mm_axial_separation_lower_bound_mm=past,poses_restored=True,exact_history_accounted=True);print(side+str(refid)+' continuous service passed',flush=True)
   r.update(run_complete=True,status='BOTH HOUSINGS CONTINUOUSLY CLEAR RETAINED INPUT CARRIERS AND END RETAINERS')
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()

