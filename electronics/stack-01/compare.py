"""Joint fit comparison only. K21 supplied frame, cradle, shoe plus bolt-on electronics."""
from build import views
from inspect_fit import *
from harness import outfit
from common import compact_native_stl
K21=ROOT/'design/roller-k21'
def parts21():
    info=load(D/'axis.json')
    read(info['source'])
    for v in info['models'].values():read(v['source'])
    return info['parts']
def design21(rows):
    a=Assembly();a.load_core()
    a.d['document']['name']='Roller 300 / S02 / electronics on K21'
    a.group='tie'
    frame=a.parts['frame'];a.expect.pop(frame)
    original=next(f for f in a.d['body_features']if f.get('body_id')==frame)
    original.update(file_name='K21 frame.step',name='K21 frame',data_base64=base64.b64encode(read(rows['frame'])).decode())
    a.hist['features'][original['feature_id']-1]['name']='K21 frame'
    a.paint(frame,'K21',SLATE)
    def insert(name,part,col):
        i=a.add(name,col)
        a.action('import_step','K21 '+name,file_name=part+'.step',body_id=i,data_base64=base64.b64encode(read(rows[part])).decode())
        return i
    cradle=insert('K21 cradle','cradle',TIE)
    a.group='sled'
    shoe=insert('K21 shoe','shoe',PWR)
    box=a.solid;ft=a.feature
    def hardware(name,x,y,seat,length,nut,group='M4'):
        a.group=group
        title=name+str((x,y))
        box('Bolt '+title,[x,y,seat-.8],[4,length],STEEL)
        box('Head '+title,[x,y,seat-4.8],[7,4],STEEL)
        w=box('Washer '+title,[x,y,seat-.8],[9,.8],STEEL)
        ft(w,[x,y,seat-1],[4.5,2],'cut')
        q=box('Nut '+title,[x,y,nut],[7,3.2],STEEL)
        ft(q,[x,y,nut-.1],[4,4],'cut')
    for sy in (-1,1):
        a.group='arms'
        tie=box('Arm '+str(sy),[-17,28 if sy>0 else -40,34],[52.5,12,6],AQUA)
        for x in (-11,11):
            y=34*sy
            ft(tie,[x,y,32],[4.5,10],'cut')
            hardware('Arm ',x,y,30,16,40,'arm bolts')
        def block(x,y,z,l,w,t):
            ft(tie,[x,y if sy>0 else -y-w,z],[l,w,t])
        block(24,32,38,10,12,69.2)
        block(24,32,107.2,80,12,8)
        block(33,34,89,5,8,19)
        block(33,34,98,9,8,10)
        for x in (45.812,95.812):
            y=38*sy
            ft(tie,[x,y,106],[3.5,11],'cut')
            a.group='hub screws'
            tag=str(x)+' '+str(y)
            box('M3 hub '+tag,[x,y,104.1],[3,16],STEEL)
            box('Head hub '+tag,[x,y,120.1],[5.5,2.5],STEEL)
            nut=box('Nut hub '+tag,[x,y,104.7],[6.2,2.5],STEEL)
            ft(nut,[x,y,104],[3,5],'cut')
    # Open-center vertical mount clear of all through-hole tails.
    ft(tie,[88,43,107.2],[28,10,8])
    ft(tie,[65,52,58],[56,4,86])
    ft(tie,[73,51,66],[40,7,70],'cut')
    for x in (69,117):
        for z in (62,140):
            ft(tie,[x,56,z],[7.5,6],'join',AY)
            ft(tie,[x,51,z],[3.5,13],'cut',AY)
            a.group='board screws'
            tag=str(x)+' '+str(z)
            box('M3 pcb '+tag,[x,47.51,z],[3,16],STEEL,AY)
            box('Head pcb '+tag,[x,63.51,z],[5.5,2.5],STEEL,AY)
            nut=box('Nut pcb '+tag,[x,49.5,z],[6.2,2.5],STEEL,AY)
            ft(nut,[x,49,z],[3,4],'cut',AY)

    a.group='battery'
    box('A110B',[-128,-25,36],[147,50,44],AMBER)
    for x in [-96,-54]:insert('Webbing '+str(x),'band'+str(x),DARK)
    for idx in range(4):
        a.group='M4'
        insert('K21 post '+str(idx),'post'+str(idx),STEEL)
        a.group='shoe bolts'
        insert('K21 shoe bolt '+str(idx),'shoe-fix'+str(idx),STEEL)
    a.group='bank cable'
    box('C1 boot',[19,-8,52],[30,16,10],VIOLET)
    a.group='station'
    box('A1903',[-151,-51.5,6.5],[23,103,103],DARK)
    box('Dock backing',[-157,-76,4],[6,152,112],SLATE)
    for s in (-1,1):
        box('Dock stop '+str(s),[-151,58*s-5,30],[23,10,14],MINT)

    outfit(a)
    # Supersede the K20 fixture set. Only K21-specific travel and access gauges are used here.
    a.group='checks'
    b=a.solid
    b('K21 shoe sweep',[-298,-25,34],[320,50,46],MINT)
    b('K21 wing sweep',[-292,-42,34],[269,84,3.2],MINT)
    b('K21 raised sweep',[-292,-28.1,34],[269,56.2,11],MINT)
    b('K21 strap sweep',[-266,-28.9,33.2],[222,57.8,47.6],MINT)
    for s in (-1,1):
        for x in (-11,11):
            b('K21 tie key '+str((s,x)),[x,49*s,0],[9,66.2],MINT)
            b('K21 arm key '+str((s,x)),[x,34*s,0],[9,25.2],MINT)
            b('K21 nut entry '+str((s,x)),[11 if x>0 else -46,49*s-3.5,86.1],[35,7,3.2],MINT)
        for x in (-111,-31):
            b('K21 shoe key '+str((s,x)),[x,35.5*s,42],[8,165],MINT)
            b('K21 shoe nut '+str((s,x)),[x,35.5*s,0],[10,26],MINT)
    return a
def evaluate(c,a,p):
    byid={v:n for n,v in a.parts.items()}
    group={i:n for n,L in a.groups.items() for i in L}
    take={i for i,n in byid.items()if n!='hub Original' and (group[i]!='checks' or n.startswith(('K21 ','Plug ','Channel')))}
    occ={v['body_id']:v for v in occurrences(c,take)}
    def mode(i,j):
        x,y=group[i],group[j]
        if x=='checks' and y=='checks':return
        if 'checks' in (x,y):
            if x=='checks':i,j,x,y=j,i,y,x
            n=byid[j]
            if x=='station':return
            if n.startswith('K21 nut entry') and x=='M4':return
            if n.endswith('sweep') or n=='Channel':
                if x in ('battery','sled','bank cable','loom PD','shoe bolts'):return
            if n.startswith('Plug') and x in ('bank cable','loom PD'):return
            return 'access'
        if x=='drive' and y=='drive' and not ('frame' in (byid[i],byid[j]) and 'servo' in (byid[i]+byid[j])):return
        delta={'sled','battery','tie','arms','arm bolts','M4','shoe bolts'}
        if x not in delta and y not in delta and 'frame' not in (byid[i],byid[j]):return
        return 'installed'
    data={};total={};issues=[];tests=[]
    for i,j in itertools.combinations(sorted(take),2):
        m=mode(i,j)
        if not m:continue
        total[m]=total.get(m,0)+1
        u,v=byid[i],byid[j]
        if gap(pair(p[i]),pair(p[j]))<.05 or (u in ('frame','K21 cradle','Arm -1','Arm 1') and v in ('A110B','Plug corridor','Plug release','K21 shoe sweep','K21 raised sweep','K21 wing sweep','K21 strap sweep','C1 boot','K21 shoe','Channel')):
            tests.append((i,j,m))
    print('exact queries',len(tests),'of',total,flush=True)
    for idx,(i,j,m) in enumerate(sorted(tests,key=lambda r:r[2])):
        q=query(c,occ[i],occ[j])['pair']
        V=round(q['overlap_volume_mm3'],6)
        d=round(q['minimum_clearance_mm'],6)
        title=byid[i]+' / '+byid[j]
        data[title]=[m,d,V]
        if V>.00001:
            print('clash',title,V,flush=True)
            issues.append(title)
        if idx%100==0:print(idx,title,flush=True)
    return dict(total=total,exact_count=len(tests),exact=data,overlap=issues)
def compare():
    rows=parts21()
    a=design21(rows)
    a.view('01 Stack',a.parts.values(),[358,520,302],[0,0,105])
    with NativeCadClient(timeout_seconds=250)as c:
        p=accept(c,a.finish());a.validate(p)
        data={}
        for n in ('frame','K21 cradle','K21 shoe','Arm 1','Arm -1'):
            i=a.parts[n]
            row,_=mesh(c,i)
            assert list(row['mesh'].values())==[1,0,0],(n,row)
            print(n,row['volume_cm3'],flush=True)
            data[n]=row
        a.complete(c,True)
        p=pose(c);a.validate(p)
        V=views(c,a)
        from common import view
        def ids(*groups):return {b for g in groups for b in a.groups[g]}
        def show(name,visible,eye,at,offs=None):
            view(c,name,sorted(visible),eye,at,offs)
        exclude=ids('drive','checks','fixture','station','shoe bolts','bank cable','loom PD')|{a.parts['hub Original']}
        robot=set(a.parts.values())-exclude|{a.parts[n]for n in ('frame','left servo','right servo')}
        show(V[4],robot,[-397,462,251],[-66,0,91],{i:[-170,0,0]for i in ids('battery','sled')})
        show(V[6],ids('arms','arm bolts','tie','M4','hub screws','board screws','power','boots','battery','sled','shoe bolts','bank cable')|{a.parts['hub Sole']},[313,407,246],[0,0,96])
        show('11 Battery and drive',robot-ids('hub','hub screws','power','boots','board screws','arms','arm bolts','loom PI','loom FC','loom PWM1','loom PWM2','loom RUN')|ids('shoe bolts','bank cable','station'),[-264,510,255],[-20,0,79])
        V.append('11 Battery and drive')
        show('12 Arm seats',ids('arms','arm bolts','M4','tie','board screws','hub screws','shoe bolts','sled'),[199,387,289],[0,0,87],{i:[0,0,40]for i in ids('arms','arm bolts','board screws','hub screws')})
        V.append('12 Arm seats')
        c.call('recall_named_view',dict(name=V[0]))
        print('testing',flush=True)
        result=evaluate(c,a,p)
        if result['overlap']:
            print('hold',result['overlap'],flush=True)
            return
        for n,base in [('Arm 1','Port-G'),('Arm -1','Starboard')]:
            _,r=find_base64(c.call('solid_export_step',dict(body_ids=[a.parts[n]])))
            assert r.count(b'MANIFOLD_SOLID_BREP(')==1
            t=D/(base+'.step');t.write_bytes(r)
            data[n]['file']=ref(t)
        doc=json.loads(Tool(c).save(D/'S02.limo'))
        assert V==[v['name']for v in doc['views']]
        before=load(D/'assembly.json')
        for n in a.parts:
            if n in before['poses'] and n!='frame' and not n.startswith('Webbing'):
                assert all(math.dist(x,y)<.002 for x,y in zip(before['poses'][n],pair(p[a.parts[n]]))),n
        r=dict(model=ref(D/'S02.limo'),views=V,features=len(doc['document']['history']['features']),sources=[ref(D/file)for file in ('compare.py','axis.json','assembly.json','clearance.json')],inputs=rows,
            parts=a.parts,groups=a.groups,poses={n:pair(p[i])for n,i in a.parts.items()},routes=a.routes,geometry=data,
            cut_four_arm_bores=False,runtime=k['runtime'],release=False)
        save(D/'joint.json',r)
        save(D/'delta.json',dict(model=r['model'],source=ref(D/'joint.json'),**result))
        print('saved',r['model'],flush=True)
if __name__=='__main__':
    compare()

