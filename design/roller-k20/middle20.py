"""Read-only package review. The only changed solids are diagnostic copies."""
from assembly20 import *

def run():
    assert __debug__ and runtime_receipt()==BASE['runtime']
    folder=D/'middle'
    folder.mkdir()
    src=load(D/'final/views.json')
    parent=ROOT/'electronics/stack-audit/k20.json'
    audit=load(parent)
    assert src['files']==selected() and src['model']==audit['model'] and ref(D/'final/views.json')==audit['snapshot']
    gauges=json.loads(read(audit['reference']))['gauges']
    r=dict(runtime=BASE['runtime'],parent=src['model'],sources={k:src['files'][k]for k in ('frame','servo','cap')},
           script=ref(Path(__file__)),audit_sha256=ref(parent)['sha256'],gauges={},scope='Fixed poses, rigid boxes, diagnostic section only. No chassis modification or clearance release.')
    with NativeCadClient(timeout_seconds=180)as c:
        a=Maker(c)
        c.call('cad_new_project',{})
        def paint(i,k,rgb):
            a.call('set_body_appearance',dict(body_id=i,color=dict(zip('rgba',(*rgb,255))),material_name='Study',
                brand='K20',color_name=k,filament_type='PETG',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
        original={}
        def srcpart(k):
            v=r['sources'][k]
            read(v)
            i=a.import_ref(k,ROOT/v['path'])
            original[i]=next(v for v in a.bodies() if v['id']==i)
            return i
        f=srcpart('frame')
        paint(f,'Production frame',(105,134,158))
        def common(n,b):
            i=shifted(c,a,b,[0,0,0])
            a.combine(i,f,'intersect',keep=True)
            return i
        sections=[]
        def section(label,b,rgb):
            i=shifted(c,a,b,[0,0,0])
            a.combine(i,a.box('Center section '+label,[-134,13,30],[193,6,130]),'intersect')
            paint(i,label,rgb)
            sections.append(i)
            return i
        sf=section('Frame',f,(105,134,158))
        section('Servo',srcpart('servo'),(59,78,98))
        section('Lid',srcpart('cap'),(45,199,160))
        hits=[]
        for name,color,collision,expected in [('bank',(66,141,215),(250,60,73),[[-19.7,-25,54],[19,25,80]]),
                                       ('C1_reservation',(83,201,224),(255,184,50),[[19,-21,54],[19.7,21,75]])]:
            lo,hi=gauges[name]
            b=a.box(name,lo,[v-u for u,v in zip(lo,hi)])
            i=common(name,b)
            hits.append(i)
            paint(i,name+' overlap',collision)
            v=next(row for row in a.bodies() if row['id']==i)
            assert v['triangle_count'] and all(math.dist(v[k],limit)<.001 for k,limit in zip(['bbox_min','bbox_max'],expected))
            r['gauges'][name]=dict(bounds=[lo,hi],intersection=v,audited_overlap_mm3=audit['results'][name]['frame']['overlap'])
            clip=section(name,b,color)
            red=section(name+' conflict',i,collision)
            a.combine(sf,red,'cut',keep=True)
            a.combine(clip,red,'cut',keep=True)
        view(c,'01 Existing conflicts in section',sections,[-36,-270,94],[-36,15,94])
        view(c,'02 Local conflict',sections,[-3,-128,78],[-3,15,78])
        view(c,'03 Conflict volumes only',[f,*hits],[181,262,-61],[0,0,87],{i:[0,0,-42]for i in hits})
        view(c,'04 Frame only',[f],[181,262,-61],[0,0,87])
        c.call('recall_named_view',dict(name='01 Existing conflicts in section'))
        path=folder/'K20-package-section.limo'
        doc=json.loads(a.save(path))
        c.call('cad_new_project',{})
        replay(c,path)
        live={v['id']:v for v in a.bodies()}
        assert all(live[k]==v for k,v in original.items()) and all(live[i]['triangle_count']for i in sections)
        r.update(model=ref(path),views=[v['name']for v in doc['views']],features=len(doc['document']['history']['features']),
                 original_metrics_preserved=True)
        for v in r['sources'].values():read(v)
        read(r['parent'])
        save(folder/'views.json',r)
    show(path,folder,[(0,'section'),(1,'conflict'),(2,'below')])
if __name__=='__main__':run()
