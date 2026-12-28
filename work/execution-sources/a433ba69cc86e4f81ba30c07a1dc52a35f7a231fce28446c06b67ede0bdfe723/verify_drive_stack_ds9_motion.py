"""Continuous DS9 assembly corridors by native containing volumes and monotone floor geometry."""
import json,math,zlib,base64
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from native_reference_payload import read_reference
OUT=STUDY/'native-DS9-installation-continuous.r5.json'
def main():
 need(not OUT.exists(),'Existing evidence')
 old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text(encoding='utf-8'));scout=json.loads((STUDY/'native-DS9b-joint-hardware-scout.json').read_text(encoding='utf-8')); housing=json.loads((STUDY/'native-DS8b-service-scout.json').read_text(encoding='utf-8'))
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'checks':[],'inputs':[bind(STUDY/'native-DS9b-joint-hardware-scout.json'),bind(STUDY/'native-DS8b-service-scout.json'),bind(__file__),bind(ROOT/'tools/native_reference_payload.py'),bind(ROOT/'tools/verify_drive_stack_chassis_complete.py'),bind(ROOT/'tools/inspect_wheel_mount_local.py')],'path':'Bench preassemble bearing housing, both bearings/caps, spacer, rotating hub and pulley with engaged cap screws. Insert assembled unit axially Y+80 to0. Rails install earlier: after initial Z+3.5 lift, translateY-79.75, translateX toward the centre by24mm, then lift toZ+160. Reverse for installation. Reverse for service. Wheel/skin/ring attach after housing is bolted. Rails require the declared open chassis service state; no retained electronics/input modules credited.'}
 try:
  for side in ('left','right'):
   with NativeCadClient(timeout_seconds=300) as c:
    a=Audit(c,r);a.metrics();author=Inspector(c)
    def imp(role,ref):r['inputs'].append(ref);return a.import_step(role,read_reference(ref),ref)
    frame=imp('frame',old['exports']['candidate-frame']['STEP'])
    if side=='right':
     original=frame;frame=a.copy(frame,mirror=True);r.setdefault('actual_frame_mirrors',[]).append({'source_body_id':original,'result_body_id':frame,'side':side,'rotation':[0,0,1,0],'pivot':[0,0,123]})
    parts={'bearing-housing':imp('bearing-housing',housing['exports']['bearing-housing'])};parts.update({role:imp(role,scout['exports'][role]['STEP'])for role in('positive-rail','negative-rail')})
    for role in ('wheel-pulley','rotating-hub','inner-spacer','inboard-housing-cap','outboard-housing-cap','bearing-reference-1','bearing-reference-2'):parts[role]=imp(role,old['exports'][role]['STEP'])
    source_prefix=json.loads(c.call('cad_project_model',{})['value']);source_ids=set(parts.values())|{frame}
    def box(label,origin,size):
     b=a.primitive(label,[0,0,0],size);c.call('solid_move_copy',{'body_ids':[b],**IDENTITY,'translation':dict(zip('xyz',origin)),'copy':False});a.metrics();return b
    def ring(label,od,inner,lo,hi):
     author.ids=set(a.ids);b=author.ring(label,od,inner,lo,hi);a.metrics();return b
    def check(source,tool,operation,label,empty=True):
     label=side+':'+label;row=a.boolean(source,tool,operation,label);r['checks'].append({'label':label,'ledger_id':row['id'],'expected_empty':empty,'pass':row['empty_native_topology']is empty});save_report(r,OUT);need(row['empty_native_topology']is empty,'Failed continuous certificate:'+label);return row
    check(frame,frame,'intersect','actual frame positive control',False)
    far=box('DS9 disjoint negative control',[2000,2000,2000],[1,1,1]);check(far,frame,'intersect','disjoint negative control')
    # Filled supersets of the complete populated housing throughout Y0..80.
    cyl=ring('DS9 pulley axial corridor R25',50,0,60,230)
    rear=ring('DS9 housing axial corridor R32',64,0,90.3,230)
    legs=[box('DS9 leg swept box'+str(x),[x,90.5,62],[8,110,51])for x in(-28,20)]
    outside=box('DS9 entirely outboard swept region',[-130,105.5,-10],[260,140,270])
    for mask in [cyl,rear,*legs,outside]:
     check(mask,mask,'intersect','positive corridor '+str(mask),False);check(mask,frame,'intersect','corridor frame '+str(mask))
    coverage=a.copy(cyl)
    for mask in [rear,*legs,outside]:
     c.call('solid_combine',{'target_body_id':coverage,'tool_body_ids':[mask],'operation':'join','keep_tools':True});a.metrics()
    for role,body in parts.items():
     if role.endswith('-rail'):continue
     check(body,body,'intersect','positive source:'+role,False)
     check(body,coverage,'cut','source coverage:'+role)
    r['populated_housing_axial_interval_mm']=[0,80];r['populated_housing_frame_continuously_clear']=True
    # The exact floor annulus is handled by monotone radial motion toward its axis.
    free=ring('DS9 free cylinder R76',152,0,-200,200)
    floor=ring('DS9 native floor shell cover',160,152,-105,105)
    remainder=a.boolean(frame,floor,'cut','frame without floor shell')['scratch_body_id']
    for role in ('positive-rail','negative-rail'):
     body=parts[role];metric=a.metrics()[body];low,high=metric['bbox_min'],metric['bbox_max']
     check(body,body,'intersect','positive '+role,False)
     # Only the two flat-pad toes start outside the cylindrical free region.
     toes=a.boolean(body,free,'cut','initial toes outside R76:'+role)['scratch_body_id']
     wells=[]
     from refine_indoor_wheel import cylinder_z
     for yy in (57.5,92.5):
      author.ids=set(a.ids);well=cylinder_z(author,'DS9 initial toe lift corridor '+role+str(yy),14,50,56,19 if role=='positive-rail'else-19,yy);a.metrics();wells.append(well)
      check(well,well,'intersect','toe corridor positive:'+role+str(yy),False)
      check(well,frame,'intersect','entire toe lift corridor:'+role+str(yy))
     well_union=a.copy(wells[0]);c.call('solid_combine',{'target_body_id':well_union,'tool_body_ids':[wells[1]],'operation':'join','keep_tools':True});a.metrics()
     check(toes,well_union,'cut','outside-cylinder toes covered by vertical free wells:'+role)
     toe_metric=a.metrics()[toes]
     if toe_metric['bbox_min'] is not None:need(toe_metric['bbox_min'][2]>=50 and toe_metric['bbox_max'][2]+3.5<=56,'Toe lift leaves certified wells')
     raised=a.copy(body);c.call('solid_move_copy',{'body_ids':[raised],**IDENTITY,'translation':{'x':0,'y':0,'z':3.5},'copy':False});a.metrics()
     check(raised,free,'cut','rail entirely within R76 after initial lift:'+role)
     need(high[2]+14<123 and low[2]+3.5>50,'Monotone cylinder/pad bounds')
     shift=-24 if role=='positive-rail'else 24
     x0,x1=min(low[0],low[0]+shift),max(high[0],high[0]+shift)
     centered=a.copy(raised);c.call('solid_move_copy',{'body_ids':[centered],**IDENTITY,'translation':{'x':shift,'y':-79.75,'z':0},'copy':False});a.metrics();check(centered,free,'cut','centered rail within convex free cylinder:'+role)
     clip=box('DS9 entire low route clip '+role,[math.floor(x0)-1,-30,0],[math.ceil(x1)-math.floor(x0)+2,140,78])
     intrusions=a.boolean(remainder,clip,'intersect','remaining low frame '+role)['scratch_body_id']
     pads=[]
     for pad_x,y in ((-19,57.5),(19,57.5),(-19,92.5),(19,92.5)):
      author.ids=set(a.ids)
      from refine_indoor_wheel import cylinder_z
      pad=cylinder_z(author,'DS9 pad plane envelope '+role+str(pad_x)+':'+str(y),14,-10,50,pad_x,y);a.metrics();pads.append(pad)
      row=a.boolean(body,pad,'intersect','rail above pad:'+role+str(y))
      if not row['empty_native_topology']:
       m=row['result_metrics'];need(m['bbox_min'][2]==50 and m['bbox_max'][2]==50,'Rail enters pad halfspace')
      r['checks'].append({'label':'rail above pad:'+role+str(y),'ledger_id':row['id'],'pass':True,'contact_policy':'Only an exact Z50 planar seating contact may separate under positiveZ lift.'})
     pad_union=a.copy(pads[0]);c.call('solid_combine',{'target_body_id':pad_union,'tool_body_ids':pads[1:],'operation':'join','keep_tools':True});a.metrics()
     check(intrusions,pad_union,'cut','all remaining low obstacles are below flat pad planes:'+role)
     sweep=box('DS9 full final lift swept box '+role,[math.floor(low[0]+shift)-1,-30,math.floor(low[2]+3.5)],[math.ceil(high[0]+shift)-math.floor(low[0]+shift)+2,60,math.ceil(high[2]+160)-math.floor(low[2]+3.5)])
     check(sweep,frame,'intersect','complete remaining lift:'+role)
    r['rails_continuous_frame_route']=True
    final=json.loads(c.call('cad_project_model',{})['value']);need(all(final[k][:len(source_prefix[k])]==source_prefix[k]for k in GEOMETRY),'Native source prefix changed')
    for f in final['body_features'][len(source_prefix['body_features']):]:
     need(f.get('target_body_id')not in source_ids,'Service inspection mutated source')
     if source_ids.intersection(f.get('body_ids',[])):need(f['type']=='move_copy'and f['copy']is True,'Service inspection moved source')
    for e in final['extrudes'][len(source_prefix['extrudes']):]:need(not source_ids.intersection(e.get('target_body_ids',[])),'Service inspection extruded into source')
    history=final['document']['history'];features=history['features'];accounted={}
    for table in GEOMETRY:
     for entry in final[table]:
      fid=entry['feature_id'];need(fid not in accounted,'Duplicate native geometry history entry');accounted[fid]=entry['type']if table=='body_features'else {'sketches':'sketch','extrudes':'extrude','datum_planes':'datum_plane'}.get(table,table[:-1])
    need(set(accounted)=={f['id']for f in features}and len(features)==len(accounted)and history['rollback_index']==len(features)and all(f['kind']==accounted[f['id']]and f['status']['state']=='ok'and f['suppressed']is False for f in features),'Unaccounted service history')
    geometry={k:final[k]for k in GEOMETRY}
    geometry['body_features']=[{k:v for k,v in f.items()if k!='data_base64'}|({'data_base64_decoded_sha256':digest(base64.b64decode(f['data_base64']))}if 'data_base64'in f else {})for f in geometry['body_features']]
    packed=zlib.compress(canonical_json({'geometry':geometry,'history':history}),9)
    r.setdefault('native_construction_receipts_by_side',{})[side]={'all_sketches_datums_and_history_accounted':True,'source_prefix_preserved':True,'geometry_history_zlib_base64':base64.b64encode(packed).decode(),'uncompressed_sha256':digest(zlib.decompress(packed))}
    r.setdefault('native_history_sha256_by_side',{})[side]=digest(canonical_json(final['document']['history']['features']));r['native_error_count']=c.call('cad_compare_solids',{})['error_count'];need(r['native_error_count']==0,'Native errors')
    r.setdefault('completed_sides',[]).append(side);r['run_complete']=r['completed_sides']==['left','right'];r['status']='CONTINUOUS FRAME CORRIDORS CERTIFIED; joint hardware and retained equipment remain separately scoped'
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Sources changed')
 except BaseException as e:r['status']='FAILED/INCOMPLETE';r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
