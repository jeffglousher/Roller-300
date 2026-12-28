import unittest
from copy import deepcopy
from verify_drive_stack_ds8 import validate_pair_history
class HistoryTests(unittest.TestCase):
 def doc(self):
  return {'rollback_index':4,'features':[{'id':i+1,'kind':kind,'status':{'state':'ok'},'suppressed':False}for i,kind in enumerate(['import_step','import_step','move_copy','combine'])]}
 def test_complete(self):self.assertEqual(validate_pair_history(self.doc(),0,1)['feature_count'],4)
 def test_extra_sketch_cannot_replace_accounted_row(self):
  d=self.doc();d['features'][0]['kind']='sketch'
  with self.assertRaises(RuntimeError):validate_pair_history(d,0,1)
 def test_duplicate_id_rejected(self):
  d=self.doc();d['features'][1]['id']=1
  with self.assertRaises(RuntimeError):validate_pair_history(d,0,1)
 def test_rollback_and_suppression_rejected(self):
  for field in ['rollback','suppressed']:
   d=self.doc()
   if field=='rollback':d['rollback_index']=3
   else:d['features'][0]['suppressed']=True
   with self.subTest(field=field),self.assertRaises(RuntimeError):validate_pair_history(d,0,1)
if __name__=='__main__':unittest.main()
