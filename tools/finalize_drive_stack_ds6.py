"""Append native DS6 service split and width relief to preserved DS4 history."""
import json,math,zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from native_cad_client import find_base64
OUT=STUDY/'native-DS6-authoring.json';DEST=STUDY/'native/Roller-300-DS6-service-split.limo'
def main():
 need(not OUT.exists()and not DEST.exists(),'Existing result')
 proof=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());scout=json.loads((STUDY/'native-DS6a-service-scout.json').read_text())
 need(scout['run_complete'] and all(x['empty_Common'] for x in scout['poses']),'Scout has blockers')
 source=bound_path(proof['native_project']);model,raw=project(source)
 r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(source),bind(__file__)],'parts':dict(proof['parts']),'native_runtime_sha256':sha(DEFAULT_EXECUTABLE),'changes':['Split stationary support into bearing housing and two base rails; joint axes X+/-24 Y94.25 Z68','Remove obsolete inboard support material; preserve four original mount axes','Move complete 3mm tread ring inward1.5mm, trim matching rim/tread and extend six M3 clearance bores'],'width_contract':{'nominal_hardware_max_Y_mm':148.9,'locating_allowance_per_side_mm':.1,'maximum_nominal_mirrored_width_mm':298.0,'remaining_tolerance_budget_mm':2.0,'physical_width_qualified':False}}
 try:
  with NativeCadClient(timeout_seconds=300) as c:
   r['source_replay']=replay(c,model,raw,'DS4 for DS6 authoring')
   a=Inspector(c);a.ids={b['id']for b in a.bodies()}
   for role in ['bearing-housing','positive-rail','negative-rail']:
    ref=scout['exports'][role];body=a.import_step('DS6 '+role,bound_path(ref));r['parts'][role]=body
   # Full ring thickness and recessed head seat move together; the rim and skin shorten correspondingly.
   a.move(r['parts']['tread-ring'],[0,-1.5,0])
   a.combine(r['parts']['wheel-core'],a.ring('DS6 outboard rim width relief',260,220,145.3,148),'cut')
   a.combine(r['parts']['tread'],a.box('DS6 traction skin width relief',[-130,145.15,-10],[260,10,270]),'cut')
   for i in range(6):
    angle=i*math.pi/3;x=115*math.cos(angle);z=123-115*math.sin(angle)
    a.bore(r['parts']['wheel-core'],'DS6 deeper tread screw clearance '+str(i),3.4,137.8,147,x,z)
   ids=list(r['parts'].values())
   for name,vis,pos,target in [('34 DS6 selected service split and width',ids,[320,390,300],[0,100,123]),('35 DS6 low support joints',[r['parts'][x]for x in ['bearing-housing','positive-rail','negative-rail','candidate-frame']],[230,270,190],[0,92,75]),('36 DS6 wheel and tread service',[r['parts'][x]for x in ['wheel-core','tread','tread-ring','rotating-hub']],[270,340,250],[0,125,123])]:
    c.call('upsert_named_view',{'name':name,'visible_body_ids':vis,'camera':{'position':pos,'target':target,'up':[0,0,1]}})
   payload=c.call('cad_project_model',{})['value'];final=json.loads(payload)
   need(final['views'][:len(model['views'])]==model['views'],'Historical view configurations changed')
   need(final['document']['history']['features'][:len(model['document']['history']['features'])]==model['document']['history']['features'],'History prefix changed')
   need(c.call('cad_compare_solids',{})['error_count']==0,'Native errors')
   import io
   data=io.BytesIO()
   with zipfile.ZipFile(data,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('manifest.json',json.dumps({'application':'Limo CAD','container_version':1,'format':'limo-cad-project','model':'model.json','model_schema_version':final['schema_version'],'saved_at':datetime.now(timezone.utc).isoformat()}));z.writestr('model.json',payload)
   need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(data.getvalue())+BUDGET<STUDY_BUDGET,'Study ceiling')
   DEST.write_bytes(data.getvalue());r['native_project']=bind(DEST);r['named_views_preserved']=len(model['views']);r['new_named_views']=3;r['native_feature_count']=len(final['document']['history']['features']);r['native_error_count']=0
   r['run_complete']=True;r['status']='NATIVE CANDIDATE SAVED; verification/assembly HOLD'
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
