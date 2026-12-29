"""A separate review-only longitudinal cut of native installed parts, along x=0."""
from base10 import *
def cut(folder):
    folder.mkdir()
    model=folder/'Bearing-section.limo'
    report=folder/'views.json'
    r=receipt(__file__)|dict(files=selected10(),ids={},inputs=[ref(D/'base10.py')])
    try:
        with NativeCadClient(timeout_seconds=240) as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            ids=r['ids']
            colors={'receiver':(246,169,48),'bearing1':(167,183,200),'bearing2':(167,183,200),
                    'inner':(220,104,39),'keeper-in':(28,118,126),
                    'keeper-out':(28,118,126),'frame-coupon':(45,78,106),'wheel-center':(66,166,139),
                    'liner_contact':(190,115,222),'nut':(61,108,199),'key':(219,63,73)}
            COLORS.update(colors)
            for k in colors:
                v=r['files'][k]
                read(v)
                b=a.import_ref(k,ROOT/v['path'])
                tool=a.box(k+' section',[-80,78,78],[80,80,90])
                a.combine(b,tool,'intersect')
                ids[k]=b
                decorate(c,k,b)
            assert a.ids==set(ids.values())
            allparts=list(ids.values())
            view(c,'01 Section through both bearings',allparts,[155,113,123],[0,113,123])
            view(c,'02 Cutaway',allparts,[159,182,171],[-5,112,121])
            view(c,'03 Release wheel',allparts,[190,164,170],[0,140,123],
                 {ids[k]:[0,y,0] for k,y in [('wheel-center',30),('liner_contact',30),('nut',48),('key',68)]})
            view(c,'04 Fixed pocket',[ids[k] for k in ('bearing1','bearing2','frame-coupon','keeper-in','keeper-out')],
                [140,106,123],[0,106,123])
            view(c,'05 Hub retention',[ids[k] for k in ('bearing1','bearing2','inner','receiver','wheel-center','nut','key','liner_contact')],
                [144,112,123],[0,112,123])
            c.call('recall_named_view',dict(name='01 Section through both bearings'))
            raw=json.loads(c.call('cad_project_model',{})['value'])
            c.call('project_set_visibility',raw['visibility']|dict(hidden_sketch_names=[v['name']for v in raw['sketches']]))
            doc=json.loads(a.save(model))
            r.update(model=ref(model),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
            c.call('cad_new_project',{})
            replay(c,model)
            assert {v['id']for v in a.bodies() if v['triangle_count']}==set(ids.values())
        finish(r)
        for v in r['files'].values():read(v)
        r['status']='replayed'
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:450])
        raise
    finally:save(report,r)
    show(model,folder,[(0,'section'),(1,'perspective'),(3,'housing'),(4,'rotor')])
if __name__=='__main__':cut(D/sys.argv[1])
