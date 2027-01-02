"""Add the two contact gauges to the existing K36 document using native operations."""
from tire37 import D, F, V, k, h, stock, paint
import json
import sys
import zipfile
from datetime import datetime, timezone

MODEL = F/'Roller-300-K37.limo'
GROUP = [(70,'pair'), (71,'rim'), (72,'release')]


def build():
    r = stock()
    assert not F.exists()
    d = k.native(V['model'])
    with k.NativeCadClient(timeout_seconds=200) as c:
        # Load the active subset within the helper's payload bound.
        old = set(V['active'])
        k.open_model(c,k.crop(d,old))
        a = h.ExactMaker(c)
        a.ids = {b['id'] for b in a.bodies()}
        assert a.ids == old
        b = a.import_step('K37 Seated tire gauge', k.ROOT/r['contact']['step']['path'])
        a.call('solid_move_copy',dict(body_ids=[b],translation=dict(x=0,y=0,z=0),
               pivot=dict(x=0,y=0,z=123),rotation=[0,0,1,0],copy=True))
        right = a.added()
        assert (b,right)==(55,56)
        for i in [b,right]:
            paint(c,i)
        active = sorted(V['active']+[b,right])
        k.view(c,'71 K36 with removable tires',active,[-390,350,322],[0,0,123])
        k.view(c,'72 Tire on rim',[53,b],[187,508,241],[0,135,123])
        k.view(c,'73 Tire and wheel off drive',[53,b],[273,400,225],[0,167,123],
               {b:[0,92,0]})
        c.call('recall_named_view',dict(name='71 K36 with removable tires'))
        state = json.loads(c.call('cad_project_model',{})['value'])
        assert len(state['views']) == 3
        d['views'].extend(state['views'])
        hist = d['document']['history']
        for i in (55,56):
            feat = state['body_features'][i-57]
            row = state['document']['history']['features'][i-57]
            assert feat['feature_id']==row['id'] and feat.get('body_id',feat.get('result_body_ids',[0])[0])==i
            feat['feature_id'] = row['id'] = i
            feat['name'] = row['name'] = 'Import25' if i==55 else 'MoveCopy35'
            d['body_features'].append(feat)
            hist['features'].append(row)
            d['body_appearances'].extend(x for x in state['body_appearances'] if x['body_id']==i)
        hist['rollback_index'] = len(hist['features'])
        dst = d['assembly']['component_structure']
        src = state['assembly']['component_structure']
        for name in ('definitions','occurrences'):
            extra = [x for x in src[name] if x['id'] in (55,56)]
            assert len(extra)==2
            dst[name].extend(extra)
        dst.update(next_component_id=57,next_occurrence_id=57)
        with zipfile.ZipFile(k.ROOT/V['model']['path']) as z:
            manifest = json.loads(z.read('manifest.json'))
        manifest['saved_at'] = datetime.now(timezone.utc).isoformat()
        F.mkdir()
        with zipfile.ZipFile(MODEL,'x',zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json',json.dumps(manifest,indent=2))
            z.writestr('model.json',json.dumps(d,separators=(',',':')))
    with k.NativeCadClient(timeout_seconds=200) as c:
        p = {int(i):m for i,m in V['metrics'].items()}
        _,met = k.replay(c,k.crop(k.native(k.ref(MODEL)),set(active)),p)
        assert set(met)==set(active)
    k.save(F/'views.json',dict(runtime=V['runtime'],source=V['model'],script=k.ref(D/'review37.py'),
           model=k.ref(MODEL),contact=r['contact']['step'],features=56,active=active,metrics=met,
           views=[row['name'] for row in state['views']]))
    print('Assembly ready',len(active),met[55],met[56],flush=True)


if __name__ == '__main__':
    for op in sys.argv[1:]:
        {'build':build,'capture':lambda:k.show(MODEL,F,GROUP)}[op]()
