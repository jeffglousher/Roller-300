"""Native append-only rail repair, preserving DS6 history and view configurations."""
import io,json,zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
OUT=STUDY/'native-DS7-authoring.json';DEST=STUDY/'native/Roller-300-DS7-service-split.limo'
def main():
 need(not OUT.exists()and not DEST.exists(),'Existing output')
 prev_path=STUDY/'native-DS6-authoring.json';prev=json.loads(prev_path.read_text());source=bound_path(prev['native_project']);model,_=project(source)
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(source),bind(prev_path),bind(__file__)],'parts':dict(prev['parts']),'width_contract':prev['width_contract'],'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'changes':['Relief extends beyond the old Y98 web edge, eliminating a four-face nonmanifold link. Both repaired rails export as one closed connected native mesh.']}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   r['source_replay']=replay(c,model,json.dumps(model,separators=(',',':')),'DS6 for DS7')
   a=Inspector(c);a.ids={b['id']for b in a.bodies()}
   for role in('positive-rail','negative-rail'):
    path=STUDY/'native'/('DS7-'+role+'.step');r['inputs'].append(bind(path));r['parts'][role]=a.import_step('DS7 repaired '+role,path)
   for name,vis,pos,target in [('37 DS7 selected service split',list(r['parts'].values()),[320,390,300],[0,100,123]),('38 DS7 corrected support joints',[r['parts'][k]for k in('candidate-frame','bearing-housing','positive-rail','negative-rail')],[230,270,180],[0,93,68])]:
    c.call('upsert_named_view',{'name':name,'visible_body_ids':vis,'camera':{'position':pos,'target':target,'up':[0,0,1]}})
   payload=c.call('cad_project_model',{})['value'];final=json.loads(payload);need(final['views'][:len(model['views'])]==model['views'],'Views changed');need(c.call('cad_compare_solids',{})['error_count']==0,'Native feature error')
   data=io.BytesIO()
   with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED)as z:z.writestr('manifest.json',json.dumps({'application':'Limo CAD','format':'limo-cad-project','container_version':1,'model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));z.writestr('model.json',payload)
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data.getvalue())+BUDGET<=STUDY_BUDGET,'Study cap')
   DEST.write_bytes(data.getvalue());r.update(native_project=bind(DEST),run_complete=True,native_feature_count=len(final['document']['history']['features']),native_error_count=0,named_views_preserved=len(model['views']),new_named_views=2,status='NATIVE CANDIDATE SAVED; complete verification pending')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
