"""Offline verification of the two-unit review, including saved native CAD axes."""
import csv
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import verify as v
import lighting


def rows(path):
    with (HERE / path).open(encoding="utf8",newline="") as f:
        data = list(csv.DictReader(f))
    v.require(all(None not in r and all(r.values()) for r in data),path)
    return data


def check_lists():
    survey = json.loads((HERE/'survey.json').read_bytes())
    for key, diameter in [('original',3.25),('pro',4.1)]:
        v.require(survey[key]['pitch_xy']==[30.5]*2, key)
        v.require(all(abs(row[2]-diameter)<.01 for row in survey[key]['center_x_y_diameter']),key)
    pins = {(r['reference'],r['pin']): r['net'] for r in rows('../core-pin-map.csv')}
    v.require([pins['J4',str(i)] for i in range(1,7)] ==
              ['NC','FC_TX','FC_RX','NC','NC','GND'], 'GH6')
    v.require([pins['J1',str(i)] for i in (8,10,12,13)] ==
              ['PI_TX','PI_RX','NC','EN_A'], 'Pi UART or light status')
    v.require([pins['R5','1'],pins['R5','2'],pins['R6','1'],pins['R6','2']] ==
              ['PI_TX','FC_RX','PI_RX','FC_TX'], 'UART crossover')
    v.require(sum(int(r['qty']) for r in rows('../core-base-bom.csv'))==18,'core BOM')
    stock = {r['id']:r for r in rows('../../inventory.csv')}
    parts = rows('components.csv')
    v.require(len({r['item'] for r in parts})==len(parts),'item names')
    for r in parts:
        k = r['inventory']
        v.require(k=='-' or k in stock,k)
        v.require(int(r['original'])+int(r['pro'])==int(r['total']),r)
        if r['recorded']!='?':
            v.require(stock[k]['recorded_on_hand']==r['recorded'],k)
    v.require(sum(int(r['total']) for r in parts if r['inventory'] in ('E02','E02P'))==2,'controllers')
    print('PASS',len(parts),'package lines, 36 core components, 2 controllers and one serial pin map')


def check_cad(folder='tray', captures=True):
    d=HERE/folder
    s=json.loads((d/'study.json').read_bytes())
    for src in [s['source'],s['model'],s['original'],*s['inputs']]:
        v.require(src==v.identity(v.ROOT/src['path']),src['path'])
    v.require(not s['released'] and s['runtime']==v.get('layout.json')['application'],'runtime')
    with ZipFile(d/'Package.limo') as f:
        j=json.loads(f.read('model.json'))
    v.require(s['features']==len(j['document']['history']['features']),'native history')
    names=s['parts']
    circles={sk['name']: (list(e['center'].values()),e['radius']*2) for sk in j['sketches']
             for _,e in sk['snapshot']['entities'] if e['type']=='circle'}
    ctr=json.loads((v.ROOT/'parameters.json').read_bytes())['electronics_carrier']
    def bore(name,x,y,diam):
        xy,dia=circles[name]
        v.require(xy==[x,y] and abs(dia-diam)<1e-5,name)
    v.require(len(s['holes'])==14,'tray hole count')
    for i,(k,diam,x,y) in enumerate(s['holes']):
        bore(k+' clearance '+str(i),x,y,diam)
    for group,post in [('Pi',6.2),('Pix',7.4)]:
        for idx,(x,y) in enumerate(ctr[group+'_support_points_xy_mm']):
            bore(group+' seat '+str(idx),x,y,post)
            v.require(any(k==group and [x,y]==[a,b] for k,_,a,b in s['holes']),group)
            if group=='Pix':
                for name,diam in [('Pro',4.1),('Original',3.25)]:
                    bore(name+' hole '+str(idx),x,y,diam)
    for letter,y in [('L',29),('R',-29)]:
        for x in (43,73):
            for label in ('Fastener ','Shoe mount '):
                bore(label+letter+str(x),x,y,3)
    v.require(not any(r[-1] for r in s['pairs']),'tray or test plug overlap')
    measurements={frozenset((a,b)):c for a,b,c,_ in s['pairs']}
    for key in ['Pi','Original','Pro','ForkL','ForkR']:
        v.require(abs(measurements[frozenset((key,'Tray'))])<.001,key)
    if captures:
        record=json.loads((d/'captures.json').read_bytes())
        v.require(record['model']==s['model'] and record['errors']==0,'capture model')
        for k in ('installed','tray','lift'):
            v.require(record['images'][k]==v.identity(d/(k+'.png')),k)
    m3=v.get('../../design/modular-fit/M3/views.json')
    v.require(v.identity(v.ROOT/m3['model']['path'])==m3['model'],'M3')
    machine=v.boxes(dict(ids={key:key for key in m3['poses']},poses=m3['poses']))
    v.require(len(machine)==77,'M3 count')
    print('PASS',s['features'],'native features, 14 holes, both controller patterns,',
          len(s['pairs']),'new exact pairs')
    print('Tray separations',[(a if b=='Tray' else b,round(gap,3))
                              for a,b,gap,_ in s['pairs'] if 'Tray' in (a,b)])
    for n,other in [(5,'Original'),(6,'Pro')]:
        active={k:i for k,i in names.items() if k!=other}
        v.require(set(active.values())==set(j['views'][n]['visible_body_ids']),'view')
        h=v.boxes(dict(ids=active,poses=s['poses']))
        span=[round(max(hi[i] for lo,hi in h.values())-min(lo[i] for lo,hi in h.values()),2)
              for i in range(3)]
        g=v.screen((h,machine))
        v.require(not g['contact_candidates'] and not g['lift_44_candidates'],'M3 envelope')
        v.require(not any(row['possible_obstructions'] for row in g['cases'][:4]),'optical check')
        # For shadow checks split the open tray into conservative solid boxes
        # for the main web, arms and posts. The emitters themselves cannot occlude their rays.
        for k in ('Tray','FillLeft','FillRight'):
            del h[k]
        h['web']=[[-24,-58,147],[24,57,158.5]]
        for y in (-29,29):
            h[str(y)]=[[23,y-5,147],[47,y+5,150]]
            h['post'+str(y)]=[[39,y-4,149],[47,y+4,164]]
        shadow=[r['blocked'] for r in lighting.study((h,machine)) if r['pattern']=='offset']
        print(j['views'][n]['name'],span,'mm, 77 M3 bounds clear, level and pitched shadows',shadow)


if __name__=='__main__':
    check_lists()
    check_cad()
