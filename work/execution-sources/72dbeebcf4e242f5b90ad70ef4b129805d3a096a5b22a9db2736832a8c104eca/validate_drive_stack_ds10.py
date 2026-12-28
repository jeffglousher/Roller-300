"""Read-only DS10 certificate and exact retained execution/source validation."""
import base64,hashlib,json,math,re,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REL='design/drive-stack-redesign-2026-10-18'
RUNTIME='95eed7b23fe6651b687168d1f3d592763020e74d3a9efb0ed657f374956f65f2'
REPORTS=(
 'native-DS9-screen-source-closure.json','native-DS9-source-transfer.json',
 'native-DS9-hardware.r3.json','native-DS9-installation-continuous.r7.json',
 'native-DS10-motion-circle-audit.json','native-DS10-prior-hardware-custody.json',
 'native-DS10-cap-corners.json','native-DS10-housing-clearance.json',
 'native-DS10-carrier-contacts.r3.json','native-DS10-near-input-travel.r2.json',
 'native-DS10-frame-input-travel.json','native-DS10-input-end-screw-sweep.json',
 'native-DS10-standard-joint-washers.json','native-DS10-tool-access.json',
 'native-DS10-staged-service.json','native-DS10-housing-input-service.r2.json',
 'native-DS10-cartridge-profile-cover.json','native-DS10-pulley-input-service.r2.json','native-DS10-receiving-coupons.json',
 'native-DS10-authoring.json','native-DS10-independent-replay.json')
DOCS=('DS10-parts-assembly-register.json','DS10-export-register.json','DS10-coupon-name-correction.json')
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(data):return hashlib.sha256(data).hexdigest()

class Reader:
 def __init__(self,root):self.root=Path(root).resolve();self.study=self.root/REL;self.cache={};self.resolutions=[]
 def local(self,path):
  p=(self.root/path).resolve();need(p.is_relative_to(self.root),'Reference escapes repository');return p
 def read(self,ref):
  key=(ref['path'],ref['sha256'],ref.get('bytes'))
  if key in self.cache:return self.cache[key]
  p=self.local(ref['path']);data=p.read_bytes()if p.is_file()else None;method='current exact file'
  if data is not None and sha(data)!=ref['sha256']:
   # Old tool bytes are explicitly retained execution versions, never current acceptance of changed source.
   current=data
   need(ref['path'].startswith('tools/')or ref['path']=='parameters.json','Changed non-tool prerequisite:'+ref['path']);p=self.local('work/execution-sources/'+ref['sha256']+'/'+Path(ref['path']).name);data=p.read_bytes();method='frozen exact execution source'
   if ref['path']=='parameters.json':
    now=json.loads(current);before=json.loads(data);overlay=now.pop('selected_unpowered_fit_candidate',None)
    need(now==before and overlay is not None and overlay.get('revision')=='DS10'and overlay.get('native_project_sha256')=='1a82cbb972b730393d4010527867216b4d319435084667a838ba9de9508b7e22','Historical parameters changed beyond the explicit DS10 selection overlay')
    method='exact pre-DS10 parameters snapshot; current JSON differs only by verified selected_unpowered_fit_candidate descriptor'
  if data is None:
   found=[]
   for name in ('DS9-support-source-index.json','superseded-scout-exports-index.json','DS5-rejected-scout-archive-index.json','rejected-verification-records-index.json','pre-DS4-export-archive-index.json','pre-DS4-wheel-export-archive-index.json','pre-DS4-pulley-export-archive-index.json'):
    ip=self.study/name
    if not ip.exists():continue
    index=json.loads(ip.read_text())
    for row in index.get('members',[]):
     if row.get('original_path')==ref['path']:
      archive=self.local(index['archive']);need(sha(archive.read_bytes())==index['archive_sha256'],'Retained archive changed')
      with zipfile.ZipFile(archive)as z:found.append(z.read(row['member']))
   if found:need(len(found)==1,'Ambiguous retained source');data=found[0];method='exact indexed lossless archive'
   elif ref['path'].endswith('.limo'):
    index=json.loads((self.study/'native-revision-archive-index.json').read_text());rows=[x for x in index['revisions']if x['original']['sha256']==ref['sha256']];need(len(rows)==1,'Missing model archive');entry=rows[0];archive=self.local(entry['archive']);need(sha(archive.read_bytes())==entry['archive_sha256'],'Model archive changed')
    import archive_owned_native_revision as native_archive
    from unittest.mock import patch
    with patch.object(native_archive,'ROOT',self.root):data,_=native_archive.restore(archive)
    method='byte-exact native delta archive restoration in memory'
   else:raise ValueError('Missing prerequisite:'+ref['path'])
  need(sha(data)==ref['sha256']and('bytes'not in ref or len(data)==ref['bytes']),'Prerequisite bytes differ:'+ref['path']);self.cache[key]=data;self.resolutions.append({'original':ref,'resolution':method});return data
 def binding(self,path):
  p=self.local(path);data=p.read_bytes();return {'path':str(p.relative_to(self.root)).replace('\\','/'),'sha256':sha(data),'bytes':len(data)}

def audit_service_geometry(report):
 raw=zlib.decompress(base64.b64decode(report['native_geometry_history']['zlib_base64']));need(sha(raw)==report['native_geometry_history']['sha256'],'Service history digest differs');g=json.loads(raw)['geometry']
 for mask in report['mask_definitions']:
  matches=[s for s in g['sketches']if s['name']==mask['label']];need(len(matches)==1,'Mask sketch ambiguous');sk=matches[0];ex=[e for e in g['extrudes']if e.get('new_body_ids')==[mask['body']]];need(len(ex)==1 and ex[0]['sketch_name']==sk['name']and ex[0]['operation']=='new_body'and ex[0]['target_body_ids']==[],'Mask extrusion differs');ext=ex[0]
  if mask['type']=='ring':
   circles=[e for _,e in sk['snapshot']['entities']if e['type']=='circle'];expected=sorted([mask['D_mm']/2]+([mask['ID_mm']/2]if mask['ID_mm']else[]));need(sorted(e['radius']for e in circles)==expected and all(e['center']=={'x':0,'y':123}for e in circles),'Actual native ring differs');need(ext['extent']=={'type':'symmetric','distance':mask['Y_mm'][1]-mask['Y_mm'][0]},'Actual native ring interval differs')
  else:
   pts=[e['position']for _,e in sk['snapshot']['entities']if e['type']=='point'];dx,dy,dz=mask['size_mm'];expected=[(0,0),(dx,0),(dx,dy),(0,dy)];need(len(pts)==4 and all(any(abs(p['x']-x)<1e-6 and abs(p['y']-y)<1e-6 for p in pts)for x,y in expected),'Actual native box profile differs');need(ext['extent']=={'type':'distance','distance':dz},'Actual native box depth differs')
 return len(report['mask_definitions'])

def check_local_documents(rd):
 """Check the current review's links, including exact archived historical exports."""
 from urllib.parse import urlsplit,unquote
 for name in ('README.md','DS10-review-report.md','DS10-receiving-fit-plan.md'):
  p=rd.study/name;text=p.read_text(encoding='utf-8-sig')
  for target in re.findall(r'\]\(([^)\n]+)\)',text):
   uri=urlsplit(target.strip('<>'))
   if uri.scheme or uri.netloc or not uri.path:continue
   path=(p.parent/unquote(uri.path)).resolve();need(path.is_relative_to(rd.root),'Document link escapes repository')
   if path.is_file():continue
   # The acceptance certificate links to itself before its first nonoverwriting save.
   if path==rd.study/'native-DS10-acceptance.json':continue
   relative=path.relative_to(rd.root).as_posix();found=[]
   for indexpath in rd.study.glob('*index.json'):
    index=json.loads(indexpath.read_text())
    for row in index.get('members',[]):
     if row.get('original_path')==relative:found.append(row)
   need(len(found)==1,'Missing/ambiguous review link:'+relative);rd.read({'path':relative,'sha256':found[0]['sha256'],'bytes':found[0]['bytes']})

def derive(root=ROOT):
 rd=Reader(root);study=rd.study;reports={n:json.loads((study/n).read_text())for n in REPORTS}
 for name,d in reports.items():
  need(d['run_complete']is True,'Incomplete required proof:'+name)
  if 'native_runtime_sha256'in d:need(d['native_runtime_sha256']==RUNTIME,'Runtime identity differs:'+name)
  for ref in d.get('inputs',[]):rd.read(ref)
  for row in d.get('checks',[]):need(row['pass']is True,'Failed check:'+name)
  for row in d.get('pairs',[]):need(row['qualified']is True,'Failed pair:'+name)
 matrix_name='native-DS9-chassis-complete.r2.json';matrix=json.loads((study/matrix_name).read_text());closure=reports['native-DS9-screen-source-closure.json'];need(matrix['run_complete']is False and 'failure'in matrix,'Failed full-screen record was rewritten');need(matrix['native_runtime_sha256']==RUNTIME and closure['all_original_bound_inputs_match_at_closure']and closure['all66_source_controls_and_exact_history_accounts_pass']and closure['all_pair_context_poses_restored'],'Full matrix source/control closure missing')
 for ref in matrix['inputs']:rd.read(ref)
 need(len(matrix['source_contexts'])==66 and len({x['key']for x in matrix['source_contexts']})==66 and all(x['positive_control_pass']and x['enclosure']['enclosure_certified']and x['exact_history_accounted']for x in matrix['source_contexts']),'Full native source contexts do not qualify')
 nominal=matrix['nominal_pairs'];travel=matrix['input_travel_pairs'];need(len(nominal)==1326 and len(travel)==756,'Scope shrank');need(len({x['label']for x in nominal})==1326 and len({x['nominal_pair_label']for x in travel})==756,'Duplicate relationships');flags={x['label']for x in nominal if not x['nominal_margin_or_allowed_contact_pass']};open_travel={x['nominal_pair_label']for x in travel if not x['qualified']};need(flags==set(closure['nominal_findings'])and open_travel==set(closure['unqualified_travel']),'Flag roster differs')
 dispositions={}
 for label in flags:
  if label in('left:wheel-pulley:retained:11','right:wheel-pulley:retained:28'):kind='Intentional layout belt-band/tooth overlap; physical tooth mesh/tension and flexible handling remain receiving gates'
  elif label in('frame:retained:437','frame:retained:440'):kind='Actual unilateral carrier/adjustment-stop contacts; independent continuous partition proof retains contact planes and proves remainder clear'
  elif label=='frame:retained:456':kind='Rejected distance unused; independent source-containing filled X sweep is Common-empty'
  elif label in('frame:retained:461','frame:retained:505','frame:retained:558','frame:retained:575','frame:retained:664'):
   row=next(x for x in nominal if x['label']==label);need(row['nominal_containment_closed']and row['boundary']['boundary_query_valid']and row['boundary']['pair']['minimum_clearance_mm']==0,'Attachment contact not established');kind='Seated fixed S31 attachment contact; literal Common empty. Zero distance is not positive margin. Hood/interior absent from first article'
  elif label.startswith('module:left:bearing-housing:'):kind='Real penetration removed in DS10; native new-minus-old empty and full original cap/bearing Common empty, retained joint/nut interfaces unchanged'
  else:raise ValueError('Undisposed nominal flag:'+label)
  dispositions[label]=kind
 covered=set()
 for row in reports['native-DS10-near-input-travel.r2.json']['pairs']:covered.add(row['side']+':'+row['role']+':retained:'+str(row['retained_source_id']))
 for i in(12,29,378,382,437,440,456):covered.add('frame:retained:'+str(i))
 need(covered==open_travel and len(covered)==13,'Travel supplemental coverage differs')
 hw=reports['native-DS9-hardware.r3.json'];need(hw['all_declared_pairs_clear']and len(hw['witnesses'])+len(hw['prior_qualified_groups']['witness_indices'])==82,'Hardware scope incomplete');need(reports['native-DS10-prior-hardware-custody.json']['groups']==29,'Prior hardware custody incomplete')
 tools=reports['native-DS10-tool-access.json'];need(len(tools['witnesses'])==23 and len(tools['pairs'])+len(tools['stage_exclusions'])==23*93,'Tool approach scope shrank');washers=reports['native-DS10-standard-joint-washers.json'];need(len(washers['pairs'])==372,'Standard washer scope shrank')
 need(len(reports['native-DS10-pulley-input-service.r2.json']['checks'])==30,'Both input pulley-service scope shrank')
 need(len(reports['native-DS10-near-input-travel.r2.json']['pairs'])==6 and len(reports['native-DS10-frame-input-travel.json']['pairs'])==4 and len(reports['native-DS10-housing-input-service.r2.json']['pairs'])==4,'Continuous supplemental scope shrank')
 need(reports['native-DS9-installation-continuous.r7.json']['completed_sides']==['left','right'],'Both frame service sides missing');mask_count=audit_service_geometry(reports['native-DS10-staged-service.json'])
 author=reports['native-DS10-authoring.json'];qa=reports['native-DS10-independent-replay.json'];need(author['native_feature_count']==2146 and author['total_named_views']==41 and author['retained_source_count']==39 and qa['source_geometry_history_and_all_views_replayed_equal']and qa['native_error_count']==0 and qa['selected_review_bodies']==66,'Saved native/replay scope differs');data=rd.read(author['native_project'])
 with zipfile.ZipFile(__import__('io').BytesIO(data))as z:model=json.loads(z.read('model.json'))
 for row in author['actual_native_part_imports']:
  imports=[f for f in model['body_features']if f['type']=='import_step'and f['body_id']==row['body_id']];need(len(imports)==1 and sha(base64.b64decode(imports[0]['data_base64']))==row['payload_sha256'],'Native payload binding differs')
 for row in qa['captures']:rd.read(row['file'])
 need(len(qa['captures'])==2,'Review captures missing');exports=json.loads((study/'DS10-export-register.json').read_text());need(len(exports['rows'])==21,'Selected export scope shrank')
 for row in exports['rows']:
  for ref in row['files']:
   if 'archive'in ref:
    archive=rd.read(ref['archive'])
    with zipfile.ZipFile(__import__('io').BytesIO(archive))as z:payload=z.read(ref['member'])
    need(sha(payload)==ref['sha256']and len(payload)==ref['bytes'],'Export member differs')
   else:rd.read(ref)
 registry=json.loads((study/'DS10-parts-assembly-register.json').read_text());need(registry['width_contract']['calculated_base_width_mm']==298 and registry['width_contract']['overall_target_mm']==300 and registry['output_axial_stack']['journal_OD_mm']==30 and registry['physical_release']is False,'Width/journal/release contract differs');need(registry['counts_one_drive']['output_screws']==25 and registry['counts_one_drive']['known_screws_total']==48,'Kit counts differ')
 check_local_documents(rd)
 need(sha((rd.root/'Roller-300.nbcad').read_bytes())=='36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36','Canonical S31 changed');need(sha((study/'native/Roller-300-DS4-6906-rotating-hub.limo').read_bytes())=='639af14bcee15500b58e0b0ef2686f576925ee32ee4dfbb42cfef71ba8b29ed9','DS4 changed');need(sha((rd.root/'tools/verify_drive_stack_chassis.py').read_bytes())=='553aa8570663e1d66446a70220f74653fdf8f9a62c6a300cb23720b789665a88','Frozen verifier changed')
 need(sum(p.stat().st_size for p in study.rglob('*')if p.is_file())<=64*1024*1024,'Study budget exceeded')
 return {'revision':'DS10','run_complete':True,'definition_of_done':'Native logical assembly/service and review deliverables complete for the unpowered one-drive fit prototype. Receiving/physical fit, strength, fatigue, quietness and child-use qualification remain separate HOLD gates.','physical_release':False,'native_runtime_sha256':RUNTIME,'bindings':[rd.binding(REL+'/'+n)for n in REPORTS+DOCS+(matrix_name,)],'nominal_relationships_reviewed':1326,'baseline_qualified_nominal':1314,'nominal_flag_dispositions':dispositions,'input_travel_relationships_closed':756,'original_qualified_travel':743,'supplemental_travel_labels':sorted(covered),'hardware_groups':82,'hardware_declared_relationships':7626,'standard_joint_washer_relationships':372,'output_screw_approaches':25,'service_mask_actual_geometry_audited':mask_count,'source_resolution_receipts':rd.resolutions,'native_project':author['native_project'],'named_views':41,'native_errors':0,'selected_review_bodies':66,'whole_vehicle_interior_service_qualified':False,'flexible_belt_handling_physically_qualified':False}

def validate(root=ROOT):
 result=derive(root);certificate=json.loads((Path(root)/REL/'native-DS10-acceptance.json').read_text());need(certificate==result,'DS10 acceptance certificate is stale or altered');return result

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--write-certificate',action='store_true');args=p.parse_args()
 if args.write_certificate:
  target=ROOT/REL/'native-DS10-acceptance.json';need(not target.exists(),'Refuse certificate overwrite');target.write_text(json.dumps(derive(),indent=2)+'\n')
 else:validate()
 print('DS10 native evidence, source custody, assembly register and export closure passed. Physical release remains HOLD.')
