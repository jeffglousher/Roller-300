"""Independent saved-file native replay, source/view preservation and review capture."""
import io,json,zipfile
from native_cad_client import find_base64
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl
from finalize_drive_stack_ds10 import StableProjectClient
from verify_drive_stack_chassis_complete import *
OUT=STUDY/'native-DS10-independent-replay.json'
def main():
 need(not OUT.exists(),'Existing proof');ap=STUDY/'native-DS10-authoring.json';author=json.loads(ap.read_text());need(author['run_complete'],'Author incomplete');source=bound_path(author['native_project']);saved,_=project(source);prior,_=project(ROOT/'work/native-verifier-cache/DS9-source-cb80534b.limo');r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(ap),bind(source),bind(__file__),bind(ROOT/'Roller-300.nbcad')],'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'captures':[]}
 try:
  with StableProjectClient(source,timeout_seconds=300)as c:
   r['independent_native_file_replay']=c.wait_for_project(expected_features=2146);actual=json.loads(c.call('cad_project_model',{})['value']);need(all(actual[k]==saved[k]for k in GEOMETRY),'Replayed geometry differs');need(actual['document']['history']==saved['document']['history']and actual['views']==saved['views'],'Replayed history/views differ');need(saved['views'][:36]==prior['views'],'Original views changed');need(saved['document']['history']['features'][:2103]==prior['document']['history']['features'],'Source history changed');need(len(saved['views'])==41,'Expected41views')
   metrics=c.call('cad_compare_solids',{});need(metrics['error_count']==0,'Replay errors');byid={b['id']:b for b in metrics['bodies']};ids=set(author['parts'].values())|set(author['right_parts'].values())|{x['ds10_body_id']for x in author['retained_S31_native_imports']};need(len(ids)==66 and ids.issubset(byid),'Review scope missing');r['selected_native_body_metrics']=[byid[i]for i in sorted(ids)]
   for row in author['actual_native_part_imports']:
    matches=[f for f in actual['body_features']if f['type']=='import_step'and f['body_id']==row['body_id']];need(len(matches)==1,'Import ambiguous')
   r.update(source_geometry_history_and_all_views_replayed_equal=True,named_views=41,preserved_source_views=36,selected_review_bodies=66,native_error_count=0,canonical_s31_unchanged=sha(ROOT/'Roller-300.nbcad')==SOURCE_SHA)
   output=io.BytesIO();export_rows=[];cache_path=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'
   with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED)as exported,zipfile.ZipFile(cache_path)as cached:
    mapping={x['s31_source_body_id']:x['ds10_body_id']for x in author['retained_S31_native_imports']}
    for oldid in (437,10,301,367,377,378):
     _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[mapping[oldid]],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Input export not single closed');binary,_=compact_native_stl(stl);exported.writestr('S31-input-'+str(oldid)+'.stl',binary);exported.writestr('S31-input-'+str(oldid)+'.step',cached.read(str(oldid)+'.step'));export_rows.append({'S31_body_id':oldid,'DS10_body_id':mapping[oldid],'mesh_review':review,'STL_sha256':digest(binary),'STEP_sha256':digest(cached.read(str(oldid)+'.step'))})
   dest=STUDY/'native/DS10-retained-input-native-exports.zip';need(not dest.exists()and sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(output.getvalue())+32768<STUDY_BUDGET,'Export budget/existing output');dest.write_bytes(output.getvalue());r['retained_input_exports']={'archive':bind(dest),'six_printed_parts':export_rows,'slicer_placement':'Definition coordinates, unsliced; input roof/bearing receiving trial precedes full carrier.'}
   session=r['independent_native_file_replay']['session_id']
   # Captures are review aids, independent of the geometry certificates.
   for view_name,name in [('46 DS10 UNPOWERED ONE DRIVE FIT','DS10-one-drive-native.png'),('43 DS10 BOTH DRIVE STACKS','DS10-both-drives-native.png')]:
    try:
     c.call('recall_named_view',{'name':view_name});q=c.call('cad_interface',{'action':'view','view':'current','fit':True,'session_id':session});dest=STUDY/'captures'/name;need(not dest.exists(),'Existing capture');result=c.call('cad_interface',{'action':'capture','path':str(dest),'overwrite':False,'session_id':session});need(result.get('status')=='applied'and dest.is_file(),'Native capture failed');r['captures'].append({'view':view_name,'file':bind(dest),'receipt':result})
    except Exception as e:r.setdefault('capture_failures',[]).append({'view':view_name,'error':str(e)[:1000]})
   r['run_complete']=True;r['status']='INDEPENDENT SAVED DS10 REPLAY AND PRESERVATION PASSED'
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
