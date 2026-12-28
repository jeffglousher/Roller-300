"""Read exported drills and test removal of both planes on an isolated copy."""
from pathlib import Path
from collections import Counter
import hashlib, os, subprocess, sys, json, tempfile, re, shutil, csv
import pcbnew as k
here=Path(__file__).resolve().parent
def run():
    assert __debug__
    checks=json.loads((here/'checks.json').read_bytes())
    source=here/'Hub.kicad_pcb'
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert digest(source)==checks['source'][source.name]
    counts={}
    for p in (here/'HOLD').glob('*.drl'):
        assert digest(p)==checks['plots'][p.name]
        dr=p.read_text()
        counts[p.name]=len(re.findall('^X',dr,re.M))
    b=k.LoadBoard(str(source))
    vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
    holes=Counter()
    length=Counter()
    for t in b.GetTracks():
        if t.GetClass()!='PCB_VIA':
            length[b.GetLayerName(t.GetLayer())]+=k.ToMM(t.GetLength())
    for f in b.GetFootprints():
        if not f.IsDNP():assert f.GetLayer()==k.F_Cu
        for pad in f.Pads():
            if pad.GetDrillSize().x:holes[pad.GetAttribute()]+=1
            assert not any(pad.HitTest(v.GetPosition(),k.FromMM(.16)) for v in vias)
    assert len(vias)+sum(holes.values())==sum(counts.values())
    assert all(t.GetViaType()==k.VIATYPE_THROUGH and k.ToMM(t.GetDrillValue())==.30 for t in vias)
    # Geometric screen, not impedance analysis. Check centerlines at 50 um spacing.
    import math
    ground=next(z for z in b.Zones() if z.GetLayer()==k.In1_Cu)
    assert ground.GetNetname()=='/GND' and ground.IsFilled()
    def screen(zone,layer):
        total=0;miss=[]
        for t in b.GetTracks():
            if t.GetNetname() not in ('/DP','/DM') or t.GetLayer()!=k.F_Cu or t.GetClass()=='PCB_VIA':continue
            a,d=t.GetStart(),t.GetEnd()
            steps=math.ceil(k.ToMM(t.GetLength())/.05)
            for i in range(steps+1):
                x=round(a.x+(d.x-a.x)*i/steps); y=round(a.y+(d.y-a.y)*i/steps)
                if not 107e6<y<145e6:continue
                total+=1
                if not zone.HitTestFilledArea(layer,k.VECTOR2I(x,y)):miss.append([round(x/1e6,2),round(y/1e6,2)])
        assert total>1900
        return dict(samples=total,over_void=len(miss),example=miss[:2])
    full=screen(ground,k.In1_Cu)
    with tempfile.TemporaryDirectory() as scratch:
        tmp=Path(scratch)
        for z in list(b.Zones()):
            if z.GetLayer() in [k.In1_Cu,k.In2_Cu]:b.Delete(z)
        b.SetCopperLayerCount(2)
        assert b.GetCopperLayerCount()==2
        k.ZONE_FILLER(b).Fill(b.Zones())
        outer=screen(next(z for z in b.Zones() if z.GetLayer()==k.B_Cu and z.GetNetname()=='/GND'),k.B_Cu)
        k.SaveBoard(str(tmp/source.name),b)
        shutil.copyfile(here/'Hub.kicad_pro',tmp/'Hub.kicad_pro')
        subprocess.run([str(Path(sys.executable).with_name("kicad-cli.exe")),'pcb','drc','--refill-zones','-o',str(tmp/'report'),str(tmp/source.name)],check=True)
        dr=(tmp/'report').read_text()
        missing=dr.count('[unconnected_items]')
        details=dr.split('[unconnected_items]')[1:]
        missing_nets=Counter(re.search(r'\[/(.*?)\]',s)[1] for s in details)
    assert digest(source)==checks['source'][source.name]
    # Debit 5% of outline area for edge and pocket loss, and include routed features as if drilled.
    conservative_holes=sum(counts.values())+14+4
    result={'release':False,'source':digest(source),'vias':len(vias),'via_drill_mm':.30,
        'via_nets':dict(Counter(t.GetNetname()[1:] for t in vias)),
        'track_mm':{key:round(v,2) for key,v in length.items()},'drills':counts,
        'conservative_holes_per_m2':round(conservative_holes/(.086*.095*.95)),
        'extra_charge_threshold_per_m2':150000,'two_layer_no_reroute_open':missing,
        'two_layer_open_by_net':missing_nets,'GND_centers_4L':full,'GND_centers_2L':outer,
        'source_rules':'https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra'}
    print(result)
    (here/'dfm.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
