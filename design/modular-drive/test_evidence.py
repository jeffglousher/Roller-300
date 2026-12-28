"""Counterexamples for the native evidence checks. No external jobs or writes."""
import copy
import unittest
from validate import HERE,load,parts,check_ledger,check_plate

class Rejections(unittest.TestCase):
    def test_omitted_check_and_spurious_empty(self):
        group=load(HERE/'gauge.json')['contexts'][0]
        self.assertEqual(check_ledger(group,49),[])
        for kind in ('ledger','id','empty','control','copy'):
            with self.subTest(kind=kind),self.assertRaises(AssertionError):
                c=copy.deepcopy(group)
                rows=c['native_boolean_ledger']
                if kind=='ledger':rows.pop()
                if kind=='id':rows[2]['id']=1
                if kind=='empty':rows[0]['empty_native_topology']=True
                if kind=='control':c['checks'][rows[0]['label']]['passed']=False
                if kind=='copy':rows[0]['scratch_body_id']=rows[0]['source_body_id']
                check_ledger(c,49)

    def test_support_orientation_and_wrong_mesh(self):
        src=parts(['wheel-f'])['wheel']
        row=load(HERE/'final-wheel/results.json')['plates']['wheel']
        for kind in ('moves','mesh','pose','flag'):
            with self.subTest(kind=kind),self.assertRaises(AssertionError):
                d=copy.deepcopy(row)
                if kind=='moves':d['toolpaths']['support_xy_moves']=1
                if kind=='mesh':d['source_sha256']='0'*64
                if kind=='pose':d['orientation']='inboard down'
                if kind=='flag':d['toolpaths']['flagged_layers']={}
                check_plate(d,src,{'Overhang wall':[172]})

if __name__=='__main__':unittest.main()
