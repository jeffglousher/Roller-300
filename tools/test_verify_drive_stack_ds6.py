import unittest
from verify_drive_stack_ds6 import validate_selection,ROLES
class SelectionTests(unittest.TestCase):
 def setUp(self):self.parts={r:i+1 for i,r in enumerate((*ROLES,'positive-rail','negative-rail','candidate-frame'))}
 def test_exact_scope(self):
  roles=validate_selection(self.parts)
  self.assertEqual(len(roles),13)
  self.assertEqual(2*len(roles)*39+2*len(roles)+39+len(roles)*(len(roles)-1)//2+len(roles)**2,1326)
  self.assertEqual((2*len(roles)+1)*28,756)
 def test_missing_rail_cannot_shrink_certificate(self):
  del self.parts['positive-rail']
  with self.assertRaisesRegex(RuntimeError,'Incomplete'):validate_selection(self.parts)
 def test_duplicate_body_cannot_cover_two_roles(self):
  self.parts['positive-rail']=self.parts['negative-rail']
  with self.assertRaisesRegex(RuntimeError,'Duplicate'):validate_selection(self.parts)
if __name__=='__main__':unittest.main()
