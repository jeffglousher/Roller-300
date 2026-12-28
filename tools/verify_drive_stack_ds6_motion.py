"""Continuous DS6 assembly corridors by native containing volumes and monotone floor geometry."""
import json,math
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
OUT=STUDY/'native-DS6-installation-continuous.json'
def main():
 need(not OUT.exists(),'Existing evidence')
 old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text(encoding='utf-8'));scout=json.loads((STUDY/'native-DS6a-service-scout.json').read_text(encoding='utf-8'))
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'checks':[],'inputs':[bind(STUDY/'native-DS6a-service-scout.json')],'path':'Bench preassemble bearing housing, both bearings/caps, spacer, rotating hub and pulley with engaged cap screws. Insert assembled unit axially Y+80 to0. Rails install earlier: from Z+160/Y-75 descend, slide axially toY0 atZ+3.5, then lower vertically to0. Reverse for service. Wheel/skin/ring attach after housing is bolted. Rails require the declared open chassis service state; no retained electronics/input modules credited.'}
 try:
  with NativeCadClient(timeout_seconds=300) as c:
   a=Audit(c,r);a.metrics();author=Inspector(c)
   def imp(role,ref):r['inputs'].append(ref);return a.import_step(role,bound_path(ref).read_bytes(),ref)
   frame=imp('frame',old['exports']['candidate-frame']['STEP'])
   parts={role:imp(role,scout['exports'][role])for role in('bearing-housing','positive-rail','negative-rail')}
   for role in ('wheel-pulley','rotating-hub','inner-spacer','inboard-housing-cap','outboard-housing-cap','bearing-reference-1','bearing-reference-2'):parts[role]=imp(role,old['exports'][role]['STEP'])
   def box(label,origin,size):
    b=a.primitive(label,[0,0,0],size);c.call('solid_move_copy',{'body_ids':[b],**IDENTITY,'translation':dict(zip('xyz',origin)),'copy':False});a.metrics();return b
   def ring(label,od,inner,lo,hi):
    author.ids=set(a.ids);b=author.ring(label,od,inner,lo,hi);a.metrics();return b
   def check(source,tool,operation,label,empty=True):
    row=a.boolean(source,tool,operation,label);r['checks'].append({'label':label,'ledger_id':row['id'],'expected_empty':empty,'pass':row['empty_native_topology']is empty});save_report(r,OUT);need(row['empty_native_topology']is empty,'Failed continuous certificate:'+label);return row
   # Filled supersets of the complete populated housing throughout Y0..80.
   cyl=ring('DS6 full axial corridor R32',64,0,65,230)
   legs=[box('DS6 leg swept box'+str(x),[x,90.5,62],[8,100,51])for x in(-28,20)]
   outside=box('DS6 entirely outboard swept region',[-130,105.5,-10],[260,140,270])
   for mask in [cyl,*legs,outside]:
    check(mask,mask,'intersect','positive corridor '+str(mask),False);check(mask,frame,'intersect','corridor frame '+str(mask))
   for role,body in parts.items():
    if role.endswith('-rail'):continue
    rest=a.copy(body)
    for mask in [cyl,*legs,outside]:
     c.call('solid_combine',{'target_body_id':rest,'tool_body_ids':[mask],'operation':'cut','keep_tools':True});a.metrics()
    # Native topology from an unconditional self Common confirms the remainder is empty.
    check(rest,rest,'intersect','source coverage:'+role)
   r['populated_housing_axial_interval_mm']=[0,80];r['populated_housing_frame_continuously_clear']=True
   # The rails remain inside the native R76 free cylinder as Z rises0..14 (<axisZ123).
   free=ring('DS6 frame free cylinder R76',152,0,-200,200)
   for role in ('positive-rail','negative-rail'):
    body=parts[role];metric=a.metrics()[body];low,high=metric['bbox_min'],metric['bbox_max']
    check(body,body,'intersect','positive '+role,False);check(body,free,'cut','rail within R76:'+role)
    need(high[2]+14<123 and low[2]+3.5>50,'Monotone cylinder/pad vertical bounds')
    x0,x1=low[0],high[0]
    # Every frame intrusion into the free cylinder in the entire low rail route must be belowZ50.
    clip=box('DS6 low route clip '+role,[x0,-29,0],[x1-x0,128,77.5])
    intrusions=a.boolean(frame,free,'intersect','frame intrusions '+role)['scratch_body_id']
    intrusions=a.boolean(intrusions,clip,'intersect','frame intrusions clip '+role)['scratch_body_id']
    above=box('DS6 intrusion upper rejection '+role,[x0,-29,50.0001],[x1-x0,128,28])
    check(intrusions,above,'intersect','no frame above pad plane:'+role)
    # All rail points within the mounting pad's vertical footprint start above its plane.
    for y in(57.5,92.5):
     author.ids=set(a.ids)
     from refine_indoor_wheel import cylinder_z
     pad=cylinder_z(author,'DS6 pad lower halfspace '+role+str(y),14,-10,50,19 if role=='positive-rail'else-19,y);a.metrics()
     check(body,pad,'intersect','rail above pad:'+role+str(y))
    # After shiftingY-75 and rising14, this conservative box covers the remaining complete lift.
    sweep=box('DS6 final lift swept box '+role,[low[0],low[1]-75,low[2]+14],[high[0]-low[0],high[1]-low[1],high[2]+160-low[2]-14])
    check(sweep,frame,'intersect','full remaining lift:'+role)
   r['rails_continuous_frame_route']=True
   r['run_complete']=True;r['status']='CONTINUOUS FRAME CORRIDORS CERTIFIED; housing/rail joint contact and retained equipment/hardware still separate'
  need(all(sha(ROOT[x['path']])==x['sha256']for x in r['inputs']),'Sources changed')
 except BaseException as e:r['status']='FAILED/INCOMPLETE';r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
