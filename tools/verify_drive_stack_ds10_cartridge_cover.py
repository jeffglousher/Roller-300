"""Bind actual handed front caps and screw heads to the continuous profile proof."""
import json,math,zipfile
from verify_drive_stack_chassis_complete import *
from verify_drive_stack_ds9_hardware import ExactWitnessAuthor
OUT=STUDY/'native-DS10-cartridge-profile-cover.json';CAPS=STUDY/'native/DS10-inboard-cap-native-exports.zip'
def main():
 need(not OUT.exists(),'Existing proof');r={'run_complete':False,'inputs':[bind(__file__),bind(CAPS),bind(STUDY/'native-DS10-staged-service.json')],'physical_release':'HOLD','native_boolean_ledger':[],'checks':[],'method':'Source-minus-filled maximum section, both separately handed actual caps and all six conservative front screw-head sections. Same section as continuous bare-cartridge/retainer Common proof. Farther-outward material separates axially.'}
 try:
  with NativeCadClient(timeout_seconds=300)as c,zipfile.ZipFile(CAPS)as z:
   for side in('left','right'):
    c.call('cad_new_project',{});a=Audit(c,r);a.metrics();payload=z.read('DS10-'+side+'-inboard-housing-cap.step');cap=a.import_step(side+'cap',payload,{'path':'memory/cap.step','sha256':digest(payload)});author=ExactWitnessAuthor(c);author.ids=set(a.ids);lo,hi=(90.3,94)if side=='left'else(-94,-90.3);mask=author.ring(side+' maximum profile',64,41,lo,hi)
    for zz in(60,129):author.combine(mask,author.box(side+' corner'+str(zz),[26,lo-.2,zz],[20,hi-lo+.4,57 if zz==60 else 50]),'cut')
    a.metrics()
    def check(body,label,op='cut',empty=True):
     row=a.boolean(body,mask,op,label);need(row['empty_native_topology']is empty,'Actual cartridge profile differs:'+label);r['checks'].append({'label':label,'ledger_id':row['id'],'pass':True});save_or_diagnose(r,OUT)
    check(mask,side+' profile positive','intersect',False);check(cap,side+' actual cap inside continuous profile')
    for deg in(60,180,300):
     sign=1 if side=='left'else-1;x=sign*28.2*math.cos(math.radians(deg));zz=123-28.2*math.sin(math.radians(deg));author.ids=set(a.ids);head=author.ring(side+' screw full front section'+str(deg),5.7,0,*((90.45,94)if side=='left'else(-94,-90.45)),center=(x,zz));a.metrics();metric=a.metrics()[head];need(abs((metric['bbox_min'][0]+metric['bbox_max'][0])/2-x)<.035 and abs((metric['bbox_min'][2]+metric['bbox_max'][2])/2-zz)<.035,'Wrong head centre');check(head,side+' front screw section'+str(deg))
   r.update(run_complete=True,status='ACTUAL HANDED CAPS AND FRONT HEAD SECTIONS ARE INSIDE THE CONTINUOUS SERVICE PROFILE',native_runtime_sha256=sha(DEFAULT_EXECUTABLE))
  need(all(sha(ROOT/x['path'])==x['sha256']for x in r['inputs']),'Source changed')
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1500]};raise
 finally:save_or_diagnose(r,OUT)
if __name__=='__main__':main()
