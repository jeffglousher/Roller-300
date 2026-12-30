"""Deliberate rejection cases against the retained K25 project and slice."""
import unittest
from check25 import *

class PlateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(S)as z:
            cls.parts=paths25.separate(z.read('Metadata/plate_1.gcode'))

    def test_wrong_quantity_or_bearing(self):
        keys=[k for n,k,*_ in LAYOUT]
        geometry25.validate_counts(keys)
        for bad in [keys[:-1],keys[:-1]+['bearing1'],keys[:1]+['lid']+keys[2:-1]+['key']]:
            with self.assertRaises(AssertionError):geometry25.validate_counts(bad)

    def test_mixed_temperature(self):
        with self.assertRaises(AssertionError):temperature(b'M140 S70\nM190 S35\nM140 S0\n',70)
        with self.assertRaises(AssertionError):temperature(b'M140 S70\nM140 S0\n',35)

    def test_local_override(self):
        with ZipFile(P)as z:
            cfg=json.loads(z.read(CONF))
            root=ET.fromstring(z.read(META))
        settings(cfg,root)
        ET.SubElement(root.find('object/part'),'metadata',key='sparse_infill_density',value='0%')
        with self.assertRaises(ValueError):settings(cfg,root)

    def test_filled_pin(self):
        n,_,x,y,a=next(row for row in LAYOUT if row[0]=='key-L')
        blocks=self.parts[n].copy()
        paths25.split_pin(blocks,x,y,a)
        blocks[6]+=f'\n; FEATURE: Gap infill\nG0 X{x} Y{y-2}\nG1 X{x} Y{y+2} E0.4\n'
        with self.assertRaises(AssertionError):paths25.split_pin(blocks,x,y,a)

    def test_stalled_threads(self):
        for n,k,x,y,_ in LAYOUT:
            if k not in ('receiver','nut'):continue
            blocks=self.parts[n].copy()
            pitch(blocks,k,x,y)
            j=390 if k=='receiver'else 63
            blocks[j]=blocks[j-1]
            with self.assertRaises(AssertionError):pitch(blocks,k,x,y)

if __name__=='__main__':unittest.main()
