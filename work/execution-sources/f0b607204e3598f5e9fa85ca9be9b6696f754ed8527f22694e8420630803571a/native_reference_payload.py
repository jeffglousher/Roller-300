"""Read exact retained source bytes, including explicitly indexed lossless archives."""
import json,zipfile,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STUDY=ROOT/'design/drive-stack-redesign-2026-10-18'
def read_reference(ref):
 p=ROOT/ref['path']
 if p.is_file():data=p.read_bytes()
 else:
  found=[]
  for name in ('DS9-support-source-index.json','superseded-scout-exports-index.json','DS5-rejected-scout-archive-index.json'):
   index=STUDY/name
   if not index.is_file():continue
   d=json.loads(index.read_text())
   for row in d.get('members',[]):
    if row.get('original_path')==ref['path']:
     archive=ROOT/d['archive'];assert hashlib.sha256(archive.read_bytes()).hexdigest()==d['archive_sha256']
     with zipfile.ZipFile(archive)as z:found.append(z.read(row['member']))
  if len(found)!=1:raise ValueError('Missing or ambiguous retained reference: '+ref['path'])
  data=found[0]
 if hashlib.sha256(data).hexdigest()!=ref['sha256'] or len(data)!=ref['bytes']:raise ValueError('Retained reference differs: '+ref['path'])
 return data
