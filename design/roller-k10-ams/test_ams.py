"""Offline negative checks against the actual sliced jobs."""
import unittest
from audit import *

class Reject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(D/'plates/01-K10-PETG.gcode.3mf')as z:
            cls.plate=ET.fromstring(z.read('Metadata/slice_info.config')).find('plate')
            cls.gcode=z.read('Metadata/plate_1.gcode')
        with ZipFile(D/'plates/02-K10-TPU.gcode.3mf')as z:
            cls.tpu=ET.fromstring(z.read('Metadata/slice_info.config')).find('plate')
            cls.blue=z.read('Metadata/plate_1.gcode')
    def reject(self,old,new):
        self.assertIn(old,self.gcode)
        with self.assertRaises(AssertionError):sequence(self.gcode.replace(old,new,1),PETG,self.plate,[1,2,3])
    def test_wrong_color(self):
        self.reject(b'\nT1 H-1',b'\nT0 H-1')
    def test_out_of_order(self):
        self.reject(b'; OBJECT_ID: 8',b'; OBJECT_ID: 9')
    def test_excess_purge(self):
        prefix=b'\nM620.10 A1 F374.174 L'
        self.reject(prefix+b'149.671 ',prefix+b'149671 ')
    def test_tpu_wrong_bed(self):
        with self.assertRaises(AssertionError):
            sequence(self.blue.replace(b'M140 S35',b'M140 S70'),TPU,self.tpu,[4])
    def test_fused_pin(self):
        self.reject(b'G1 X7.164 Y242.686 E.02006',b'G1 X7.164 Y246.5 E.02006')
    def test_support(self):
        with self.assertRaises(AssertionError):
            sequence(self.blue.replace(b'; FEATURE: Outer wall',b'; FEATURE: Support'),TPU,self.tpu,[4])

if __name__=='__main__':unittest.main()
