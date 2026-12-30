"""Build the standalone local estimate calculator from per-batch cost rows."""
import csv, json
from pathlib import Path
here=Path(__file__).resolve().parent
with (here/'batch.csv').open(encoding="utf8") as file:
    rows=list(csv.DictReader(file))
cases=[]
fields='parts sourcing bare assembly inspection freight programming_checkout'.split()
for g,h in zip(rows[::2],rows[1::2]):
    assert g['case']==h['case'] and (g['board'],h['board'])==('G','R09')
    cases.append([[int(round(100*float(row[f]))) for f in fields] for row in (g,h)])
assert len(cases)==6 and sum(map(sum,cases[0]))==58709 and sum(map(sum,cases[3]))==40308
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Roller 300 · Assembly costs</title>
<style>
*{box-sizing:border-box}
body{margin:0;font:13px/1.4 var(--font-sans,system-ui,sans-serif);color:var(--foreground,inherit);font-variant-numeric:tabular-nums}
h2{font-size:16px;margin:0 0 2px;font-weight:650}
.note,small{color:var(--muted-foreground,#797e86);font-size:12px}
.legend{display:flex;gap:12px;flex-wrap:wrap;margin:13px 0 7px;font-size:12px}
i{display:inline-block;margin-right:5px;height:9px;width:9px;border-radius:2px}
.bar{display:grid;grid-template-columns:155px minmax(0,1fr) 65px;gap:9px;align-items:center;height:29px}
.bar b{text-align:right}.strip{display:flex;height:13px;gap:0;border-radius:3px;overflow:hidden}
#bars{min-height:145px}.sep{border-top:1px solid var(--border,#8885);margin:14px 0 10px}
.head{display:flex;justify-content:space-between;gap:6px;align-items:center;flex-wrap:wrap}
select,input,button{font:inherit;color:inherit;background:var(--background,transparent);border:1px solid var(--border,#8888);border-radius:5px;padding:4px 6px}
select{max-width:100%;flex:auto}button{cursor:pointer}
form{display:grid;grid-template-columns:minmax(120px,1fr) minmax(64px,110px) minmax(64px,110px) minmax(58px,85px);align-items:center;gap:4px 10px;margin:10px 0 9px;text-align:right}
form input{min-width:0;width:100%;text-align:right;font-variant-numeric:tabular-nums}
form .first{text-align:left}form .total{font-weight:650;padding-top:5px}
input:focus,select:focus,button:focus{outline:2px solid var(--ring,#4386d6)}
footer{display:flex;flex-wrap:wrap;justify-content:space-between;margin:9px 0 6px;gap:4px}
footer b{font-size:15px}.caption{min-height:42px}
@media(max-width:460px){body{font-size:12px}.bar{grid-template-columns:113px 1fr 52px;gap:4px}.legend{gap:5px 11px}form{grid-template-columns:minmax(94px,1fr) 64px 64px 54px;gap:4px 5px}input{padding:4px 2px}.caption{min-height:60px}}
</style>
<h2>Two power boards and two carriers</h2>
<div class="note">USD for four assembled boards · estimates before tax and duty</div>
<div class="legend" id="legend"></div><div id="bars"></div>
<div class="sep"></div>
<div class="head"><strong>Compare costs</strong><select aria-label="Estimate" id="pick"></select><button type="button" id="reset">Reset</button></div>
<form id="calc"></form>
<footer aria-live="polite"><b id="each"></b><span id="saving"></span></footer>
<div class="caption note" id="note"></div>
<script>
const data=DATAINPUT;
const el=id=>document.getElementById(id), dollars=v=>'$'+(v/100).toFixed(2);
const names=['Original estimate','Same parts, new prices','Separate eligible orders','Split between suppliers','Lower checkout allowance','Negotiation goal'];
const notes=[
'Original model with two Standard assembly jobs and a $70 power programming and test allowance.',
'20 lower small-lot references. The factory would need to match them. No circuit changes.',
'Two $29 PCBWay promotions at separate eligible times. Both batches meet the numeric limits. Eligibility is unconfirmed.',
'Assumes a PCBasic first-order assembly waiver on power, a $29 PCBWay carrier job and $48 per design for bare boards. Needs quotes.',
'Same split, with $24 for programming and checkout instead of $70. A sensitivity check only. No tests removed.',
'Unquoted targets. Requires the power assembly waiver, $20 power PCB batch, $15 per shipment and $24 checkout.'];
const fields=['Parts','Sourcing reserve','Bare boards','Assembly & setup','Inspection','Shipping','Program & test'];
const colors=['var(--chart-1,#347be3)','var(--chart-2,#239b8a)','var(--chart-3,#dc9633)','var(--chart-4,#906ace)'];
const sum=a=>a.reduce((a,b)=>a+b,0),tot=v=>v[0].map((x,i)=>x+v[1][i]);
const basis=sum(tot(data[0]));
el('legend').innerHTML=['Parts & reserve','Boards & assembly','Inspection & freight','Program & test'].map((t,i)=>'<span><i style="background:'+colors[i]+'"></i>'+t+'</span>').join('');
function bars(val){
let list=[0,1,2,3].map(i=>[['Original','Reprice only','Staggered offers','Split suppliers'][i],data[i]]);
if(!list.some(r=>JSON.stringify(r[1])===JSON.stringify(val)))list.push([pick.value==='5'&&el('note').textContent.startsWith('Unquoted')?'Quote target':'Your estimate',val]);
const scale=Math.max(...list.map(r=>sum(tot(r[1]))),1);
el('bars').innerHTML=list.map(([label,row])=>{
const t=tot(row),vals=[t[0]+t[1],t[2]+t[3],t[4]+t[5],t[6]];
return '<div class="bar"><span>'+label+'</span><div class="strip" style="width:'+100*sum(t)/scale+'%">'+vals.map((v,j)=>'<span title="'+dollars(v)+'" style="background:'+colors[j]+';flex:'+v+'"></span>').join('')+'</div><b>'+dollars(sum(t))+'</b></div>'}).join('')}
const f=el('calc'),pick=el('pick');
function update(){
const v=[0,1].map(j=>fields.map((_,i)=>Math.round(100*(el('c'+j+i).valueAsNumber||0))));
const t=tot(v),s=sum(t);
if(!f.checkValidity()){el('each').textContent='Check the amounts';el('saving').textContent='';return}
t.forEach((x,i)=>el('t'+i).textContent=dollars(x));
[sum(v[0]),sum(v[1]),s].forEach((x,i)=>el('b'+i).textContent=dollars(x));
el('each').textContent=dollars(Math.round(s/2))+' per robot';
el('saving').textContent=dollars(Math.abs(basis-s))+(basis>=s?' below':' above')+' the original estimate';
bars(v)}
function show(){
const k=Number(pick.value);
f.innerHTML='<small class="first">USD per batch</small><small>Power ×2</small><small>Hub ×2</small><small>Total</small>'+fields.map((label,i)=>'<span class="first">'+label+'</span>'+[0,1].map(j=>'<input required inputmode="decimal" type="number" min="0" max="9999" step=".01" id="c'+j+i+'" aria-label="'+label+(j?' carriers':' power boards')+'" value="'+(data[k][j][i]/100).toFixed(2)+'">').join('')+'<span id="t'+i+'"></span>').join('')+'<span class="first total">Batch total</span>'+[0,1,2].map(i=>'<span class="total" id="b'+i+'"></span>').join('');
el('note').textContent=notes[k]; update()}
pick.innerHTML=names.map((n,i)=>'<option value="'+i+'">'+n+'</option>').join('');
pick.value='5';pick.onchange=show;el('reset').onclick=show;
f.onsubmit=e=>e.preventDefault();f.oninput=()=>{el('note').textContent='Custom inputs. Each column covers two boards. The comparison keeps the original four reference cases.';update()};show();
</script></html>"""
(here/'compare.html').write_text(html.replace('DATAINPUT',json.dumps(cases))+'\n',encoding='utf8')

