"""Remove real front-cap and bearing interference, preserving joint and nut interfaces."""
import io,json,zipfile
from verify_drive_stack_chassis_complete import *
from native_reference_payload import read_reference
from native_cad_client import find_base64
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
OUT=STUDY/'native-DS10-housing-clearance.json'
def main():
 need(not OUT.exists(),'Existing output');source=json.loads((STUDY/'native-DS8b-service-scout.json').read_text())['exports']['bearing-housing'];old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());r={'run_complete':False,'physical_release':'HOLD','inputs':[source,bind(__file__),old['exports']['inboard-housing-cap']['STEP'],old['exports']['bearing-reference-1']['STEP']],'native_boolean_ledger':[],'checks':[],'change':'Re-cut D64 front-cap mating region throughY93.9 and D47.2 front bearing seatY93.9..103.1 through the old support legs. Pure material removal; original joint fins and M3 nut seatsY>=103.3 retained.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   a=Audit(c,r);a.metrics();body=a.import_step('DS9 housing',read_reference(source),source);author=ExactWitnessAuthor(c);author.ids=set(a.ids)
   for label,d,lo,hi in [('front cap mating relief',64,90.2,93.9),('front bearing seat recut',47.2,93.9,103.1)]:author.combine(body,author.ring('DS10 '+label,d,0,lo,hi),'cut')
   a.metrics();_,step=find_base64(c.call('solid_export_step',{'body_ids':[body]}));_,stl=find_base64(c.call('solid_export_stl',{'body_ids':[body],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Housing not one closed body');binary,_=compact_native_stl(stl)
   c.call('cad_new_project',{});a=Audit(c,r);a.metrics();new=a.import_step('DS10 housing',step,{'path':'memory/DS10-housing.step','sha256':digest(step)});original=a.import_step('DS9 housing',read_reference(source),source);cap=a.import_step('original full cap',read_reference(old['exports']['inboard-housing-cap']['STEP']),old['exports']['inboard-housing-cap']['STEP']);bearing=a.import_step('front bearing',read_reference(old['exports']['bearing-reference-1']['STEP']),old['exports']['bearing-reference-1']['STEP'])
   def check(first,second,op,label,empty=True):
    q=a.boolean(first,second,op,label);row={'label':label,'ledger_id':q['id'],'pass':q['empty_native_topology']is empty};r['checks'].append(row);save_report(r,OUT);need(row['pass'],'Housing clearance finding:'+label);return q
   for label,b in [('new',new),('old',original),('cap',cap),('bearing',bearing)]:check(b,b,'intersect','positive '+label,False)
   check(new,original,'cut','strict material subset');removed=a.boolean(original,new,'cut','removed material')['scratch_body_id'];keep=a.primitive('DS10 retained interface halfspace',[0,0,0],[68,40,100]);c.call('solid_move_copy',{'body_ids':[keep],**IDENTITY,'translation':{'x':-34,'y':103.25,'z':60},'copy':False});a.metrics();check(removed,keep,'intersect','joint fins and M3 nut-interface material retained');check(new,cap,'intersect','front cap clear');check(new,bearing,'intersect','front bearing clear')
   data=io.BytesIO()
   with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED)as z:z.writestr('DS10-bearing-housing.step',step);z.writestr('DS10-bearing-housing.stl',binary)
   dest=STUDY/'native/DS10-housing-native-exports.zip';need(not dest.exists(),'Existing export');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data.getvalue())<STUDY_BUDGET,'Study cap');dest.write_bytes(data.getvalue());r.update(run_complete=True,status='HOUSING CAP/BEARING COLLISIONS REMOVED; SUBSET AND RETAINED INTERFACES PROVED',native_exports=bind(dest),mesh_review=review,native_error_count=c.call('cad_compare_solids',{})['error_count'])
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
