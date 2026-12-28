"""Retention lookup must reject altered archives and ambiguous or escaping references."""
import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
import native_reference_payload as source

class ReferenceTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.study=self.root/'study';self.study.mkdir();self.patches=[patch.object(source,'ROOT',self.root),patch.object(source,'STUDY',self.study)]
  for p in self.patches:p.start();self.addCleanup(p.stop)
  self.data=b'exact retained native source\r\n';self.ref={'path':'retired.step','sha256':hashlib.sha256(self.data).hexdigest(),'bytes':len(self.data)}
 def index(self,name='DS9-support-source-index.json'):
  archive=self.study/'source.zip'
  if not archive.exists():
   with zipfile.ZipFile(archive,'w')as z:z.writestr('part.step',self.data)
  (self.study/name).write_text(json.dumps({'archive':'study/source.zip','archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':[{'original_path':'retired.step','member':'part.step'}]}))
 def test_exact_archived_bytes_and_altered_archive_rejection(self):
  self.index();self.assertEqual(source.read_reference(self.ref),self.data)
  with (self.study/'source.zip').open('ab')as f:f.write(b'changed')
  with self.assertRaises(ValueError):source.read_reference(self.ref)
 def test_ambiguous_archive_rejected(self):
  self.index();self.index('superseded-scout-exports-index.json')
  with self.assertRaises(ValueError):source.read_reference(self.ref)
 def test_wrong_bytes_or_size_rejected(self):
  (self.root/'retired.step').write_bytes(self.data+b'altered')
  with self.assertRaises(ValueError):source.read_reference(self.ref)
 def test_reference_escape_rejected(self):
  with self.assertRaises(ValueError):source.read_reference({**self.ref,'path':'../outside.step'})

if __name__=='__main__':unittest.main()
