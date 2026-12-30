"""Build the local review page from the latest checked estimates and native KiCad view."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
r=json.loads((here/'budget.json').read_bytes())
a=json.loads((here/'audit.json').read_bytes())
p=r['mission']['M10064C']
j=r['faults']['two jams high']
b=r['breaker']
limit=r['pps_target_A']*r['pps_target_V']
rows=[
  ('Trip average',p['expected']['weighted_W'],1),
  ('Trip with margin',p['design']['weighted_W'],2),
  ('Hard pull with margin',p['design']['hard_W'],2),
  ('One wheel jammed',r['faults']['one jam']['usb_W'],3),
  ('Both wheels jammed',j['usb_W'],3)]
bars=''.join(f'<div class="row"><span>{name}</span><div class="track"><i style="width:{v/limit*100:.2f}%;background:var(--chart-{c},{["","#2a8ba3","#669d4c","#cf8336"][c]})"></i></div><strong>{v:.1f} W</strong></div>' for name,v,c in rows)
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Roller 300 · E04 F power study</title>
<style>
body{font-family:var(--font-sans,system-ui,sans-serif);font-size:13px;line-height:1.42;margin:0 auto;max-width:770px;font-variant-numeric:tabular-nums}
header,.note{display:flex;align-items:baseline;justify-content:space-between;gap:6px;flex-wrap:wrap}
h2{font-size:16px;margin:0;font-weight:630}small,.note,figcaption{color:var(--muted-foreground,#707781);font-size:12px}
.bars{margin:10px 0}.row{display:grid;grid-template-columns:154px 1fr 56px;gap:10px;align-items:center;height:29px}
.track{height:12px;background:var(--muted,#e6ebef);border-right:2px solid var(--muted-foreground,#737781)}
i{display:block;height:100%}strong{text-align:right;font-weight:620}
p{margin:8px 0 14px}.board{position:relative;max-width:604px;margin:auto}
img{width:100%;display:block}
.dot{box-sizing:border-box;position:absolute;width:5%;aspect-ratio:1;top:74.7%;transform:translate(-50%,-50%);border:2px solid #ffda6b;border-radius:50%;box-shadow:0 0 0 1px #171d21}
figure{border-top:1px solid var(--border,#9996);margin:12px 0 0;padding-top:13px}
@media(max-width:480px){.row{font-size:11px;grid-template-columns:119px 1fr 45px;gap:5px}h2{font-size:14px}small,figcaption{font-size:11px}}
</style>
"""
html+=f"""<header><h2>Estimated draw at USB-C</h2><small>14 V × 5 A PPS target · {limit:.0f} W</small></header>
<div class="bars">{bars}</div>
<div class="note"><span>Pixracer Pro · 20% stationary, 55% rolling, 25% hard pull</span><span>Design factor ×{r['factor']}</span></div>
<p>Both wheels at 3 A leave <b>{j['reserve_W']:.1f} W</b> at the proposed source and <b>0 A</b> of drive converter margin. Jam cases use full controller allocations and have no duty discount.</p>
<figure><header><h2>Power board · E04 Rev F</h2><small>{a['mm'][0]} × {a['mm'][1]} mm · KiCad top view</small></header>
<div class="board"><img src="top.png" alt="KiCad top view with the left and right eFuses circled just above the two servo plugs">
<div class="dot" style="left:55.7%"></div><div class="dot" style="left:64.2%"></div></div>
<figcaption>U11 and U12 are circled in gold. Each watches one wheel. Either trip requests shutdown of both. A fresh RUN edge is required. Estimated continuous overload timing is {b['itimer_ms'][1]:.0f} ms nominal after startup. Pulsed stalls can escape detection. Unpowered design study.</figcaption></figure></html>"""
(here/'review.html').write_text(html+'\n',encoding='utf8')

