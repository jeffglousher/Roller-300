"""Native split-support candidate; preserves DS4 and all historical evidence."""
import json, math, zipfile
from datetime import datetime,timezone
from verify_drive_stack_chassis_complete import *
from native_cad_client import find_base64
from inspect_wheel_mount_local import Inspector
OUT=STUDY/"native-DS5a-split-support-scout.json"
def main():
    need(not OUT.exists(),"Existing scout")
    proof=json.loads((STUDY/"native-DS4-export-handoff.json").read_text())
    r={"run_complete":False,"physical_release":"HOLD","native_boolean_ledger":[],"poses":[],"inputs":[],"design":{"split_Z_mm":83,"lap_X_mm":24,"lap_Y_mm":[105.5,120],"lap_Z_mm":[76,90],"joint_screw_axis_YZ_mm":[112.5,83],"joint_hardware":"two M4x16, two M4 nyloc, four M4 washers; receiving engagement gate"}}
    def save():save_report(r,OUT)
    save()
    try:
      with NativeCadClient(timeout_seconds=300) as c:
        audit=Audit(c,r);audit.metrics()
        parts={}
        for role in ('bearing-housing','candidate-frame'):
          ref=proof['exports'][role]['STEP'];p=bound_path(ref);r['inputs'].append(bind(p));parts[role]=audit.import_step(role,p.read_bytes(),ref)
        housing,frame=parts['bearing-housing'],parts['candidate-frame']
        def box(name,origin,size):return audit.primitive(name,origin,size)
        def combine(target,tool,operation='join',keep=False):
          c.call('solid_combine',{'target_body_id':target,'tool_body_ids':[tool],'operation':operation,'keep_tools':keep});audit.metrics()
        base=audit.copy(housing);upper=audit.copy(housing)
        combine(base,box('DS5 lower split mask',[-40,20,40],[80,120,43]),'intersect')
        combine(upper,box('DS5 upper split mask',[-40,20,83],[80,120,90]),'intersect')
        for sign in (-1,1):
          # Tongues share an intentional planar X contact; no volumetric lap overlap.
          lower_x=24 if sign>0 else -28
          upper_x=20 if sign>0 else -24
          combine(base,box('DS5 base tongue relief'+str(sign),[upper_x,105.5,75.5],[4,14.5,8]),'cut')
          combine(upper,box('DS5 upper tongue relief'+str(sign),[lower_x,105.5,82.5],[4,14.5,8]),'cut')
          combine(base,box('DS5 base lap lug'+str(sign),[lower_x,105.5,76],[4,14.5,14]))
          combine(upper,box('DS5 upper lap lug'+str(sign),[upper_x,105.5,76],[4,14.5,14]))
        a=Inspector(c);a.ids=set(audit.ids)
        drill=a.ring('DS5 cross joint M4 clearance',4.4,0,-40,40,(0,83))
        c.call('solid_move_copy',{'body_ids':[drill],'translation':{'x':0,'y':112.5,'z':0},'rotation':[0,0,-math.sqrt(.5),math.sqrt(.5)],'pivot':{'x':0,'y':0,'z':123},'copy':False});audit.metrics()
        combine(base,drill,'cut',True);combine(upper,drill,'cut',True)
        r['parts']={'mounting-base':base,'bearing-housing':upper,'candidate-frame':frame}
        for role,body in r['parts'].items():
          if role=='candidate-frame':continue
          _,payload=find_base64(c.call('solid_export_step',{'body_ids':[body]}))
          path=STUDY/'native'/('DS5a-'+role+'-scout.step');need(not path.exists(),'Existing export')
          need(sum(p.stat().st_size for p in STUDY.rglob('*') if p.is_file())+len(payload)<STUDY_BUDGET-BUDGET,'Study budget')
          path.write_bytes(payload);r.setdefault('exports',{})[role]=bind(path)
        for role in ('mounting-base','bearing-housing'):
          control=audit.boolean(r['parts'][role],r['parts'][role],'intersect','positive:'+role);need(not control['empty_native_topology'],'Positive failed')
        contact=audit.boolean(base,upper,'intersect','base-upper');r['joint_Common_empty']=contact['empty_native_topology'];save()
        for role,body,offsets in [('mounting-base',base,[[0,0,z]for z in (0,.5,5,20,80,160)]),('bearing-housing',upper,[[0,y,0]for y in (0,.5,5,20,80)])]:
          for offset in offsets:
            before=set(audit.ids);c.call('solid_move_copy',{'body_ids':[body],**IDENTITY,'translation':dict(zip('xyz',offset))});moved,_=audit.added(before)
            common=audit.boolean(moved,frame,'intersect',role+':'+str(offset))
            row={'role':role,'offset_mm':offset,'empty_Common':common['empty_native_topology'],'ledger_id':common['id']};r['poses'].append(row);print(json.dumps(row),flush=True);save()
            if not row['empty_Common']:
              r['rejected_path']=row;break
        r['run_complete']=True;r['status']='SCOUT COMPLETE; continuous motion and populated assembly unqualified'
    except BaseException as e:
      r.update(status='FAILED/INCOMPLETE',failure={'type':type(e).__name__,'message':str(e)[:1600]});raise
    finally:save()
if __name__=='__main__':main()
