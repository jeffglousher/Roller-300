"""Native captive joint nuts loaded after rails mount; original source evidence preserved."""
import json,math
from verify_drive_stack_chassis_complete import *
from inspect_wheel_mount_local import Inspector
from verify_drive_stack_hardware import linear_hex_sweep,construct
from native_cad_client import find_base64
from design_organic_wheel import mesh_review
OUT=STUDY/'native-DS9b-joint-hardware-scout.json'
def vertical_hex_slot(author,name,af,lo,hi,x,z0,z1):
 result=None;length=4*(af+z1-z0)
 for i,angle in enumerate((math.pi/2,math.pi/6,5*math.pi/6)):
  width=af+abs(math.cos(angle))*(z1-z0)
  strip=author.box(name+str(i),[-length/2,lo,123-width/2],[length,hi-lo,width],angle);author.move(strip,[x,0,(z0+z1)/2-123])
  if result is None:result=strip
  else:author.combine(result,strip,'intersect')
 return result

def washer_sweep(author,name,diameter,lo,hi,x):
 body=author.ring(name+' lower',diameter,0,lo,hi,(x,68))
 author.combine(body,author.box(name+' middle',[x-diameter/2,lo,68],[diameter,hi-lo,18]))
 author.combine(body,author.ring(name+' upper',diameter,0,lo,hi,(x,86)))
 return body

def main():
 need(not OUT.exists(),'Existing output');old=json.loads((STUDY/'native-DS4-export-handoff.json').read_text(encoding='utf-8'));prev=json.loads((STUDY/'native-DS8b-service-scout.json').read_text(encoding='utf-8'))
 r={'run_complete':False,'physical_release':'HOLD','native_boolean_ledger':[],'checks':[],'exports':{},'assembly':'Bolt rails into upright open fixture. Drop joint nuts vertically into keyed wells before housing installation. The installed housing covers the well mouths; engage the two external axial M4x18 screws. No nut counterhold tool needed. Wheel removed before external driver service.','sources':[]}
 try:
  with NativeCadClient(timeout_seconds=300)as c:
   a=Audit(c,r);a.metrics();author=Inspector(c)
   def imp(role,ref):r['sources'].append(ref);return a.import_step(role,bound_path(ref).read_bytes(),ref)
   frame=imp('frame',old['exports']['candidate-frame']['STEP']);upper=imp('housing',prev['exports']['bearing-housing'])
   for side,x in [('positive',24),('negative',-24)]:
    rail=imp(side+' rail',prev['exports'][side+'-rail']);author.ids=set(a.ids)
    author.combine(rail,author.box('DS9b '+side+' deep joint bridge',[x-4,97.5,57],[8,12,7]))
    author.combine(rail,author.box('DS9b '+side+' lower fin root',[x-4,105.5,57],[8,4,7]))
    author.combine(rail,author.ring('DS9b '+side+' captive nut boss',12,0,99,105.7,(x,68)))
    row={'name':'DS9b '+side+' open-top nut well','kind':'hex-linear-sweep','axis':'Y','AF_mm':7.6,'interval_mm':[99.2,104.7],'path_sweep':{'start_center_XZ_mm':[x,68],'end_center_XZ_mm':[x,86]}}
    author.combine(rail,vertical_hex_slot(author,row['name'],7.6,99.2,104.7,x,68,86),'cut')
    author.bore(rail,'DS9b '+side+' washer seat clearance',9.4,104.3,105.5,x,68)
    author.combine(rail,washer_sweep(author,'DS9b '+side+' washer entry clearance',9.4,104.3,105.5,x),'cut')
    author.bore(rail,'DS9b '+side+' joint M4 clearance',4.4,99,110,x,68);a.metrics()
    _,stl=find_base64(c.call('solid_export_stl',{'body_ids':[rail],'scope':'definition','linear_deflection':.03,'angular_deflection':.15}));review=mesh_review(stl);need(review['connected_components']==1 and review['boundary_edge_count']==0 and review['nonmanifold_edge_count']==0,'Rail not closed')
    _,step=find_base64(c.call('solid_export_step',{'body_ids':[rail]}));dest=STUDY/'native'/('DS9b-'+side+'-rail.step');need(not dest.exists(),'Existing STEP');need(sum(p.stat().st_size for p in STUDY.rglob('*')if p.is_file())+len(step)<STUDY_BUDGET,'Study cap');dest.write_bytes(step);r['exports'][side+'-rail']={'STEP':bind(dest),'mesh_review':review}
    specs=[{'name':side+' joint screw','kind':'screw','axis':'Y','interval_mm':[95.8,114.6],'diameter_mm':4,'x_mm':x,'second_center_mm':68,'head':{'diameter_mm':7.6,'interval_mm':[114.4,116.8]}},
      {'name':side+' front washer','kind':'ring','axis':'Y','interval_mm':[104.4,105.5],'diameter_mm':9,'inner_mm':4.3,'x_mm':x,'second_center_mm':68},
      {'name':side+' rear washer','kind':'ring','axis':'Y','interval_mm':[113.5,114.6],'diameter_mm':9,'inner_mm':4.3,'x_mm':x,'second_center_mm':68},
      {'name':side+' keyed nyloc','kind':'hex','axis':'Y','interval_mm':[99.4,104.6],'AF_mm':7,'x_mm':x,'second_center_mm':68},
      {'name':side+' outside driver','kind':'screw','axis':'Y','interval_mm':[116.8,180],'diameter_mm':3.2,'x_mm':x,'second_center_mm':68},
      {'name':side+' vertical nut entry','kind':'hex-linear-sweep','axis':'Y','interval_mm':[99.4,104.6],'AF_mm':7,'x_mm':x,'second_center_mm':68,'path_sweep':{'start_center_XZ_mm':[x,68],'end_center_XZ_mm':[x,86]}}]
    specs.append({'name':side+' washer vertical entry','kind':'washer-vertical-entry','interval_mm':[104.4,105.5]})
    for spec in specs:
     author.ids=set(a.ids)
     if spec['kind']=='washer-vertical-entry':w=washer_sweep(author,spec['name'],9,104.4,105.5,x)
     elif spec['kind']=='hex-linear-sweep':w=vertical_hex_slot(author,spec['name'],7,*spec['interval_mm'],x,68,86)
     elif spec['kind']=='hex':
      from inspect_wheel_nut_envelopes import hex_prism
      w=hex_prism(author,spec['name'],7,*spec['interval_mm'],0,123);author.move(w,[0,0,0],math.pi/6);author.move(w,[x,0,68-123])
     else:w=construct(author,spec)
     a.metrics()
     targets=[('rail',rail),('frame',frame)]
     if spec['kind']not in('hex-linear-sweep','washer-vertical-entry'):targets.append(('housing',upper))
     for target,t in targets:
      common=a.boolean(w,t,'intersect',spec['name']+':'+target);row={'label':spec['name']+':'+target,'ledger_id':common['id'],'empty_Common':common['empty_native_topology']};r['checks'].append(row);print(json.dumps(row),flush=True)
      if not row['empty_Common']:r.setdefault('findings',[]).append(row)
    seated=a.boolean(rail,frame,'intersect',side+' rail/frame');r['checks'].append({'label':side+' rail/frame','ledger_id':seated['id'],'empty_Common':seated['empty_native_topology']})
   r['run_complete']=True;r['status']='SCOUT COMPLETE; findings retained; full side/service verification pending'
 except BaseException as e:r['failure']={'type':type(e).__name__,'message':str(e)[:1600]};raise
 finally:save_report(r,OUT)
if __name__=='__main__':main()
