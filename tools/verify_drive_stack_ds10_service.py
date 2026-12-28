"""Native containing-volume proofs for the declared staged drive service sequence."""
import base64,json,math,zlib,zipfile
from verify_drive_stack_chassis_complete import *
from native_reference_payload import read_reference
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor
OUT=STUDY/'native-DS10-staged-service.json'
CACHE=ROOT/'work/native-verifier-cache/S31-36d1d909-95eed7b2.zip'

def main():
 need(not OUT.exists(),'Existing proof');old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text());r={'run_complete':False,'physical_release':'HOLD','inputs':[bind(__file__),bind(CACHE),bind(STUDY/'native/DS7-changed-parts-native.zip'),bind(STUDY/'native/DS10-inboard-cap-native-exports.zip'),bind(STUDY/'native/DS10-housing-native-exports.zip')],'checks':[],'native_boolean_ledger':[],'mask_definitions':[],'method':'Exact native source-minus-cover and literal Common on filled prismatic/cylindrical supersets. Monotone axial separation and constant cross sections prove intervening motion. Wheel removed first; belt/input pulley released before48T pulley moves inboard; hub removed before bare bearing cartridge withdraws outboard. Frame corridor independently bound to r7. No sampled-waypoint-only or invalid distance claims.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CACHE)as cache,zipfile.ZipFile(STUDY/'native/DS7-changed-parts-native.zip')as wheelzip,zipfile.ZipFile(STUDY/'native/DS10-housing-native-exports.zip')as hz:
   a=Audit(c,r);a.metrics();author=ExactWitnessAuthor(c)
   def imp(label,payload,ref):return a.import_step(label,payload,ref)
   def source(role):
    ref=old['exports'][role]['STEP'];r['inputs'].append(ref);return imp(role,read_reference(ref),ref)
   wheel=imp('selected wheel',wheelzip.read('DS7-wheel-core.step'),{'path':'memory/wheel.step','sha256':digest(wheelzip.read('DS7-wheel-core.step'))});hub=source('rotating-hub');pulley=source('wheel-pulley');frame=source('candidate-frame');bearing=source('bearing-reference-1');cap=source('inboard-housing-cap');housing=imp('DS10 housing',hz.read('DS10-bearing-housing.step'),{'path':'memory/housing.step','sha256':digest(hz.read('DS10-bearing-housing.step'))});retainers=[imp(str(i),cache.read(str(i)+'.step'),{'path':'memory/'+str(i)+'.step','sha256':digest(cache.read(str(i)+'.step'))})for i in(378,382)]
   source_ids=set(a.ids);prefix=json.loads(c.call('cad_project_model',{})['value'])
   def check(x,y,op,label,empty=True):
    row=a.boolean(x,y,op,label);r['checks'].append({'label':label,'ledger_id':row['id'],'pass':row['empty_native_topology']is empty});save_or_diagnose(r,OUT);need(row['empty_native_topology']is empty,'Staged service finding:'+label);print(label,flush=True);return row.get('scratch_body_id')
   for body in source_ids:check(body,body,'intersect','positive source'+str(body),False)
   def ring(label,d,inner,lo,hi):
    author.ids=set(a.ids);b=author.ring(label,d,inner,lo,hi);a.metrics();r['mask_definitions'].append({'label':label,'body':b,'type':'ring','D_mm':d,'ID_mm':inner,'Y_mm':[lo,hi],'center_XZ_mm':[0,123]});return b
   def box(label,o,s,angle=0):
    author.ids=set(a.ids);b=author.box(label,o,s,angle);a.metrics();r['mask_definitions'].append({'label':label,'body':b,'type':'box','origin_mm':o,'size_mm':s,'rotation_Y_rad':angle});return b
   def combine(x,y,op='join'):
    c.call('solid_combine',{'target_body_id':x,'tool_body_ids':[y],'operation':op,'keep_tools':True});a.metrics()
   # Inverse motion of the hub against the outward-translating wheel.
   central=ring('wheel clear central pilot sweep',48,0,90,200);check(wheel,central,'intersect','wheel central pilot sweep clear')
   flange=ring('wheel below seating-plane radial free region',86.5,0,90,138);check(wheel,flange,'intersect','wheel belowY138 clears full hub flange radius')
   cover=ring('hub pilot cover',48,0,78,147);combine(cover,ring('hub flange cover',86,0,78,138))
   for angle in(30,90,150,210,270,330):
    key=box('hub key cover'+str(angle),[26,137.9,119],[9,3.1,8],math.radians(angle));combine(cover,key)
    swept=box('inverse key complete sweep'+str(angle),[26,90,119],[9,51.1,8],math.radians(angle));check(wheel,swept,'intersect','wheel continuous key withdrawal'+str(angle))
   check(hub,cover,'cut','complete hub contained by pilot flange and six keys')
   r['wheel_outward_motion_qualified']=True;r['wheel_flange_initial_contact']='Y138 plane separates under positive outward translation; not a positive clearance'
   # Pulley moves inboard after central tie, belt and input pulley are released.
   def hexvoid(label,af,lo,hi):
    first=None
    for angle in(0,math.pi/3,-math.pi/3):
     strip=box(label+str(angle),[-2*af,lo,123-af/2],[4*af,hi-lo,af],angle)
     if first is None:first=strip
     else:combine(first,strip,'intersect')
    return first
   nominal=ring('pulley tooth envelope',49.2,0,65.25,79.75);combine(nominal,ring('pulley boss envelope',38,0,79.4,93.8));combine(nominal,ring('pulley land envelope',33.5,0,93.6,94))
   combine(nominal,hexvoid('pulley hex void',25.8,78,92),'cut');combine(nominal,ring('pulley round void',30.3,0,92,94.3),'cut');check(pulley,nominal,'cut','pulley in declared cross-section cover')
   sweep=ring('pulley full inboard tooth sweep',49.2,0,49.25,79.75);combine(sweep,ring('pulley full inboard boss sweep',38,0,63.4,93.8));combine(sweep,ring('pulley full inboard land sweep',33.5,0,77.6,94));combine(sweep,hexvoid('guaranteed swept hex void',25.8,78,92),'cut');combine(sweep,ring('guaranteed swept round void',30.3,0,92,94.3),'cut')
   for label,body in [('hub',hub),('housing',housing),('front cap',cap),('front bearing',bearing),('frame',frame),('left input retainer',retainers[0])]:check(sweep,body,'intersect','complete pulley inboard sweep:'+label)
   r['pulley_inboard_motion_qualified']=True;r['pulley_inboard_interval_mm']=[-16,0]
   # Maximum cap section (holes filled) also includes front screw approach/head region.
   # Only this front band overlaps the retained input end cap; the remainder startsY93.9.
   maxcap=ring('front cartridge section full swept overlap band',64,41,90.3,94)
   for z in(60,129):
    cutter=box('handed cap corner sweep'+str(z),[26,90, z],[20,5,57 if z==60 else 50]);combine(maxcap,cutter,'cut')
   check(maxcap,retainers[0],'intersect','bare cartridge outward path against left input retainer')
   # Both handed caps use global+X relief, so mirrorY only, not a180Z copy of relieved cap.
   right=ring('right cartridge front overlap band',64,41,-94,-90.3)
   for z in(60,129):combine(right,box('right handed cap corner sweep'+str(z),[26,-95,z],[20,5,57 if z==60 else 50]),'cut')
   check(right,retainers[1],'intersect','bare cartridge outward path against right input retainer')
   r['bare_cartridge_outward_input_retainer_motion_qualified_both_sides']=True
   final=json.loads(c.call('cad_project_model',{})['value']);need(all(final[k][:len(prefix[k])]==prefix[k]for k in GEOMETRY),'Source prefix changed')
   for f in final['body_features'][len(prefix['body_features']):]:
    need(f.get('target_body_id')not in source_ids,'Source modified')
    if source_ids.intersection(f.get('body_ids',[])):need(f['type']=='move_copy'and f['copy']is True,'Source moved')
   history=final['document']['history'];accounted={}
   for table in GEOMETRY:
    for entry in final[table]:
     fid=entry['feature_id'];need(fid not in accounted,'Duplicate history');accounted[fid]=entry['type']if table=='body_features'else{'sketches':'sketch','extrudes':'extrude','datum_planes':'datum_plane'}.get(table,table[:-1])
   need(set(accounted)=={f['id']for f in history['features']}and len(accounted)==len(history['features'])and history['rollback_index']==len(accounted)and all(f['kind']==accounted[f['id']]and f['status']['state']=='ok'and not f['suppressed']for f in history['features']),'Unaccounted history')
   geometry={k:final[k]for k in GEOMETRY};geometry['body_features']=[{k:v for k,v in f.items()if k!='data_base64'}|({'data_base64_decoded_sha256':digest(base64.b64decode(f['data_base64']))}if'data_base64'in f else{})for f in geometry['body_features']];raw=canonical_json({'geometry':geometry,'history':history});r['native_geometry_history']={'zlib_base64':base64.b64encode(zlib.compress(raw,9)).decode(),'sha256':digest(raw)};r.update(run_complete=True,status='STAGED WHEEL PULLEY AND BARE CARTRIDGE SERVICE GEOMETRY PASSED',source_prefix_preserved=True,exact_history_accounted=True,native_runtime_sha256=sha(DEFAULT_EXECUTABLE))
  need(all(digest(read_reference(x))==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()

