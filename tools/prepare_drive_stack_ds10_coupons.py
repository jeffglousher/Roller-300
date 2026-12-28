"""Native source-derived receiving coupons; no slicing or printer submission."""
import io,json,zipfile,math
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from native_reference_payload import read_reference
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
OUT=STUDY/'native-DS10-receiving-coupons.json';DEST=STUDY/'native/DS10-receiving-coupons.limo'
def main():
 need(not OUT.exists()and not DEST.exists(),'Existing coupons');house=json.loads((STUDY/'native-DS10-housing-clearance.json').read_text());scout=json.loads((STUDY/'native-DS9b-joint-hardware-scout.json').read_text());old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());r={'run_complete':False,'physical_release':'HOLD','inputs':[house['native_exports'],scout['exports']['positive-rail']['STEP'],old['exports']['rotating-hub']['STEP'],bind(__file__)],'coupons':{},'limits':'Receiving geometry only. PETG,0.4mm nozzle,Bambu X2D. Unsliced; no mass/time estimate, physical fit, preload or print release. Actual bearings/nuts/washers/screws required. Nominal ring dimensions are gauges, not measurement results.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(bound_path(house['native_exports']))as z:
   a=Audit(c,{'native_boolean_ledger':[]});a.metrics()
   def imp(label,payload):return a.import_step(label,payload,{'path':'memory/'+label+'.step','sha256':digest(payload)})
   housing=imp('housing',z.read('DS10-bearing-housing.step'));hub=imp('hub',read_reference(old['exports']['rotating-hub']['STEP']));rail=imp('rail',read_reference(scout['exports']['positive-rail']['STEP']))
   def crop(label,source,origin,size):
    body=a.copy(source);mask=a.primitive(label,[0,0,0],size);c.call('solid_move_copy',{'body_ids':[mask],**IDENTITY,'translation':dict(zip('xyz',origin)),'copy':False});a.metrics();c.call('solid_combine',{'target_body_id':body,'tool_body_ids':[mask],'operation':'intersect','keep_tools':False});a.metrics();return body
   seat=crop('C47 actual bearing seat',housing,[-33,94.25,90],[66,8.5,66]);journal=crop('C30 actual journal',hub,[-18,94.25,105],[36,8.5,36]);well=crop('CJ1 keyed nut and washer well',rail,[17,97.5,56],[14,12,24]);mate=crop('CJ2 actual housing joint fin',housing,[19,105,60],[10,9.5,22]);specs=[('C47-seat-ID47p2',seat,0,True),('C30-journal-D29p8',journal,75,True),('CJ1-keyed-nut-washer-well',well,115,False),('CJ2-housing-mating-fin',mate,145,False)];printed=[];package=io.BytesIO()
   c.call('upsert_named_view',{'name':'01 actual seated joint coupon interfaces','visible_body_ids':[well,mate],'camera':{'position':[100,180,130],'target':[24,106,70],'up':[0,0,1]}})
   with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as archive:
    for name,source,xpos,turn in specs:
     b=a.copy(source)
     if turn:c.call('solid_move_copy',{'body_ids':[b],'translation':{'x':0,'y':0,'z':0},'rotation':[math.sqrt(.5),0,0,math.sqrt(.5)],'pivot':{'x':0,'y':0,'z':123},'copy':False});a.metrics()
     low=a.metrics()[b]['bbox_min'];c.call('solid_move_copy',{'body_ids':[b],**IDENTITY,'translation':{'x':xpos-low[0],'y':-low[1],'z':-low[2]},'copy':False});a.metrics();_,stl=find_base64(c.call('solid_export_stl',{'body_ids':[b],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Coupon not one closed body:'+name);binary,_=compact_native_stl(stl);archive.writestr(name+'.stl',binary);_,step=find_base64(c.call('solid_export_step',{'body_ids':[b]}));archive.writestr(name+'.step',step);r['coupons'][name]={'native_body_id':b,'mesh_review':review,'STL_member':name+'.stl','STEP_member':name+'.step','source_crop_body_id':source};printed.append(b)
   c.call('upsert_named_view',{'name':'02 PETG receiving coupon bed layout','visible_body_ids':printed,'camera':{'position':[200,250,230],'target':[90,25,0],'up':[0,0,1]}});native=json.loads(c.call('cad_project_model',{})['value']);c.call('project_set_visibility',{'hidden_body_ids':sorted(set(a.metrics())-set(printed)),'hidden_sketch_names':[s['name']for s in native['sketches']],'hidden_datum_plane_ids':[s['datum_id']for s in native['datum_planes']]});payload=c.call('cad_project_model',{})['value'];final=json.loads(payload);need(c.call('cad_compare_solids',{})['error_count']==0,'Coupon native errors')
   saved=io.BytesIO()
   with zipfile.ZipFile(saved,'w',zipfile.ZIP_DEFLATED)as archive:archive.writestr('manifest.json',json.dumps({'application':'Limo CAD','format':'limo-cad-project','container_version':1,'model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));archive.writestr('model.json',payload)
   exports=STUDY/'native/DS10-receiving-coupon-native-exports.zip';need(not exports.exists(),'Existing exports');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(saved.getvalue())+len(package.getvalue())+32768<STUDY_BUDGET,'Study cap');DEST.write_bytes(saved.getvalue());exports.write_bytes(package.getvalue());r.update(run_complete=True,native_project=bind(DEST),native_exports=bind(exports),native_feature_count=len(final['document']['history']['features']),native_error_count=0,named_view_count=len(final['views']),status='FOUR CLOSED NATIVE RECEIVING COUPONS; UNSLICED/UNPRINTED')
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
