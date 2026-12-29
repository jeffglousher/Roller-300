"""Reject corrupted evidence without modifying any saved receipt."""
import unittest
from unittest.mock import patch
import verify10 as v

class Reject(unittest.TestCase):
    def reject(self,name,change,check):
        real=v.data
        d=real(name)
        change(d)
        with patch.object(v,'data',side_effect=lambda k:d if k==name else real(k)):
            with self.assertRaises(AssertionError):check()
    def test_no_release(self):
        self.reject('lock-proof',lambda d:d['groups'][0]['native_boolean_ledger'].pop(-2),v.locks)
    def test_false_catch(self):
        self.reject('lock-proof',lambda d:d['groups'][0]['controls'].pop(10),v.locks)
    def test_fork(self):
        self.reject('push-proof',lambda d:d['groups'][0]['expect_empty'].update({'covers tool':False}),v.locks)
    def test_wrong_nut(self):
        self.reject('drive-proof',lambda d:d['files'].update(nut=d['files']['old-nut']),v.drive)
    def test_unsafe_margin(self):
        self.reject('travel',lambda d:d.update(return_margin=.001),v.locks)
    def test_shoulder(self):
        self.reject('stack-proof',lambda d:d['groups'][0]['controls'].pop(),v.fits)
    def test_bearing(self):
        def change(d):d['poses'][str(d['right']['bearing1'])]['bbox_min'][1]+=.2
        self.reject('review/views',change,v.models)
    def test_outer(self):
        self.reject('review/views',lambda d:d['files'].update(outer=v.selected7()['outer']),v.models)
    def test_supports(self):
        self.reject('print/plates',lambda d:d['plates']['02-stack']['toolpaths'].update(support_xy_moves=2),v.plates)
    def test_gap(self):
        self.reject('print/plates',lambda d:d['plates']['01-release']['checks']['leg_paths'][7].update(half_gap=.2),v.plates)
    def test_swapped_plate(self):
        self.reject('print/plates',lambda d:d['plates']['01-release'].update(project=d['plates']['nut']['project']),v.plates)
    def test_lift(self):
        self.reject('drive-proof',lambda d:d['groups'][-1]['expect_empty'].update({'thread 0.12':False}),v.drive)
    def test_moved_coupon(self):
        def change(d):d['plates']['02-stack']['geometry']['normal_parts'][0]['placed_xyz_bounds_mm'][2][0]+=1
        self.reject('print/plates',change,v.plates)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
