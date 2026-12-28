"""Native service split with low joints; DS4/DS5 evidence preserved."""
import json,math
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from inspect_wheel_mount_local import Inspector
OUT=STUDY/'native-DS6a-service-scout.json'
def main():
 need(not OUT.exists(),'Existing report')
 proof=json.loads((STUDY/'native-DS4-export-handoff.json').read_text())
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'poses':[],'exports':{},'design':{'joint_XYZ_mm':[24,94.25,68],'joint_bore_mm':4.4,'rail_front_Y_mm':46,'rail_top_Z_mm':66,'joint_Z_mm':[62,74],'scope':'early rejection only, no motion claim'}}
 try:
  with NativeCadClient(timeout_seconds=300) as c:
   a=Audit(c,r);a.metrics()
   def imp(role):
    ref=proof['exports'][role]['STEP'];return a.import_step(role,bound_path(ref).read_bytes(),ref)
   h=imp('bearing-housing');frame=imp('candidate-frame')
   def box(n,o,s):
    b=a.primitive(n,[0,0,0],s)
    c.call('solid_move_copy',{'body_ids':[b],**IDENTITY,'translation':dict(zip('xyz',o)),'copy':False});a.metrics();return b
   def op(target,tool,operation,keep=False):
    c.call('solid_combine',{'target_body_id':target,'tool_body_ids':[tool],'operation':operation,'keep_tools':keep});a.metrics()
   upper=a.copy(h);op(upper,box('DS6a upper crop',[-40,90.5,62],[80,50,110]),'intersect')
   rails={}
   for side,x0,outer,inner in [('positive',0,24,20),('negative',-40,-28,-24)]:
    rail=a.copy(h);op(rail,box('DS6a '+side+' base crop',[x0,46,40],[40,53,26]),'intersect')
    # Complementary half-lap above the existing mounting-nut channels.
    op(upper,box('DS6a '+side+' lower tongue relief',[outer,90.5,61.5],[4,7.5,13]),'cut')
    op(rail,box('DS6a '+side+' upper tongue relief',[inner,90.5,61.5],[4,7.5,13]),'cut')
    op(upper,box('DS6a '+side+' upper tongue',[inner,90.5,62],[4,7.5,12]),'join')
    op(rail,box('DS6a '+side+' lower tongue',[outer,90.5,62],[4,7.5,12]),'join')
    rails[side]=rail
   author=Inspector(c);author.ids=set(a.ids)
   drill=author.ring('DS6a M4 lap clearance',4.4,0,-40,40,(0,68))
   c.call('solid_move_copy',{'body_ids':[drill],'translation':{'x':0,'y':94.25,'z':0},'rotation':[0,0,-math.sqrt(.5),math.sqrt(.5)],'pivot':{'x':0,'y':0,'z':123},'copy':False});a.metrics()
   for part in [upper,*rails.values()]:op(part,drill,'cut',True)
   for role,body in [('bearing-housing',upper),*[(k+'-rail',v)for k,v in rails.items()]]:
    _,data=find_base64(c.call('solid_export_step',{'body_ids':[body]}));p=STUDY/'native'/('DS6a-'+role+'-scout.step');need(not p.exists(),'Existing export');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data)+BUDGET<STUDY_BUDGET,'Budget');p.write_bytes(data);r['exports'][role]=bind(p)
   r['parts']={'bearing-housing':upper,**rails}
   for role,body in [('bearing-housing',upper),*list(rails.items())]:
    control=a.boolean(body,body,'intersect','positive:'+role);need(not control['empty_native_topology'],'Positive failed')
    offsets=[[0,y,0]for y in(0,.5,5,20,80)] if role=='bearing-housing' else [[0,0,0],[0,0,3.5],[0,-20,3.5],[0,-75,3.5],[0,-75,160]]
    for offset in offsets:
     before=set(a.ids);c.call('solid_move_copy',{'body_ids':[body],**IDENTITY,'translation':dict(zip('xyz',offset))});b,_=a.added(before)
     result=a.boolean(b,frame,'intersect',role+str(offset));row={'role':role,'offset_mm':offset,'empty_Common':result['empty_native_topology'],'ledger_id':result['id']};r['poses'].append(row);print(json.dumps(row),flush=True);save_report(r,OUT)
     if not row['empty_Common']:break
   r['run_complete']=True
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
