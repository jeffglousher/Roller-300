"""Native Limo model composition. Keep the R09 sketches, body IDs and hardware.
Append the frozen K20 features as a separate set and use native replay for every solid.
"""
from kit import *
import uuid
I=[0.,0.,0.,1.]
def vec(x):return dict(zip('xyz',x))
def rotation(axis):
    u,v,w=axis
    if w < -.999999999:return [1.,0.,0.,0.]
    q=math.sqrt(2*(1+w))
    return [-v/q,u/q,0.,q/2]
def gettemp(f):
    with zipfile.ZipFile(f)as z:return json.loads(z.read('model.json'))
class Assembly:
    def __init__(self):
        self.src=load(D/'inputs.json')
        for r in self.src['sources']:read(r)
        assert self.src['sources']==check_sources()
        self.d=native(h['model'])
        self.kd=native(k['model'])
        self.test=ROOT/'electronics/stack-audit/K19-fit.limo'
        self.template=gettemp(self.test)
        self.hist=self.d['document']['history']
        self.d['document']['name']='Roller 300 / S01 / K20 battery passage and full stack trial'
        self.ns=256
        self.parts={'hub '+n:i for n,i in h['ids'].items()}
        self.groups={'hub':list(h['ids'].values())}
        self.expect={}
        self.sketch0=next(s for s in self.d['sketches']if s['name']=='Lens bore')
        self.d['views']=[]
        self.group='hardware'
    def mark(self,kind,name):
        n=len(self.hist['features'])+1
        self.hist['features'].append(dict(id=n,name=name,kind=kind,suppressed=False,status=dict(state='ok')))
        self.hist['rollback_index']=n
        return n
    def action(self,kind,name,**kw):
        self.d['body_features'].append(dict(feature_id=self.mark(kind,name),type=kind,name=name,**kw))
    def add(self,name,color=None):
        self.ns+=1
        assert name not in self.parts,name
        self.parts[name]=self.ns
        self.groups.setdefault(self.group,[]).append(self.ns)
        if color:self.paint(self.ns,name,color)
        return self.ns
    def paint(self,i,n,col):
        a=self.d['body_appearances']
        a[:]=[r for r in a if r['body_id']!=i]
        a.append(dict(body_id=i,color=dict(zip('rgba',(*col,255))),material_name='Trial',filament_type='Reference',brand='Roller 300',color_name=n,filament_id=None,preset_id=None,density_g_cm3=None,diameter_mm=1.75))
    def move(self,ids,where,quat=I):
        if type(ids)==int:ids=[ids]
        self.action('move_copy','Place '+str(ids[0]),body_ids=ids,translation=vec(where),rotation=quat,pivot=vec((0.,0.,0.)),copy=False,result_body_ids=ids)
    def load_core(self,dx=41.812,dy=0,dz=-32.8):
        self.hoffset=[dx,dy,dz]
        self.move(self.groups['hub'],self.hoffset)
        for n,b in self.src['hub'].items():
            self.expect[self.parts['hub '+n]]=[[u+v for u,v in zip(row,self.hoffset)] for row in b]
        labels={v:s+' '+n for s in ['left','right'] for n,v in k[s].items()}|{v:n for n,v in k['singles'].items()}
        skip={34,35,17,18}
        self.group='drive'
        for f in self.kd['body_features']:
            i=f['feature_id']
            assert f.get('body_id',f.get('result_body_ids',[0])[0])==i
            if i in skip:continue
            j=self.add(labels[i])
            z=copy.deepcopy(f)
            typ=z.pop('type')
            del z['name'],z['feature_id']
            if typ=='import_step':z['body_id']=j
            else:
                assert typ=='move_copy' and z['copy']
                z['body_ids']=[self.parts[labels[b]]for b in z['body_ids']]
                z['result_body_ids']=[j]
            self.action(typ,'K20 '+labels[i],**z)
            self.expect[j]=pair(k['poses'][str(i)])
        for a in self.kd['body_appearances']:
            if a['body_id']in skip:continue
            self.d['body_appearances'].append(a|dict(body_id=self.parts[labels[a['body_id']]]))
    def complete(self,c,include_wheels=True):
        # Import the two long STEP payloads via separate native operations.
        m=Tool(c);m.ids=set(pose(c))
        def insert(n,path,where=None,quat=I):
            b=m.import_ref(n,path)
            if where:
                m.call('solid_move_copy',dict(body_ids=[b],translation=vec(where),rotation=quat,pivot=vec((0,0,0)),copy=False))
            return b
        def label(b,n,rgb,group):
            m.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),material_name='Trial',filament_type='Reference',brand='Roller 300',color_name=n,filament_id=None,density_g_cm3=None,diameter_mm=1.75))
            self.parts[n]=b;self.groups.setdefault(group,[]).append(b)
        # KiCad (u,-v,h) -> (65+v,62+h,144-u). det = +1.
        j=insert('G PCB',D/'G.step',[65,62,144],[-.5,.5,.5,.5])
        label(j,'G PCB',(39,136,107),'power')
        self.expect[j]=[[65,59.79858,58],[121,76.395,144]]
        if include_wheels:
            read(k['files']['wheel'])
            i=insert('Left wheel',ROOT/k['files']['wheel']['path'])
            label(i,'left wheel',(68,105,143),'drive')
            m.call('solid_move_copy',dict(body_ids=[i],translation=vec((0,0,0)),rotation=[0.,0.,1.,0.],pivot=vec((0,0,123)),copy=True))
            j=m.added()
            label(j,'right wheel',(68,105,143),'drive')
            for v in ('left','right'):self.expect[self.parts[v+' wheel']]=pair(k['poses'][str(k[v]['wheel'])])
    def solid(self,name,origin,dims,col=None,quat=I):
        j=self.add(name,col)
        key=f'{name} {j}'
        if len(dims)==3:
            w,l,height=dims
            a=copy.deepcopy(self.template['sketches'][0])
            t=a['snapshot']
            xy=[[0,0],[w,0],[w,l],[0,l]]
            for (idx,e),(x,y) in zip(t['entities'],xy):e['position']=dict(x=x,y=y)
            for i,v in enumerate((w,l)):
                t['constraints'][4+i][1]['value']=v
                t['params']['params'][i]['value']=v
            t['dim_placements']={'5':dict(x=w/2,y=-3),'6':dict(x=-3,y=l/2)}
        else:
            dia,height=dims;r=dia/2
            a=copy.deepcopy(self.sketch0);t=a['snapshot']
            t['entities'][0][1].update(center=dict(x=0,y=0),radius=r)
            t['entities'][1][1]['position']=dict(x=0,y=0)
            t['constraints'][1][1]['value']=dia
            t['params']['params'][0]['value']=dia
            t['dim_placements']['2']=dict(x=r+3,y=r+3)
            xy=[[r*math.cos(q*math.pi/32),r*math.sin(q*math.pi/32)]for q in range(-32,32)]
        assert min(dims)>0
        a['profile_identities']['records'][0]['shape']=[[round(x*1e6),round(y*1e6)] for x,y in xy]
        a.update(feature_id=self.mark('sketch',key),name=key)
        self.d['sketches'].append(a)
        e=copy.deepcopy(self.template['extrudes'][0]);n='Extrude S'+str(j)
        e.update(feature_id=self.mark('extrude',n),name=n,sketch_name=key,new_body_ids=[j],extent=dict(type='distance',distance=height))
        self.d['extrudes'].append(e)
        for k1 in ('sketch','extrude'):self.d['counters'][k1]+=1
        self.move(j,list(origin),quat)
        return j
    def op(self,target,tools,how='join'):
        if type(tools)==int:tools=[tools]
        self.action('combine',how+' '+str(self.ns)+' to '+str(target),target_body_id=target,tool_body_ids=tools,operation=how,keep_tools=False)
        for i in tools:
            n=next(n for n,v in self.parts.items() if v==i)
            del self.parts[n]
            for g in self.groups.values():
                if i in g:g.remove(i)
        self.expect.pop(target,None)
    def feature(self,b,where,dims,how='join',q=I):
        self.op(b,self.solid('tool',where,dims,quat=q),how)
    def view(self,title,ids,eye,at,offsets=None):
        v=copy.deepcopy(self.kd['views'][0]);v.update(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'roller300/s01/'+title)),name=title,
          camera=dict(position=eye,target=at,up=[0,0,1]),visible_body_ids=sorted(set(ids)))
        if offsets:v['part_offsets']=[dict(body_id=b,translation=p)for b,p in offsets.items()]
        self.d['views'].append(v)
    def finish(self):
        comp=self.d['assembly']['component_structure']
        for n,b in self.parts.items():
            if b<=256:continue
            comp['definitions'].append(comp['definitions'][0]|dict(id=b,name=n+' part',body_ids=[b]))
            comp['occurrences'].append(comp['occurrences'][0]|dict(id=b,name=n,component_id=b))
        comp.update(next_component_id=self.ns+1,next_occurrence_id=self.ns+1)
        self.d['visibility'].update(hidden_body_ids=sorted(set(self.parts.values())-set(self.d['views'][0]['visible_body_ids'])),hidden_sketch_names=[v['name'] for v in self.d['sketches']])
        return self.d
    def validate(self,bodies):
        a=set(self.parts.values());b=set(bodies)
        assert a==b,(a-b,b-a)
        for j,expected in self.expect.items():
            assert all(math.dist(u,v)<.002 for u,v in zip(expected,pair(bodies[j]))),(j,expected,pair(bodies[j]))
        print(len(bodies),'bodies, match',len(self.expect),'source bounds',flush=True)
if __name__=='__main__':
    a=Assembly();a.load_core()
    a.solid('test box',[-128,-25,36],[147,50,44],(200,166,56))
    a.solid('test cylinder',[22,0,58],[6.6,18],(40,40,40),rotation([1,0,0]))
    a.view('Test',a.parts.values(),[500,400,300],[0,0,123])
    with NativeCadClient(timeout_seconds=200) as c:
        p=accept(c,a.finish());print('loaded',len(p),flush=True);a.validate(p);a.complete(c,False);a.validate(pose(c))
        print(p[a.parts['test cylinder']])
