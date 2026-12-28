from copy import deepcopy
import unittest
from native_box_audit import NativeBoxAudit
from verify_drive_stack_chassis_complete import IDENTITY,exact_suffix_accounting

def fixture():
 corners=[(0,0),(2,0),(2,3),(0,3)];points=[[i+1,{'type':'point','position':{'x':p[0],'y':p[1]}}]for i,p in enumerate(corners)];lines=[[i+5,{'type':'line','start':i+1,'end':(i+1)%4+1}]for i in range(4)]
 features=[{'id':i+1,'kind':kind,'suppressed':False,'status':{'state':'ok'}}for i,kind in enumerate(['sketch','extrude','move_copy'])]
 model={'document':{'history':{'features':features,'rollback_index':3}},'body_features':[{'type':'move_copy','feature_id':3,'body_ids':[70],**IDENTITY,'copy':False,'translation':{'x':-3,'y':10,'z':15},'result_body_ids':[70]}],'sketches':[{'feature_id':1,'name':'mask','basis':{'origin':[0,0,0],'u':[1,0,0],'v':[0,1,0],'normal':[0,0,1]},'plane':{'type':'origin_plane','plane':'xy'},'snapshot':{'entities':points+lines}}],'extrudes':[{'feature_id':2,'sketch_name':'mask','new_body_ids':[70],'operation':'new_body','profile_indices':[0],'extent':{'type':'distance','distance':4},'taper_angle_deg':0,'flip':False,'target_body_ids':[],'source_face':None}],'datum_planes':[]}
 a=NativeBoxAudit(None,{'native_boolean_ledger':[]});a.mask_calls=[{'body_id':70,'origin_mm':[-3,10,15],'size_mm':[2,3,4]}]
 return a,model
class NativeBoxTests(unittest.TestCase):
 def test_exact_translation_and_full_history(self):
  a,m=fixture();known=a.attach_actual_history(m);empty={k:[]for k in('body_features','extrudes','sketches','datum_planes')};empty['document']={'history':{'features':[],'rollback_index':0}};exact_suffix_accounting(empty,m,known,a.record['actual_filled_box_receipts'])
 def test_roundoff_is_enclosed_without_snapping_native_points(self):
  a,m=fixture();m['sketches'][0]['snapshot']['entities'][1][1]['position']['x']+=1e-12;a.attach_actual_history(m);r=a.record['actual_filled_box_receipts'][0]
  self.assertGreater(r['actual_profile_vertices_XY_mm'][1][0],2)
  self.assertGreater(r['certified_world_containing_box']['max'][0],-1)
 def test_changed_world_placement_rejected(self):
  a,m=fixture();m['body_features'][0]['translation']['x']+=1
  with self.assertRaises(RuntimeError):a.attach_actual_history(m)
 def test_distorted_profile_and_taper_rejected(self):
  for kind in('corner','taper'):
   a,m=fixture()
   if kind=='corner':m['sketches'][0]['snapshot']['entities'][1][1]['position']['x']+=.1
   else:m['extrudes'][0]['taper_angle_deg']=1
   with self.subTest(kind=kind),self.assertRaises(RuntimeError):a.attach_actual_history(m)
if __name__=='__main__':unittest.main()
