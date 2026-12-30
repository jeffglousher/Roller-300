"""Adversarial checks for mispacked plates, wrong hand, support and ledger drift."""
import unittest
from unittest.mock import patch
import check24 as q
from check24 import D, F, load
from locations24 import perimeter

class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs=q.plates()['plates']
        q.assembly()
        q.ledger(D/'outboard.json','outboard')
    def mutate(self,fn,modify):
        original=q.load
        def changed(path):
            r=original(path)
            if path==D/fn:modify(r)
            return r
        return patch.object(q,'load',changed)

    def test_assembly(self):
        def wrong_hand(r):
            r['body_features'][-1]['rotation']=[0.,0.,0.,1.]
        doc=q.native(q.ref(q.dest))
        wrong_hand(doc)
        with self.assertRaises(AssertionError):q.model_check(doc,q.native(q.old['model']))

    def test_missing_second_center(self):
        plate=q.copy.deepcopy(self.jobs)
        plate['side']['order'].remove('wheel-center')
        with self.assertRaises(AssertionError):q.inventory(plate)

    def test_tpu_swap(self):
        plate=q.copy.deepcopy(self.jobs)
        plate['flex']['order'].reverse()
        with self.assertRaises(AssertionError):q.inventory(plate)

    def test_installed_pin(self):
        plate=q.copy.deepcopy(self.jobs)
        plate['side']['order'].remove('key')
        with self.assertRaises(AssertionError):q.inventory(plate)

    def test_support_in_report(self):
        path=D/'side/verified.json'
        job=load(path)['job']
        job['filaments'][0]['support_g']=.01
        with self.assertRaises(AssertionError):q.plate('side',job,path)

    def test_missing_common(self):
        with self.mutate('scan.json',lambda r:r['rows'].pop(38)):
            with self.assertRaises((AssertionError,ValueError)):q.assembly()

    def test_proxy_must_remain(self):
        with self.mutate('scan.json',lambda r:r.update(flags=[])):
            with self.assertRaises(AssertionError):q.assembly()

    def test_positive_cannot_be_empty(self):
        with self.mutate('outboard.json',lambda r:r['groups'][0]['native_boolean_ledger'][0].update(empty_native_topology=True)):
            with self.assertRaises(AssertionError):q.ledger(D/'outboard.json','outboard')

    def test_ledger_omission(self):
        with self.mutate('outboard.json',lambda r:r['groups'][0]['native_boolean_ledger'].pop()):
            with self.assertRaises(AssertionError):q.ledger(D/'outboard.json','outboard')

    def test_locator_split(self):
        edges=[[-2,1,2,1],[-2,-1,2,-1],[-2,1,-2,-1],[2,-1,2,0],[2,0,2,1]]
        perimeter(edges,0,0,4,2)
        edges[-1][1]=.1
        with self.assertRaises(AssertionError):perimeter(edges,0,0,4,2)

    def test_wrong_archive(self):
        expected=q.bundle(self.jobs)
        data=q.io.BytesIO()
        with q.ZipFile(data,'w')as z:
            for name,v in expected.items():z.writestr(name,v if name!=self.jobs['side']['plate']else b'wrong')
        with q.ZipFile(data)as z:
            with self.assertRaises(AssertionError):q.validate_bundle(z,expected)

if __name__=='__main__':unittest.main()
