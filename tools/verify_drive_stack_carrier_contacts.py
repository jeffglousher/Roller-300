"""Qualify tangential carrier contacts through source halfspaces, without waiving distance failures."""
import json,zipfile
from verify_drive_stack_chassis_complete import *
from native_reference_payload import read_reference
OUT=STUDY/'native-DS10-carrier-contacts.r3.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def main():
 need(not OUT.exists(),'Existing evidence');old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());ref=old['exports']['candidate-frame']['STEP'];r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(CACHE),ref,bind(__file__),bind(ROOT/'tools/verify_drive_stack_chassis_complete.py')],'native_boolean_ledger':[],'sides':[],'method':'Independently certify carrier Y/Z containing halfspaces. Remove from a scratch frame only material in opposite halfspaces Y>=90(left),Y<=-90(right),orZ<=83. X translation is tangent to the Y/Z planes. The native stop-tab partitionY40..50(left) orY-50..-40(right),Z<=100 is independently contained inX25.5..65.5, so its full X-2..+1 sweep stays withinX23.5..66.5; frame endstop material outside those X limits and inside the same Y/Z partition can touch only at unilateral stop planes, without interpenetration. Prove nominal empty Common and a validated positive continuous distance cover against every remaining frame surface. This qualifies intentional plane contact, without claiming positive clearance at the planes.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as z:
   for side,carrier in [('left',437),('right',440)]:
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();frame=a.import_step('actual frame',read_reference(ref),ref);body=a.import_step('carrier'+str(carrier),z.read(str(carrier)+'.step'),{'path':'memory/'+str(carrier)+'.step','sha256':digest(z.read(str(carrier)+'.step'))});need(not a.boolean(frame,frame,'intersect',side+' frame positive')['empty_native_topology']and not a.boolean(body,body,'intersect',side+' carrier positive')['empty_native_topology'],'Source positive failed')
    def box(label,origin,size):
     b=a.primitive(side+' '+label,[0,0,0],size);c.call('solid_move_copy',{'body_ids':[b],**IDENTITY,'translation':dict(zip('xyz',origin)),'copy':False});a.metrics();return b
    containment=box('carrier halfspace certificate',[-200,-200 if side=='left'else-90,83],[400,290,217]);q=a.boolean(body,containment,'cut',side+' source carrier halfspaces');need(q['empty_native_topology'],'Carrier leaves declared halfspaces')
    foot_y=40 if side=='left'else-50
    foot_clip=box('lower foot partition',[-200,foot_y,-100],[400,10,200]);foot=a.boolean(body,foot_clip,'intersect',side+' lower foot')['scratch_body_id'];foot_bounds=box('foot X limits',[25.5,foot_y,-100],[40,10,200]);foot_inside=a.boolean(foot,foot_bounds,'cut',side+' foot inside X25.5..65.5');need(foot_inside['empty_native_topology'],'Lower foot X limits not proved')
    left_stop=box('left unilateral stop',[-200,foot_y,-100],[223.5,10,200]);right_stop=box('right unilateral stop',[66.5,foot_y,-100],[133.5,10,200])
    wall=box('opposite Y halfspace',[-200,90 if side=='left'else-200,-100],[400,110,400]);floor=box('opposite Z halfspace',[-200,-200,-100],[400,400,183]);remaining=a.copy(frame)
    for tool in (wall,floor,left_stop,right_stop):c.call('solid_combine',{'target_body_id':remaining,'tool_body_ids':[tool],'operation':'cut','keep_tools':True});a.metrics()
    need(not a.boolean(remaining,remaining,'intersect',side+' remaining frame positive')['empty_native_topology'],'Remaining frame control empty');original=a.boolean(frame,body,'intersect',side+' original seated Common');need(original['empty_native_topology'],'Original nominal penetration')
    common=a.boolean(remaining,body,'intersect',side+' remaining frame nominal Common');need(common['empty_native_topology'],'Remaining frame nominal penetration')
    ids={remaining,body};occ={x['body_id']:x for x in occurrences(c,ids)};scene=a.metrics();samples=[]
    try:
     for x in [i/8 for i in range(-16,9)]:
      set_pose(c,occ[body]['occurrence_id'],x);q=a.boundary(occ[remaining],occ[body],scene,x);samples.append({'X_mm':x,'native_pair':q['pair'],'boundary_query_valid':q['boundary_query_valid'],'spatial_witness_check':q['spatial_witness_check']});save_report(r,OUT)
    finally:set_pose(c,occ[body]['occurrence_id'],0)
    coverage=valid_coverage(samples,[-2,1]);entry={'side':side,'carrier_source_id':carrier,'source_containment_Common_ledger_id':q.get('id')if isinstance(q,dict)else None,'original_seated_Common_ledger_id':original['id'],'remaining_nominal_Common_ledger_id':common['id'],'samples':samples,'coverage':coverage,'lower_foot_X_containment_ledger_id':foot_inside['id'],'unilateral_stop_planes_X_mm':[23.5,66.5],'endstop_partition_Y_mm':[foot_y,foot_y+10],'endstop_partition_max_Z_mm':100,'poses_restored':occurrences(c,ids)==list(occ.values()),'qualified':coverage['qualified']and all(s['boundary_query_valid']and not s['native_pair']['interfering']and s['native_pair']['overlap_volume_mm3']==0 for s in samples)};r['sides'].append(entry);save_report(r,OUT);need(entry['poses_restored'],'Carrier pose not restored');need(entry['qualified'],'Remaining carrier/frame motion not continuously clear')
   r['run_complete']=True;r['status']='BOTH CARRIER PLANE CONTACTS AND REMAINING FRAME TRAVEL QUALIFIED'
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
