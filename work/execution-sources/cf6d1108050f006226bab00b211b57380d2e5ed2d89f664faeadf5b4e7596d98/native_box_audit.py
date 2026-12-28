"""Audited zero-origin native boxes translated exactly; avoids installed rectangle corner lookup defects."""
from copy import deepcopy
from verify_drive_stack_chassis_complete import Audit,IDENTITY,need,active_feature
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
   self.mask_calls=[{**row,'origin_mm':[0,0,0]}for row in original]
   known.update(super().attach_actual_history(view))
  finally:self.mask_calls=original
  for receipt,row in zip(self.record['actual_filled_box_receipts'],original):
   receipt['construction_origin_mm']=[0,0,0];receipt['origin_mm']=row['origin_mm'];receipt['construction_basis']=receipt.pop('world_basis');receipt['actual_world_placement']=placements[row['body_id']]
  return known
