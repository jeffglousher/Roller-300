"""Owned desktop-file reader for models larger than the installed16MiB stdio request limit."""
import subprocess,os,time,uuid
from pathlib import Path
from unittest.mock import patch
from native_cad_client import NativeCadClient,DEFAULT_EXECUTABLE
class NativeProjectClient(NativeCadClient):
 def __init__(self,project,**kwargs):
  self.session_directory=Path(__file__).resolve().parents[1]/"work/native-source-sessions"/str(uuid.uuid4())
  self.session_directory.mkdir(parents=True,exist_ok=False)
  real_popen=subprocess.Popen
  def start(args,**options):
   if args!=[str(DEFAULT_EXECUTABLE),'--headless']:raise RuntimeError('Unexpected native launch')
   info=subprocess.STARTUPINFO();info.dwFlags|=subprocess.STARTF_USESHOWWINDOW;info.wShowWindow=0
   environment=os.environ.copy();environment["LIMO_CAD_SESSION_DIR"]=str(self.session_directory)
   return real_popen([str(DEFAULT_EXECUTABLE),str(project)],startupinfo=info,env=environment,**options)
  with patch('native_cad_client.subprocess.Popen',side_effect=start):super().__init__(**kwargs)

 def wait_for_project(self,timeout_seconds=600,expected_features=2818):
  import json
  deadline=time.monotonic()+timeout_seconds
  while time.monotonic()<deadline:
   listing=self.call('cad_list_sessions',{})
   for session in listing.get('session_details',[]):
    if not session.get('has_model')or session.get('closed')or session.get('document_id')=='__bootstrap__':continue
    path=self.session_directory/session['session_id']/'model.json'
    if not path.exists():continue
    model=json.loads(path.read_text(encoding='utf-8'))
    features=model['document']['history']['features']
    if len(features)==expected_features and all(f['status']['state']=='ok'for f in features):
     return {'session_id':session['session_id'],'process_id':self._process.pid,'native_published_model':str(path),'feature_count':len(features),'named_views':len(model['views']),'error_count':0}
   time.sleep(1)
  raise RuntimeError('Owned desktop file replay did not publish a completed model')
