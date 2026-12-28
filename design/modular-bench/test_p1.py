"""Deliberately break the motor, fixture, geometry and support checks in memory."""
import unittest
from check_p1 import *

class TrialRejections(unittest.TestCase):
    def test_missing_m6(self):
        r=get('P1/views')
        r['ids'].pop('axle')
        with self.assertRaises(AssertionError):assembly(r,get('register'))

    def test_shifted_adapter(self):
        r=get('P1/views')
        r['poses']['donor']['bbox_max'][1]+=.1
        with self.assertRaises(AssertionError):assembly(r,get('register'))

    def test_missing_clash(self):
        r=get('fixture-fit')
        row=next(v for v in r['groups'][0]['native_boolean_ledger'] if v['label']=='reject flat seating')
        row['empty_native_topology']=True
        with self.assertRaises(AssertionError):proof(r|dict(files=r['files']|r['stock']),[78])

    def test_stub_versus_short_gauge(self):
        r=get('fit')
        changed=r['files']|r['extra']|dict(stub=partset('receiving')['wheel-end']['step'])
        with self.assertRaises(AssertionError):proof(r|dict(files=changed),[44,6])

    def test_lost_spline_control(self):
        r=get('servo-fit')
        r['groups'][0]['controls'].pop(0)
        with self.assertRaises(AssertionError):proof(r,[42])

    def test_forbidden_supports(self):
        row=get('stub/plate')['plate']
        row['toolpaths']['support_xy_moves']=1
        with self.assertRaises(AssertionError):
            plate(row,'stub',part(),90,load(WORK/'dense.json')['M3']['wheel'])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
