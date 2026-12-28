"""Reject mutated execution inputs and altered native service mask geometry."""
import base64,hashlib,json,tempfile,unittest,zlib
from pathlib import Path
from validate_drive_stack_ds10 import Reader,audit_service_geometry

class CustodyTests(unittest.TestCase):
 def test_changed_tool_requires_exact_frozen_execution_source(self):
  with tempfile.TemporaryDirectory()as temp:
   root=Path(temp);(root/'tools').mkdir();(root/'tools/a.py').write_bytes(b'changed');old=b'executed';ref={'path':'tools/a.py','sha256':hashlib.sha256(old).hexdigest(),'bytes':len(old)}
   with self.assertRaises(OSError):Reader(root).read(ref)
   snapshot=root/'work/execution-sources'/ref['sha256'];snapshot.mkdir(parents=True);(snapshot/'a.py').write_bytes(old)
   self.assertEqual(Reader(root).read(ref),old)
   (snapshot/'a.py').write_bytes(b'altered')
   with self.assertRaises(ValueError):Reader(root).read(ref)
 def test_changed_non_tool_cannot_be_hidden_by_snapshot(self):
  with tempfile.TemporaryDirectory()as temp:
   root=Path(temp);(root/'model.step').write_bytes(b'changed')
   with self.assertRaises(ValueError):Reader(root).read({'path':'model.step','sha256':'0'*64})
 def test_path_escape_rejected(self):
  with tempfile.TemporaryDirectory()as temp:
   with self.assertRaises(ValueError):Reader(temp).read({'path':'../outside','sha256':'0'*64})
 def receipt(self,center):
  geometry={'sketches':[{'name':'mask','snapshot':{'entities':[[1,{'type':'circle','center':center,'radius':25}]]}}],'extrudes':[{'new_body_ids':[3],'sketch_name':'mask','operation':'new_body','target_body_ids':[],'extent':{'type':'symmetric','distance':5}}]};raw=json.dumps({'geometry':geometry}).encode()
  return {'native_geometry_history':{'zlib_base64':base64.b64encode(zlib.compress(raw)).decode(),'sha256':hashlib.sha256(raw).hexdigest()},'mask_definitions':[{'label':'mask','body':3,'type':'ring','D_mm':50,'ID_mm':0,'Y_mm':[0,5]}]}
 def test_actual_native_circle_must_match_independent_corridor(self):
  self.assertEqual(audit_service_geometry(self.receipt({'x':0,'y':123})),1)
  with self.assertRaises(ValueError):audit_service_geometry(self.receipt({'x':0,'y':120}))

if __name__=='__main__':unittest.main()
