"""Interactive crop of unmodified Limo-CAD captures and nominal extrusion paths."""
from paths_tpu import audit,D,load

def toolpaths(rows,radius):
    groups={}
    for (x,y),(u,v),w,role,e in rows:
        ink={'Sparse infill':'#e46028','Outer wall':'#164d65','Inner wall':'#34889e'}.get(role,'#729dac')
        key=(ink,round(w,3))
        groups.setdefault(key,[]).append(f'M{x} {-y}L{u} {-v}')
    return (f'<svg aria-hidden="true" viewBox="{-radius} {-radius} {radius*2} {radius*2}" stroke-linecap="round" fill="none">'+
        ''.join(f'<path stroke="{ink}" stroke-width="{w}" d="{"".join(paths)}"/>' for (ink,w),paths in groups.items())+'</svg>')

def page():
    data,lines=audit()
    assert data==load(D/'tpu-paths.json')
    out=['''<!doctype html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Roller K13 • 31 mm span</title>
<style>
body{color:var(--foreground,CanvasText);margin:0;font:14px/1.44 var(--font-sans,system-ui);font-variant-numeric:tabular-nums}
*{box-sizing:border-box}main{max-width:920px;margin:auto}button{font:inherit;font-size:13px;background:transparent;color:inherit;border:1px solid var(--border,#9fa9b3);border-radius:var(--radius,8px);padding:6px 9px;cursor:pointer;flex:auto}
button[aria-pressed=true]{color:white;background:#276379;border-color:transparent}button:focus-visible{outline:2px solid var(--ring,Highlight)}
nav,.spread{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}nav{margin-bottom:10px}figure{margin:0}
.stage{position:relative;overflow:hidden;border-radius:var(--radius,8px)}.stage img{position:absolute;max-width:none}.stage svg{position:absolute;inset:0;width:100%;height:100%;font:600 22px system-ui;text-anchor:middle;fill:#102234}
figcaption{margin-top:7px;min-height:3em}.spread{font-size:12px;font-weight:600;margin:9px 0 5px}
.stack{display:grid;grid-template-columns:10fr 21fr 10fr;gap:3px;text-align:center;border-radius:7px;overflow:hidden;font-size:13px}
.stack div{padding:6px 1px;background:#c4d0dc;color:#102234}.stack div:nth-child(2){background:#f5b384}
.stack b{display:block}footer{text-align:center;margin-top:6px;font-size:13px}
section{border-top:1px solid var(--border,#b4bdc6);margin-top:15px;padding-top:11px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:9px}.pair div{background:#eaf1f4;padding:9px;text-align:center;color:#123747;border-radius:var(--radius,8px);font-size:13px}
.pair svg{width:100%;height:158px;display:block}.pair span{display:block;font-size:12px}
.flex{margin:9px 0 0;font-size:13px}.flex b{color:var(--foreground,CanvasText)}
@media(max-width:480px){button{flex:1 0 28%;font-size:12px}.stack,.spread,footer{font-size:11px}.pair svg{height:128px}figcaption{font-size:13px;min-height:5.5em}.pair div,.pair span{font-size:11px}}
</style></head><body><main>''']
    def nav(titles,tag):
        out.append('<nav aria-label="'+('Assembly views' if tag=='m' else 'TPU components')+'">')
        for j,name in enumerate(titles):
            out.append(f'<button aria-pressed="{str(j==0).lower()}" aria-controls="{tag}{j}">{name}</button>')
        out.append('</nav>')
    views=[
       ('Stack','detail/stack.png',330,207,915,465,
         'The outer ends of the green caps catch the bearing outer rings. The orange tube separates the inner rings. Gray shows each complete 6907 envelope.',
         '''<g stroke="#fff" stroke-width="2.6" fill="none"><ellipse cx="438" cy="394" rx="19" ry="30"/><ellipse cx="1158" cy="394" rx="19" ry="30"/></g>
<text x="519" y="334">Cap</text><text x="1081" y="334">Cap</text>
<text x="526" y="480">A</text><text x="1070" y="480">B</text><text x="797" y="549">Spacer</text><text x="798" y="627">Hub</text>
<path stroke="white" stroke-width="2" fill="none" d="M526 274V241H698M895 241H1070V274"/><text x="797" y="249" style="fill:white">31 mm centers</text>'''),
       ('Lower seat','overview/base.png',350,221,890,453,
         'The lower seat is straight through. Support the hub and bearings until both caps are secured. The purple part is the wheel liner.',
         '<path stroke="white" stroke-width="2" stroke-dasharray="10 5" d="M448 511H1156"/><text x="796" y="575" style="fill:white">Continuous lower seat</text>'),
       ('Exploded','review/order.png',430,265,760,412,
         'Load A, the 21 mm inner spacer and B from the threaded end. The wheel center, nut and pin go on next.',''),
       ('Installed','review/drive.png',386,226,844,471,
         'The one-drive coupon includes the servo bed and extended bearing cradle. Use two identical caps, with the narrow ends facing away from each other.',''),
       ('Caps off','review/saddle.png',341,233,890,465,
         'Lift the supported drive vertically. The inner bearing, its cap and the two inboard M4 mounts moved 10 mm toward the servo.',''),
       ('Roller','review/whole.png',315,203,910,490,
         'The wheel and servo positions stay fixed. Nominal outside width is 296.60 mm. The full wheel is shown for design review only.','')]
    nav([v[0]for v in views],'m')
    for j,(name,path,x,y,w,h,msg,svg) in enumerate(views):
        out.append(f'<figure id="m{j}" {"hidden" if j else ""}><div class="stage" style="aspect-ratio:{w}/{h}"><img src="{path}" alt="{name}" style="width:{136000/w}%;left:{-100*x/w}%;top:{-100*y/h}%"><svg viewBox="{x} {y} {w} {h}">{svg}</svg></div><figcaption>{msg}</figcaption></figure>')
    out.append('''<div class="spread"><span>Servo side</span><span>41 mm shoulder to shoulder</span><span>Wheel side</span></div>
<div class="stack"><div>6907 A<b>10 mm</b></div><div>Inner spacer<b>21 mm</b></div><div>6907 B<b>10 mm</b></div></div>
<footer>41.30 mm cap pocket &nbsp;·&nbsp; 0.30 mm total axial allowance</footer>
<section>''')
    nav(['Wheel liner','Servo cushion'],'t')
    for j,(key,radius) in enumerate([('liner',17),('cushion',13)]):
        old,new=lines[key]
        v=data['installed'][key]
        out.append(f'<div id="t{j}" {"hidden" if j else ""}><div class="pair"><div><b>Previous · 4 walls</b>{toolpaths(old,radius)}<span>No sparse layers</span></div><div><b>K13 · 2 walls</b>{toolpaths(new,radius)}<span>{len(v["sparse_layers"])} of {v["layers"]} layers with gyroid</span></div></div><p class="flex"><b>{v["reduction_pct"]}% less model extrusion.</b> Layer 13 from the saved slices. Blue shows walls and dense fill. Orange shows sparse paths. Light gaps show room for the TPU to move. Actual stiffness and recovery need a bench check.</p></div>')
    out.append('''</section></main><script>document.querySelectorAll('nav').forEach(n=>{const buttons=n.querySelectorAll('button');buttons.forEach(b=>b.onclick=()=>buttons.forEach(p=>{p.setAttribute('aria-pressed',String(p===b));document.getElementById(p.getAttribute('aria-controls')).hidden=p!==b}))})</script></body></html>''')
    return '\n'.join(out)
if __name__=='__main__':
    (D/'review.html').write_text(page(),encoding='utf8')
