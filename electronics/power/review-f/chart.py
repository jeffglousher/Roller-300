import csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
d=list(csv.DictReader((root/'totals.csv').open()))
def bars(x):
    groups=[['Parts and sourcing','parts','procurement'],['Boards and setup','four_layer','setup','stencil','fixtures'],['Feeder loading','feeders'],['Solder and inspection','smt','hand','inspection','review_pack'],['Shipping','shipping'],['Programming and checkout','programming_and_test']]
    vals=[round(sum(float(x[key]) for key in keys),2) for _,*keys in groups]
    t=float(x['configured'])
    assert abs(sum(vals)-t)<.001
    return '<div class="bar">'+''.join(f'<div style="background:var(--chart-{i+1},{palette[i]});width:{100*v/t:.4f}%" title="{groups[i][0]} · ${v:.2f}"></div>' for i,v in enumerate(vals))+'</div>',[f'<span><i style="background:var(--chart-{i+1},{palette[i]})"></i>{g[0]}</span><b>${v:.2f}</b>' for i,(g,v) in enumerate(zip(groups,vals))]
palette=['#3876bd','#209e8c','#deb12b','#ae72d2','#c65351','#5c9b50']
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roller 300 · Power board costs</title>
<style>
body{font:13px/1.44 var(--font-sans,system-ui);font-variant-numeric:tabular-nums;max-width:760px;margin:auto}
header,.row{display:flex;gap:8px;align-items:baseline;justify-content:space-between}
header{flex-wrap:wrap;margin-bottom:8px}b,strong{font-weight:620}strong{font-size:17px}
small,footer{color:var(--muted-foreground,#737980);font-size:12px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}
.bar{height:18px;display:flex;gap:1px;border-radius:4px;overflow:hidden;margin:10px 0}
.costs{display:grid;grid-template-columns:1fr auto;gap:6px 5px;align-items:center}
b{text-align:right}i{display:inline-block;width:8px;height:8px;margin-right:7px;border-radius:2px}
.total{margin:11px 0 3px;border-top:1px solid var(--border,#9a9a9a55);padding-top:7px}
footer{margin-top:10px}figure{margin:16px 0 0;padding-top:13px;border-top:1px solid var(--border,#9a9a9a55)}
.pcb{position:relative;margin:0 auto;max-width:510px}img{width:100%;display:block}
.dot{position:absolute;transform:translate(-50%,-50%);line-height:1;display:grid;place-items:center;border-radius:50%;width:19px;height:19px;font-weight:bold;background:#ffdd73;color:#231c11;box-shadow:0 0 0 1px #000}
figcaption{font-size:12px;text-align:center}
@media(max-width:530px){.grid{grid-template-columns:1fr;gap:18px}}
</style>
<header><strong>Rev G · Fully assembled power boards</strong><small>Planning estimate in USD · Before tax and duty</small></header><div class="grid">"""
for row in d[2:]:
    bar,items=bars(row)
    html+=f"""<section><div class="row"><strong>{row['assembled']} assembled</strong><small>5 bare boards</small></div>{bar}
    <div class="costs">{''.join(items)}</div><div class="total row"><span>Batch total</span><strong>${row['configured']}</strong></div>
    <div class="row"><span>Each assembled board</span><b>${row['configured_each']}</b></div>
    <div class="row"><span>Rev F batch</span><b>${d[d.index(row)-2]['configured']}</b></div></section>"""
html+='''</div><footer>Includes factory soldering of all connectors and an allowance for USB power controller setup and basic checks. No supplier quote or hardware test yet.</footer>
<figure><header><strong>KiCad · Top side</strong><small>86 × 56 mm · 136 placements</small></header>
<div class="pcb"><img src="../rev-g/top.png" alt="Rev G board with power sensing near the upper left, Pi compensation right of center and RUN conditioning on the lower left">
<div class="dot" style="left:33.6%;top:25.4%">1</div><div class="dot" style="left:75%;top:56.2%">2</div><div class="dot" style="left:7.5%;top:74.4%">3</div></div>
<figcaption>1 &nbsp; Current monitor &nbsp; · &nbsp; 2 &nbsp; Pi compensation &nbsp; · &nbsp; 3 &nbsp; RUN buffer</figcaption></figure></html>'''
(root/'cost.html').write_text(html,encoding='utf8')

