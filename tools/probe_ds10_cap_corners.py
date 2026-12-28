"""Relieve only cap corners; retain both sides' bearing lips and all three screw seats."""
import io,json,zipfile,math
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from native_reference_payload import read_reference
from native_cad_client import find_base64
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
OUT=STUDY/'native-DS10-cap-corners.json';CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
def main():
 need(not OUT.exists(),'Existing output');old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());ref=old['exports']['inboard-housing-cap']['STEP'];r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(CACHE),bind(__file__),ref],'native_boolean_ledger':[],'checks':[],'exports':{},'relief_contract':{'X_min_mm':26,'removed_Z_intervals_mm':[[80,117],[129,166]],'protected_bearing_cover_radius_mm':23.6,'protected_M3_seat_radius_mm':3.2}}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as cache:
   package=io.BytesIO()
   with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED)as z:
    for side,retainer in [('left',378),('right',382)]:
     c.call('cad_new_project',{});a=Audit(c,r);a.metrics();cap=a.import_step('source cap',read_reference(ref),ref)
     if side=='right':cap=a.copy(cap,mirror=True)
     author=Inspector(c);author.ids=set(a.ids);y0=89 if side=='left'else-96
     for low,high in [(80,117),(129,166)]:author.combine(cap,author.box('DS10 '+side+' edge corner '+str(low),[26,y0,low],[14,7,high-low]),'cut')
     a.metrics();_,step=find_base64(c.call('solid_export_step',{'body_ids':[cap]}));_,stl=find_base64(c.call('solid_export_stl',{'body_ids':[cap],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Cap not one closed body');binary,_=compact_native_stl(stl);z.writestr('DS10-'+side+'-inboard-housing-cap.step',step);z.writestr('DS10-'+side+'-inboard-housing-cap.stl',binary);r['exports'][side]={'payload_sha256':digest(step),'mesh_review':review}
     c.call('cad_new_project',{});a=Audit(c,r);a.metrics();new=a.import_step('new '+side+' cap',step,{'path':'memory/new-cap.step','sha256':digest(step)});original=a.import_step('original cap',read_reference(ref),ref)
     if side=='right':original=a.copy(original,mirror=True)
     def check(first,second,op,label,empty=True):
      q=a.boolean(first,second,op,side+':'+label);row={'label':side+':'+label,'ledger_id':q['id'],'pass':q['empty_native_topology']is empty};r['checks'].append(row);save_report(r,OUT);need(row['pass'],'Native cap finding:'+label);return q
     check(new,new,'intersect','new positive',False);check(original,original,'intersect','original positive',False);check(new,original,'cut','strict material subset')
     removed=a.boolean(original,new,'cut',side+':removed material')['scratch_body_id'];author=Inspector(c);author.ids=set(a.ids);lo,hi=(90.3,93.9)if side=='left'else(-93.9,-90.3)
     critical=author.ring('DS10 '+side+' protected outer-race cover',47.2,0,lo,hi);a.metrics();check(removed,critical,'intersect','complete outer-race cover retained')
     for angle in [60,180,300]:
      x=28.2*math.cos(math.radians(angle))*(1 if side=='left'else-1);zz=123-28.2*math.sin(math.radians(angle));author.ids=set(a.ids);critical=author.ring('DS10 '+side+' screw seat '+str(angle),6.4,0,lo,hi,(x,zz));a.metrics();check(removed,critical,'intersect','screw seat retained '+str(angle))
     target=a.import_step('actual S31 retainer'+str(retainer),cache.read(str(retainer)+'.step'),{'path':'memory/'+str(retainer)+'.step','sha256':digest(cache.read(str(retainer)+'.step'))});check(target,target,'intersect','actual retainer positive',False)
     for xx in [-2,-1.5,-1,-.5,0,.5,1]:
      moved=a.copy(target);c.call('solid_move_copy',{'body_ids':[moved],**IDENTITY,'translation':{'x':xx,'y':0,'z':0},'copy':False});a.metrics();check(new,moved,'intersect','retainer X'+str(xx))
   dest=STUDY/'native/DS10-inboard-cap-native-exports.zip';need(not dest.exists(),'Existing export package');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(package.getvalue())<STUDY_BUDGET,'Study cap');dest.write_bytes(package.getvalue());r['native_exports']=bind(dest);r['run_complete']=True;r['status']='BOTH CAPS CLOSED; subset and critical material preservation proved; seven actual Common poses clear per side. Continuous coverage separate.'
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
