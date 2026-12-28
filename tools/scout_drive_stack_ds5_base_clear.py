import json
from verify_drive_stack_chassis_complete import *
OUT=STUDY/'native-DS5d-base-route-scout.json'
def main():
 need(not OUT.exists(),'Existing output')
 p=json.loads((STUDY/'native-DS5a-split-support-scout.json').read_text())
 old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text())
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'poses':[],'exports':{}}
 try:
  with NativeCadClient(timeout_seconds=300) as c:
   a=Audit(c,r);a.metrics()
   ref=p['exports']['mounting-base'];base=a.import_step('base',bound_path(ref).read_bytes(),ref)
   ref=old['exports']['candidate-frame']['STEP'];frame=a.import_step('frame',bound_path(ref).read_bytes(),ref)
   # Obsolete inboard tower is no longer part of the bearing housing load path.
   tool=a.primitive('DS5b obsolete inboard tower removal',[-40,20,70],[80,85.5,40])
   c.call('solid_combine',{'target_body_id':base,'tool_body_ids':[tool],'operation':'cut','keep_tools':False});a.metrics()
   for x in (-28,24):
    tool=a.primitive('DS5d low joint lug'+str(x),[x,105.5,60],[4,14.5,30])
    c.call('solid_combine',{'target_body_id':base,'tool_body_ids':[tool],'operation':'join','keep_tools':False});a.metrics()
   for side,origin in [('positive',[0,20,40]),('negative',[-40,20,40])]:
    rail=a.copy(base);tool=a.primitive('DS5b separate '+side+' rail',origin,[40,120,60])
    c.call('solid_combine',{'target_body_id':rail,'tool_body_ids':[tool],'operation':'intersect','keep_tools':False});a.metrics()
    from native_cad_client import find_base64
    _,data=find_base64(c.call('solid_export_step',{'body_ids':[rail]}));dest=STUDY/'native'/('DS5d-'+side+'-rail.step');need(not dest.exists(),'Existing export');dest.write_bytes(data);r['exports'][side]=bind(dest)
    sign=-1 if side=='positive' else 1
    for offset in [[0,0,0],[0,0,12],[-sign*14.5,0,12],[-sign*14.5,0,30],[-sign*14.5,0,160]]:
     before=set(a.ids);c.call('solid_move_copy',{'body_ids':[rail],**IDENTITY,'translation':dict(zip('xyz',offset))});moved,_=a.added(before)
     result=a.boolean(moved,frame,'intersect',side+str(offset));row={'side':side,'offset_mm':offset,'empty_Common':result['empty_native_topology'],'ledger_id':result['id']};r['poses'].append(row);print(json.dumps(row),flush=True)
     if not row['empty_Common']:break
   r['run_complete']=True
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
