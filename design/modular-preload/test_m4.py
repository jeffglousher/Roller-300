"""Reject stale/wrong interpretations independently of the archive checksums."""
from copy import deepcopy
import unittest
from verify import *

class Rejections(unittest.TestCase):
    def test_lost_reversal_intersection(self):
        r=data('axial')
        g=r['groups'][0]
        hit=next(x for x in g['native_boolean_ledger'] if x['label']=='wheel engagement -0.1')
        hit['empty_native_topology']=True
        with self.assertRaises(AssertionError):proof(r,[39,41])

    def test_missing_control(self):
        r=data('coupling')
        r['groups'][0]['controls'].pop(0)
        with self.assertRaises(AssertionError):proof(r,[33,45,20])

    def test_free_shape_used_as_installed(self):
        r=data('axial')
        g=r['groups'][0]
        wrong=next(x for x in g['imports'] if x['role']=='liner_contact')
        wrong['payload_sha256']=r['files']['liner']['sha256']
        with self.assertRaises(AssertionError):proof(r,[39,41])

    def test_hidden_screw_or_width_overrun(self):
        a=data('M4/desktop')
        r=data('M4/views')
        reg=data('register')
        wide=deepcopy(a)
        wide['poses'][str(r['right']['trim.0'])]['bbox_min'][1]=-151
        with self.assertRaises(AssertionError):installed(r,wide,reg)
        r['left']['lug.0']=r['left'].pop('trim.0')
        with self.assertRaises(AssertionError):installed(r,a,reg)

    def test_support_and_pose(self):
        p=data('wheel-d/plates')['plates']['wheel']
        src=partset('wheel-d')['wheel']
        reference=load(WORK/'dense.json')['M3']['wheel']
        for change in [dict(enable_support='1'),dict(orientation='inboard down'),
                       dict(toolpaths=p['toolpaths']|{'support_xy_moves':1})]:
            with self.assertRaises(AssertionError):plate(p|change,'wheel',src,90,reference)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
