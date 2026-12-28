"""Audited zero-origin native boxes translated exactly; avoids installed rectangle corner lookup defects."""
from copy import deepcopy
from verify_drive_stack_chassis_complete import Audit,IDENTITY,need,active_feature,ROUNDING_GUARD
class NativeBoxAudit(Audit):
 def primitive(self,label,origin,size):
  body=super().primitive(label,[0,0,0],size)
  self.client.call('solid_move_copy',{'body_ids':[body],**IDENTITY,'translation':dict(zip('xyz',origin)),'copy':False})
  self.metrics();self.mask_calls[-1]['origin_mm']=list(origin);return body
 def attach_actual_history(self,final):
  view=deepcopy(final);placements={};known=set()
  for row in self.mask_calls:
   body=row['body_id'];found=[f for f in final['body_features']if f['type']=='move_copy'and f['body_ids']==[body]and f['copy']is False]
   need(len(found)==1,'Missing or duplicate mask placement')
   move=found[0];expected={'body_ids':[body],**IDENTITY,'translation':dict(zip('xyz',row['origin_mm'])),'copy':False,'result_body_ids':[body]}
   need(all(move.get(k)==v for k,v in expected.items()),'Native mask world placement differs')
   active_feature(final,move['feature_id'],'move_copy');placements[body]=move;known.add(move['feature_id'])
  view['body_features']=[f for f in view['body_features']if f['feature_id']not in known]
  original=self.mask_calls
  try:
   self.mask_calls=[]
   known.update(super().attach_actual_history(view))
  finally:self.mask_calls=original
  receipts=[]
  for row in original:
   body=row['body_id'];exts=[e for e in final['extrudes']if e.get('new_body_ids')==[body]];need(len(exts)==1,'Mask extrusion ambiguous');ext=exts[0]
   need(ext['operation']=='new_body'and ext['profile_indices']==[0]and ext['extent']=={'type':'distance','distance':row['size_mm'][2]}and ext['taper_angle_deg']==0 and ext['flip']is False and ext['target_body_ids']==[]and ext.get('source_face')is None,'Unexpected mask extrusion')
   sketches=[v for v in final['sketches']if v['name']==ext['sketch_name']];need(len(sketches)==1,'Mask sketch ambiguous');sketch=sketches[0]
   need(sketch['plane']=={'type':'origin_plane','plane':'xy'}and sketch['basis']=={'origin':[0,0,0],'u':[1,0,0],'v':[0,1,0],'normal':[0,0,1]},'Unexpected mask basis')
   entities=dict(sketch['snapshot']['entities']);points={i:(e['position']['x'],e['position']['y'])for i,e in entities.items()if e['type']=='point'};lines=[e for e in entities.values()if e['type']!='point'];need(len(entities)==8 and len(points)==4 and len(lines)==4 and all(e['type']=='line'for e in lines),'Unexpected mask profile entities')
   dx,dy,dz=row['size_mm'];ideal=[(0,0),(dx,0),(dx,dy),(0,dy)];ordered=[]
   for corner in ideal:
    found=[p for p in points.values()if all(abs(p[j]-corner[j])<=ROUNDING_GUARD for j in range(2))];need(len(found)==1,'Mask request corner differs');ordered.append(found[0])
   need(len(set(ordered))==4,'Mask corners not distinct')
   edges={frozenset((points[e['start']],points[e['end']]))for e in lines};need(edges=={frozenset((ordered[i],ordered[(i+1)%4]))for i in range(4)},'Mask profile is not closed in expected order')
   crosses=[(ordered[(i+1)%4][0]-ordered[i][0])*(ordered[(i+2)%4][1]-ordered[(i+1)%4][1])-(ordered[(i+1)%4][1]-ordered[i][1])*(ordered[(i+2)%4][0]-ordered[(i+1)%4][0])for i in range(4)];need(all(v>0 for v in crosses),'Mask polygon not convex')
   for f in final['body_features']:
    need(f.get('target_body_id')!=body,'Mask modified by Boolean')
    if body in f.get('body_ids',[])and f['feature_id']not in known:
     need(f['type']=='move_copy'and f['copy']is True and all(f.get(k)==v for k,v in IDENTITY.items()),'Unaccounted mask mutation')
   active_feature(final,ext['feature_id'],'extrude');active_feature(final,sketch['feature_id'],'sketch')
   o=row['origin_mm'];bounds={'min':[min(p[0]for p in ordered)+o[0]-ROUNDING_GUARD,min(p[1]for p in ordered)+o[1]-ROUNDING_GUARD,o[2]-ROUNDING_GUARD],'max':[max(p[0]for p in ordered)+o[0]+ROUNDING_GUARD,max(p[1]for p in ordered)+o[1]+ROUNDING_GUARD,o[2]+dz+ROUNDING_GUARD]}
   receipts.append({**row,'actual_sketch_feature_id':sketch['feature_id'],'actual_extrude':ext,'actual_datum':None,'actual_world_placement':placements[body],'actual_profile_vertices_XY_mm':ordered,'certified_world_containing_box':bounds,'guard_mm':ROUNDING_GUARD,'filled_convex_prism_proved':True})
  self.record['actual_filled_box_receipts']=receipts
  for enclosure in self.record.get('native_enclosures',[]):
   mask=next(x for x in receipts if x['body_id']==enclosure['mask_body_id']);enclosure['requested_box']=enclosure['box'];enclosure['box']=mask['certified_world_containing_box']
   if enclosure['enclosure_certified']:self.boxes[enclosure['body_id']]=enclosure['box']
  return known
