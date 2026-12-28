"""Native service split with low joints; DS4/DS5 evidence preserved."""
import json,math
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from inspect_wheel_mount_local import Inspector
OUT=STUDY/'native-DS8b-service-scout.json'
def main():
 need(not OUT.exists(),'Existing report')
 proof=json.loads((STUDY/'native-DS4-export-handoff.json').read_text())
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'poses':[],'exports':{},'design':{'joint_XYZ_mm':[24,109.5,68],'joint_axis':'Y','joint_bore_mm':4.4,'rail_front_Y_mm':46,'rail_top_Z_mm':66,'joint_Z_mm':[62,74],'scope':'early rejection only, no motion claim'}}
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
   upper=a.copy(h);op(upper,box('DS8b upper crop',[-40,90.5,74],[80,50,100]),'intersect')
   rails={}
   for side,x0 in [('positive',0),('negative',-40)]:
    x=20 if side=='positive'else-28
    rail=a.copy(h);op(rail,box('DS8b '+side+' base crop',[x0,50,40],[40,49,26]),'intersect')
    op(rail,box('DS8b '+side+' bridge',[x,95.5,62],[8,14,4]),'join')
    op(rail,box('DS8b '+side+' base joint fin',[x,105.5,62],[8,4,12]),'join')
    op(upper,box('DS8b '+side+' base fin relief',[x,105.5,61.5],[8,4,15]),'cut')
    op(upper,box('DS8b '+side+' upper joint fin',[x,109.5,62],[8,4,16]),'join')
    rails[side]=rail
   author=Inspector(c);author.ids=set(a.ids)
   for side,x in [('positive',24),('negative',-24)]:
    author.ids=set(a.ids);drill=author.ring('DS8b '+side+' M4 axial joint clearance',4.4,0,95,120,(x,68));a.metrics()
    op(upper,drill,'cut',True);op(rails[side],drill,'cut',True)
   for role,body in [('bearing-housing',upper),*[(k+'-rail',v)for k,v in rails.items()]]:
    from design_organic_wheel import mesh_review
    _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[body],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Support not closed:'+role);r.setdefault('mesh_reviews',{})[role]=review
    _,data=find_base64(c.call('solid_export_step',{'body_ids':[body]}));p=STUDY/'native'/('DS8b-'+role+'-scout.step');need(not p.exists(),'Existing export');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data)+BUDGET<STUDY_BUDGET,'Budget');p.write_bytes(data);r['exports'][role]=bind(p)
   r['parts']={'bearing-housing':upper,**rails}
   for role,body in [('bearing-housing',upper),*list(rails.items())]:
    control=a.boolean(body,body,'intersect','positive:'+role);need(not control['empty_native_topology'],'Positive failed')
    offsets=[[0,y,0]for y in(0,.5,5,20,80)] if role=='bearing-housing' else [[0,0,0],[0,0,3.5],[0,-20,3.5],[0,-79.75,3.5],[0,-79.75,160]]
    for offset in offsets:
     before=set(a.ids);c.call('solid_move_copy',{'body_ids':[body],**IDENTITY,'translation':dict(zip('xyz',offset))});b,_=a.added(before)
     result=a.boolean(b,frame,'intersect',role+str(offset));row={'role':role,'offset_mm':offset,'empty_Common':result['empty_native_topology'],'ledger_id':result['id']};r['poses'].append(row);print(json.dumps(row),flush=True);save_report(r,OUT)
     if not row['empty_Common']:break
   r['run_complete']=True
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
