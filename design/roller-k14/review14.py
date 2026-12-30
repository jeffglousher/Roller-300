"""Build the portable review from native captures and deposited model paths."""
from paths14 import *
import html

def drawing(layer,key):
    # Group contiguous extrusions into polylines without changing the coordinates.
    paths=[]
    for p,q,w,role,e in layer:
        col='#ef9069' if role=='Sparse infill' else '#799ab9' if 'wall' in role.lower() else '#bbc8d1'
        if paths and paths[-1][:2]==[w,col] and paths[-1][-1][-1]==p:
            paths[-1][-1].append(q)
        else:paths.append([w,col,[p,q]])
    size=14 if key=='cushion' else 19
    out=[f'<svg viewBox="{-size} {-size} {2*size} {2*size}" aria-label="{key} slice" role="img"><g transform="scale(1,-1)" fill="none" stroke-linecap="round" stroke-linejoin="round">']
    for w,col,xy in paths:
        coords=' '.join(f'{x},{y}'for x,y in xy)
        out.append(f'<polyline stroke="{col}" stroke-width="{w}" points="{coords}"/>')
    return ''.join(out)+'</g></svg>'

def build():
    cards=[
        ('Sleeves','survey/wear','Servo cushion at left, wheel liner at right. Both show the peg entry bevel. Colors identify parts in CAD.'),
        ('Hub','survey/input','Fit the thicker cushion to the 21 mm socket. Keep the 14 mm servo peg.'),
        ('Chassis','survey/frame','Production cut. Both servo rails remain. The open arch sits below the bearing seat.'),
        ('Section','detail/section','Blue adapter, pink input, gold hub, silver bearings 31 mm apart, violet liner and blue wheel center.'),
        ('Arch','overview/foot','Two 6 mm feet, a 45 degree roof and 6.25 mm below the seat at its closest point.'),
        ('Drive','review/drive','Direct drive with two 6907 bearings. The servo spline remains a receiving check.'),
        ('Assembly','review/order','Assembly order. Support both bearings whenever a cap is removed.'),
        ('Roller','review/whole','Full Roller for reference. Print the cut and the wheel center for this trial.')]
    result,paths=audit()
    old=tp.collect(K13/'plates'/(KEY+'.gcode.3mf'),OBJECTS)
    s="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roller K14 / Trial review</title>
<style>
body{margin:2rem auto;max-width:930px;padding:0 16px;color:#e7eff5;background:#12191f;font:16px/1.52 system-ui}
h1{letter-spacing:-.035em;font-size:clamp(26px,5vw,42px);margin:.35em 0}strong{color:#ffad85}
h2{margin:1.4em 0 .3em}button,a{font:inherit;color:#bdd7ec}button{background:transparent;border:1px solid #496279;padding:.35em .7em;border-radius:8px;cursor:pointer}
button[aria-pressed=true]{background:#d3e5f1;color:#162630}nav{display:flex;gap:5px;flex-wrap:wrap}
figure{margin:12px 0}img{width:100%;display:block}figcaption{margin-top:8px;color:#c3d0da}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px}svg{display:block;width:100%;margin-top:8px}small{color:#aabfce}
progress{width:100%;height:14px;accent-color:#85adce}progress.new{accent-color:#ef9069}
[hidden]{display:none}
</style>
<small>ROLLER 300 &nbsp; / &nbsp; K14 &nbsp; / &nbsp; UNPOWERED FIT</small>
<h1>One drive, two replaceable sleeves</h1>
<p>Use the K14 hub with its matching cushion. The first trial uses the integrated half-frame and a wheel center. No rigid overload stop.</p>
<nav>"""
    for i,(name,_,_)in enumerate(cards):s+=f'<button onclick="pick({i})" aria-pressed="{str(i==0).lower()}">{name}</button>'
    s+='</nav>'
    for i,(name,path,text)in enumerate(cards):
        s+=f'<figure {"" if i==0 else "hidden"}><img src="{path}.png" alt="{name}"><figcaption>{html.escape(text)}</figcaption></figure>'
    s+="""
<script>function pick(i){document.querySelectorAll('figure').forEach((el,j)=>el.hidden=i!==j);document.querySelectorAll('button').forEach((el,j)=>el.setAttribute('aria-pressed',i===j))}</script>
<h2>What fits inside the walls?</h2>
<p>Layer 13 of the X2D slice. <strong>Orange shows sparse gyroid.</strong> Blue shows perimeter paths. Gray shows other model paths. Nominal line widths, magnified to fit each column.</p>
<section>"""
    for label,layer,key in [('K13 input / 15%',old,'cushion'),('K14 input / 35%',paths,'cushion'),('K13 wheel / 15%',old,'liner'),('K14 wheel / 45%',paths,'liner')]:
        s+='<div>'+label+drawing(layer[key][12],key)+'</div>'
    s+="""</section><p>Each new insert keeps two walls. The input lands gain 1 mm. The wheel side keeps its thinner geometry for bearing clearance. Check twist, slip and recovery by hand.</p>
<h2>Half-frame filament estimate</h2>
K13 &nbsp; 136.62 g <progress value="136.62" max="140"></progress>
K14 &nbsp; 125.69 g <progress class="new" value="125.69" max="140"></progress>
<p>Five jobs total 217.02 g and 9 h 09 min 39 s. No supports or printer submission. The servo spline and physical clearances remain open.</p>
<a href="review/Roller-300-K14.limo">Native assembly</a> &nbsp; <a href="PRINT.md">Fit card</a> &nbsp; <a href="Roller-K14-6907-X2D.zip">X2D pack</a>
</html>"""
    return s

if __name__=='__main__':
    page=D/'review.html'
    s=build()
    if sys.argv[1:]==['--write']:
        assert not page.exists()
        page.write_text(s,encoding='utf8')
    assert page.read_text(encoding='utf8')==s
