"""Regression tests for completed adaptive covers and false native witness placement."""
import unittest
from verify_drive_stack_ds10_travel import gaps
from verify_drive_stack_chassis_complete import valid_coverage
from verify_drive_stack_ds9_hardware import witness_bounds

def sample(x,d,valid=True):
 return {'X_mm':x,'boundary_query_valid':valid,'native_pair':{'interfering':False,'overlap_volume_mm3':0,'minimum_clearance_mm':d}}

class ClosureTests(unittest.TestCase):
 def test_successful_cover_has_no_candidate_interval_key(self):
  rows=[sample(0,4)]
  self.assertTrue(valid_coverage(rows,[-2,1])['qualified'])
  self.assertEqual(gaps(rows),[])
 def test_invalid_large_distance_cannot_hide_actual_gap(self):
  rows=[sample(0,100,False),sample(-2,.1),sample(1,.1)]
  self.assertFalse(valid_coverage(rows,[-2,1])['qualified'])
  missing=gaps(rows)
  self.assertEqual(len(missing),1)
  self.assertLess(missing[0][0],-1.8)
  self.assertGreater(missing[0][1],.8)
 def test_real_misplaced_circle_cannot_match_expected_hardware_extrema(self):
  row={'name':'non-grid witness','kind':'screw','axis':'Y','interval_mm':[10,12],'diameter_mm':4,'x_mm':18.5,'second_center_mm':90.957,'mode':'seated'}
  expected=witness_bounds(row)
  misplaced=[[18,10,88],[22,12,92]] # Observed native snapping to(20,90), not requested(18.5,90.957).
  self.assertFalse(all(abs(misplaced[i][j]-expected[i][j])<.035 for i in range(2)for j in range(3)))

if __name__=='__main__':unittest.main()
