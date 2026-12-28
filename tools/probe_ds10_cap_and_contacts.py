"""Small native experiments for the actual cap clash and tangential carrier contact."""
import io,json,zipfile
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from native_reference_payload import read_reference
from native_cad_client import find_base64
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
OUT=STUDY/'native-DS10-cap-contact-scout.r2.json'
CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'

def main():
 need(not OUT.exists(),'Existing scout');old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());r={'run_complete':False,'native_boolean_ledger':[],'tests':[],'inputs':[bind(CACHE),bind(__file__),old['exports']['inboard-housing-cap']['STEP'],old['exports']['candidate-frame']['STEP']],'physical_release':'HOLD','exports':{}}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as z:
   for flat in (26,25,24.5):
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();cap=a.import_step('old front cap',read_reference(old['exports']['inboard-housing-cap']['STEP']),old['exports']['inboard-housing-cap']['STEP']);author=Inspector(c);author.ids=set(a.ids);author.combine(cap,author.box('DS10 local edge relief',[flat,89,80],[40-flat,7,86]),'cut');a.metrics()
    _,step=find_base64(c.call('solid_export_step',{'body_ids':[cap]}));_,stl=find_base64(c.call('solid_export_stl',{'body_ids':[cap],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Relieved cap not closed')
    binary,_=compact_native_stl(stl);out=STUDY/'native'/('DS10-cap-flat-'+str(flat)+'.r2.zip');need(not out.exists(),'Existing export')
    data=io.BytesIO()
    with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED)as package:package.writestr('DS10-inboard-housing-cap.step',step);package.writestr('DS10-inboard-housing-cap.stl',binary)
    need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data.getvalue())<STUDY_BUDGET,'Study cap');out.write_bytes(data.getvalue());r['exports'][str(flat)]={'archive':bind(out),'mesh_review':review}
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();cap=a.import_step('relieved cap',step,{'path':'memory/relieved-cap.step','sha256':digest(step)});need(not a.boolean(cap,cap,'intersect','relieved cap positive')['empty_native_topology'],'Positive failed');ret=a.import_step('actual S31 input retainer378',z.read('378.step'),{'path':'memory/378.step','sha256':digest(z.read('378.step'))});need(not a.boolean(ret,ret,'intersect','retainer positive')['empty_native_topology'],'Retainer positive failed')
    passing=True
    for x in (-2,-1.5,-1,-.5,0,.5,1):
     moved=a.copy(ret);c.call('solid_move_copy',{'body_ids':[moved],**IDENTITY,'translation':{'x':x,'y':0,'z':0},'copy':False});a.metrics();q=a.boolean(cap,moved,'intersect','flat'+str(flat)+' X'+str(x));r['tests'].append({'flat_X_mm':flat,'X_mm':x,'ledger_id':q['id'],'empty_Common':q['empty_native_topology']});passing=passing and q['empty_native_topology'];save_report(r,OUT)
    if passing:r['selected_flat_X_mm']=flat;break
   # Exact filled swept boxes test whether carrier contact is solely tangential.
   for carrier,xlo,xhi,ylo,yhi in [(437,23,72,-1,90),(440,-72,-23,-90,1)]:
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();frame=a.import_step('frame',read_reference(old['exports']['candidate-frame']['STEP']),old['exports']['candidate-frame']['STEP']);body=a.import_step('carrier'+str(carrier),z.read(str(carrier)+'.step'),{'path':'memory/'+str(carrier)+'.step','sha256':digest(z.read(str(carrier)+'.step'))});need(not a.boolean(frame,frame,'intersect','frame positive')['empty_native_topology']and not a.boolean(body,body,'intersect','carrier positive')['empty_native_topology'],'Contact source control failed')
    box=a.primitive('entire carrier swept box',[0,0,0],[xhi-xlo,yhi-ylo,61]);c.call('solid_move_copy',{'body_ids':[box],**IDENTITY,'translation':{'x':xlo,'y':ylo,'z':83},'copy':False});a.metrics();q=a.boolean(body,box,'cut','carrier inside swept box');t=a.boolean(box,frame,'intersect','swept box versus actual frame');r.setdefault('carrier_contact_tests',[]).append({'carrier':carrier,'source_inside_box':q['empty_native_topology'],'swept_box_Common_empty':t['empty_native_topology'],'ledger_ids':[q['id'],t['id']],'intersection_metrics':t['result_metrics']})
   r['run_complete']=True;r['status']='SCOUT COMPLETE; continuous/adaptive qualification separate'
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
