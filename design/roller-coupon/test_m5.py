"""Fault injections for the M5 offline acceptance checks."""
import copy
import unittest
from unittest.mock import patch
import check_m5 as verify

class Acceptance(unittest.TestCase):
    def reject(self,document,change,fn):
        path=verify.C/document
        d=copy.deepcopy(verify.load(path))
        change(d)
        load=verify.load
        with patch.object(verify,'load',side_effect=lambda p:d if p==path else load(p)):
            with self.assertRaises(AssertionError):fn()

    def test_control_cannot_go_empty(self):
        self.reject('seats.json',lambda d:d['groups'][0]['native_boolean_ledger'][0].update(empty_native_topology=True),verify.check_fit)

    def test_misplaced_collision(self):
        def move(d):
            row,=[v for v in d['groups'][0]['native_boolean_ledger']if v['label']=='guide pass axle']
            row['result_metrics']['bbox_min'][1]=90
        self.reject('travel.json',move,verify.check_fit)

    def test_missing_retention(self):
        self.reject('staged.json',lambda d:d['groups'][0]['expect_empty'].update({'retained center cannot leave':True}),verify.check_fit)

    def test_cannot_pass_with_replaced_model(self):
        self.reject('M5/reopen.json',lambda d:d['model'].update(sha256='0'*64),verify.assembly)

    def test_infill_walls_and_support(self):
        p=verify.load(verify.C/'samples/plates.json')['plates']['frame-coupon']
        v=verify.accepted()['frame-coupon']
        verify.validate_profile(p,v)
        for k,value in [('sparse_infill_density','100%'),('wall_loops','90'),('enable_support','1')]:
            with self.subTest(k=k),self.assertRaises(AssertionError):
                verify.validate_profile(dict(p,applied=p['applied']|{k:value}),v)
        with self.assertRaises(AssertionError):
            verify.validate_profile(dict(p,toolpaths=p['toolpaths']|{'support_xy_moves':1}),v)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
