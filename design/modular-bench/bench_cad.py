"""Assemble just the left-hand P1 trial in a fresh document. No project rewrites."""
from fixture import *

def assemble(folder):
    assert __debug__ and not folder.exists()
    folder.mkdir()
    path=folder/'Roller-300-P1.limo'
    dest=folder/'views.json'
    r=start(__file__)|dict(stock=stock(),ids={})
    r['inputs']+=[ref(BENCH/'fixture.py'),ref(BENCH/'stock/build.json')]
    try:
        with NativeCadClient(timeout_seconds=160) as c:
            c.call('cad_new_project',{})
            a=Maker(c)
            ids=r['ids']
            def role(k):return k.split('.')[0]
            def select(roles):
                return [b for k,b in ids.items() if role(k) in roles.split()]
            def explode(title,order,eye,at):
                m={b:[0,order[role(k)],0] for k,b in ids.items() if role(k) in order}
                view(c,title,m.keys(),eye,at,m)
            for key,row in (r['files']|r['stock']).items():
                read(row)
                b=a.import_ref('P1 '+key,ROOT/row['path'])
                if key=='capbolt':
                    for i in range(3):ids[key+'.'+str(i)]=a.pattern(b,i*math.tau/3) if i else b
                elif key in layout():
                    for i,pos in enumerate(layout()[key]):ids[key+'.'+str(i)]=shifted(c,a,b,pos)if i else b
                else:ids[key]=b
            assert len(ids)==33 and set(ids.values())==a.ids
            for k,b in ids.items():
                if role(k)in ('cushion_contact','liner_contact'):
                    COLORS['tread']=(217,74,112)if k=='cushion_contact' else (147,110,228)
                    decorate(c,'tread',b)
                elif role(k) in r['stock']:
                    rgb={'plate':(79,91,110),'strap':(167,181,198),'fastener-space':(45,53,66)}[role(k)]
                    c.call('set_body_appearance',dict(body_id=b,color=dict(zip('rgba',(*rgb,255))),
                        material_name='Bench reference',brand='Review',color_name=role(k),
                        filament_type='REFERENCE',filament_id=None,density_g_cm3=None,diameter_mm=1.75))
                else:decorate(c,'wheel' if k=='stub' else role(k),b)
            drive=[b for k,b in ids.items() if role(k)not in r['stock']]
            home='01 Bench fixture - guard omitted'
            view(c,home,ids.values(),[352,224,273],[0,25,95])
            view(c,'02 Single drive installed',drive,[301,189,219],[0,20,96])
            order=dict(servo=-53,donor=-45,cushion_contact=-22,receiver=0,liner_contact=30,stub=50)
            explode('03 Free assembly order - seated sleeve profiles',order,[260,190,223],[0,70,123])
            view(c,'04 Clamped and aligned',select('servo donor cushion_contact receiver liner_contact axle stub bearing1 inner outer bearing2'),
                [174,164,181],[0,84,119])
            view(c,'05 Output and external nut',select('carrier cap capbolt stub axle receiver liner_contact'),
                [92,243,177],[0,104,115])
            view(c,'06 Under-plate reliefs',ids.values(),[234,132,-261],[0,29,87])
            carriage=select('carrier cap capbolt stub axle receiver liner_contact cushion_contact bearing1 inner outer bearing2')
            view(c,'07 Straps off - withdraw cartridge 64 mm',[b for b in drive if b not in (ids['hold.2'],ids['hold.3'])],
                [340,185,229],[0,48,88],{b:[0,64,0]for b in carriage})
            c.call('recall_named_view',dict(name=home))
            doc=json.loads(a.save(path))
            r.update(model=ref(path),features=len(doc['document']['history']['features']),views=[v['name']for v in doc['views']])
            save(dest,r)
            c.call('cad_new_project',{})
            replay(c,path)
            p={v['id']:v for v in a.bodies()}
            assert set(p)==set(ids.values()) and all(v['triangle_count']for v in p.values())
            r['poses']={k:p[v]for k,v in ids.items()}
        preserve(r)
        for v in r['stock'].values():read(v)
        r['status']='replayed'
        print('features',r['features'],'bodies',len(ids),'views',len(r['views']),flush=True)
    except BaseException as e:
        r.update(status='incomplete',error=repr(e)[:420])
        raise
    finally:save(dest,r)
    show(path,folder,[(0,'bench'),(1,'drive'),(2,'coupler'),(3,'clamped'),(5,'underside')])

if __name__=='__main__':assemble(BENCH/'P1')
