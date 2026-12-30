import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
import assert from 'node:assert/strict';
const wb=Workbook.create(), [s,p,m]=['Budget','Parts','Modules'].map(n=>wb.worksheets.add(n));
const read=async name=>JSON.parse(await fs.readFile(name,'utf8'));
const fees=await read('fees.json'), rate=fees.rates, a=fees.assumptions.base, expected=await read('totals.json');
async function csv(file,range) {
  const temp=await Workbook.fromCSV(await fs.readFile(file,'utf8'),{sheetName:'Data'});
  return temp.worksheets.getItemAt(0).getRange(range).values
    .map(row=>row.map(v=>v!==null && v!=='' && Number.isFinite(Number(v)) ? Number(v) : v));
}
const parts=await csv('parts.csv','A2:K22'), modules=await csv('module.csv','A2:F13');
const ink='#172E4A', blue='#124EC1', green='#12704F', x='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const money='"$"#,##0.00;("$"#,##0.00);"-"', unit='0.000;(0.000);"-"', count='0;(0);"-"';
const r=(w,t)=>w.getRange(t), put=(w,t,v)=>r(w,t).values=[[v]], f=(w,t,v)=>r(w,t).formulas=[['='+v]], fmt=(w,t,v)=>r(w,t).setNumberFormat(v);
const input=(w,t)=>{r(w,t).format.font.color=blue;r(w,t).format.fill='#F1F6FC'};
const note=(w,t,v)=>{put(w,t,v);r(w,t).format.font={name:'Arial',color:'#455770',size:10,italic:true}};
function head(w,t,v){let h=r(w,t);h.values=[v];h.format={fill:ink,font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',verticalAlignment:'center',rowHeightPx:27,borders:{insideVertical:{style:'thin',color:'#FFFFFF'}}}}
function total(w,t){let h=r(w,t);h.format.fill='#DDF2ED';h.format.font.bold=true;h.format.rowHeightPx=27}
function init(w,title,widths,h,freeze) {
  w.showGridLines=false;w.tabColor=w===s?ink:'#6286A5';
  let end=x[widths.length-1], z=r(w,'A1:'+end+h);
  z.format={font:{name:'Arial',size:10,color:'#111827'},verticalAlignment:'center',rowHeightPx:22};
  widths.forEach((v,i)=>r(w,x[i]+'1').format.columnWidthPx=v);
  r(w,'A1').format.rowHeightPx=9;
  put(w,'A2',title);r(w,'A2').format.font={name:'Arial',size:15,bold:true,color:ink};
  r(w,'A2:'+end+'2').format.rowHeightPx=32;
  r(w,'A2:'+end+'2').format.borders={bottom:{color:'#6A899E',style:'thin'}};
  w.freezePanes.freezeRows(freeze);
}
function ref(z){return z.startsWith('http')?z:({'core-base-bom.csv':'R07 carrier parts list','components.csv':'R07 assembly inventory','ports.csv':'R07 USB connection schedule','inventory.csv':'Owner inventory','README.md':'R07 mounting study'})[z.split('/').at(-1)]}
init(p,'Carrier parts per board (USD)',[93,144,340,53,86,85,96,92,88,97,81,20,334,498],31,5);
note(p,'A3','Core follows the KiCad fit list. USB and lighting are estimates. Joint counts are per part. Feeders count each new type once.');
head(p,'A5:K5',['Group','Position','Part or allowance','Qty','Unit, 2–5','Unit, 10','Cost, 2–5','Cost, 10','SMT pins','Hand pins','Feeders']);
put(p,'M5','Pricing basis');put(p,'N5','Source');
r(p,'A6:F26').values=parts.map(v=>v.slice(0,6));
r(p,'I6:K26').values=parts.map(v=>v.slice(6,9));r(p,'M6:N26').values=parts.map(v=>[v[9],ref(v[10])]);
input(p,'D6:F26');input(p,'I6:K26');fmt(p,'E6:H27',unit);
for(let i=6;i<=26;i++) {
  f(p,'G'+i,'$D'+i+'*E'+i);f(p,'H'+i,'$D'+i+'*F'+i);
}
put(p,'A27','Per board');
for (let c of 'DGHK') f(p,c+'27','SUM('+c+'6:'+c+'26)');
for (let c of 'IJ') f(p,c+'27','SUMPRODUCT($D6:$D26,'+c+'6:'+c+'26)');
total(p,'A27:K27'); note(p,'A29','Totals include hand-soldered USB shell tabs. Wheel readers and eight optional core positions are omitted.');
for(let i=6;i<=26;i++) {
  let v=parts[i-6], lines=Math.max(...[1,2,9,10].map((j,k)=>Math.ceil(v[j].length/[16,39,38,56][k])));
  r(p,'A'+i+':N'+i).format.rowHeightPx=lines*19+12;
}
for (const t of ['B6:C26','M6:N26'])r(p,t).format.wrapText=true;
init(m,'Purchases for two hubs (USD)',[337,77,86,87,92,101,102,106,18,366,437],21,5);
note(m,'A3','Shared means one TOPDON moves between hubs. Dual means both hubs can carry a camera at once. The zero controller price assumes both owned.');
head(m,'A5:H5',['Item','Per hub','Owned','Unit USD','Buy shared','Buy dual','Shared USD','Dual USD']);
r(m,'A6:D17').values=modules.map(v=>v.slice(0,4));
r(m,'J6:K17').values=modules.map(v=>[v[4],ref(v[5])]);put(m,'J5','Assumptions');put(m,'K5','Source');
input(m,'B6:D17');fmt(m,'D6:D17',money);fmt(m,'G6:H18',money);fmt(m,'E6:F17',count);
for(let i=6;i<=17;i++){
  f(m,'F'+i,'MAX(0,B'+i+'*2-C'+i+')');f(m,'E'+i,i===8?'MAX(0,B8-C8)':'F'+i);
  for(const [c,buy] of [['G','E'],['H','F']]) f(m,c+i,'ROUND($D'+i+'*'+buy+i+',2)');
}
put(m,'A18','Remaining purchases');for(let c of 'GH') f(m,c+'18','SUM('+c+'6:'+c+'17)');
total(m,'A18:H18');r(m,'A6:K17').format.rowHeightPx=48;r(m,'J6:K17').format.wrapText=true;
note(m,'A20','Unconfirmed inventory is priced as a purchase. Verify current stock, cable length and connector orientation before sourcing.');
init(s,'Roller 300    /    R07 assembly budget',[277,110,110,110,21,293,111,20,461],40,5);
note(s,'A3','USD estimates for the planned two-sided carrier, including PCB freight. Blue numbers are inputs.');
put(s,'F3','Price check');put(s,'G3',new Date('2026-12-28T00:00:00Z'));fmt(s,'G3','mmm d, yyyy');
head(s,'A5:D5',['Assembled carriers',2,5,10]);
head(s,'F5:G5',['Manufacturing inputs','Rate or qty']);put(s,'I5','Assumptions and pricing sources');
const labels={6:'Batch before shipping',7:'Batch with shipping',8:'Per assembled board',10:'Two hubs, remaining purchases',11:'Share the owned thermal camera',12:'Thermal camera on each hub',14:'Manufacturing cost by batch',15:'Bare boards and processing',16:'Setup',17:'Stencils',18:'Fixtures',19:'Feeder loading',20:'Hand assembly setup',21:'Packing',22:'Machine soldering',23:'Hand soldering',24:'X-ray inspection',25:'Parts with sourcing allowance',26:'Other processing',27:'PCB shipping',29:'Parts and inspection per order',30:'Parts per board, USD',31:'X-ray sites per batch'};
for(let [i,v] of Object.entries(labels))put(s,'A'+i,v);
head(s,'A10:D10',[labels[10],'Modules','2 boards','Total']);head(s,'A14:D14',[labels[14],'First pair','Five','Ten']);
for(let i of [7,8,12,29])total(s,'A'+i+':D'+i);
fmt(s,'B6:D8',money);fmt(s,'B11:D12',money);fmt(s,'B15:D27',money);fmt(s,'B30:D30',unit);
const rows=[
['Setup per run',rate.setup],['Two stencils',rate.stencil],['Pair of fixtures',rate.fixture_pair],['Each feeder',rate.feed],
['Hand soldering per lot',rate.hand_order],['Packing per lot',rate.pack],['Packing per cm²',rate.pack_cm2],['Area in cm²',81.7],
['SMT per joint',rate.smt],['Hand per joint',rate.manual],['X-ray per site, first tier',rate.xray_first10],['X-ray per site, second tier',rate.xray_11_to_50],
['First tier limit in sites',10],['Hidden pads, parts per board',2],['Allowance for 5 bare boards',a.boards5],['Allowance for 10 bare boards',a.boards10],
['Extra parts cost',a.parts_factor-1],['Other processing per run',a.other],['Freight per shipment',a.freight]
];
r(s,'F6:G24').values=rows;input(s,'G6:G24');fmt(s,'G6:G11',money);fmt(s,'G12','0.00000');fmt(s,'G14:G15','0.0000');fmt(s,'G16:G17',money);fmt(s,'G20:G24',money);fmt(s,'G22','0.0%');
for (let [i,v] of [[6,fees.sources[0]],[7,'Standard service, double-sided, one design per order'],[8,'Two rigid fixtures assumed for each prototype run'],[9,fees.sources[2]],[13,'86 × 95 mm nominal board outline'],[16,'Tier applies to all sites in that order, up to 50 sites.'],[19,'U4 and the proposed U7'],[20,'Includes three bare spares if two boards are assembled.'],[21,'Board prices are allowances until the USB stack is final.'],[22,'Extra components and variation in distributor prices'],[24,'Excludes freight for the separate modules.'],[26,fees.sources[1]]])note(s,'I'+i,v);
r(s,'I9').format.wrapText=true;r(s,'I26').format.wrapText=true;
for(let i of [9,26])r(s,'I'+i).format.rowHeightPx=36;
head(s,'F26:G26',['From the parts list','Per board']);
r(s,'F27:F29').values=[['Feeder types'],['SMT joints'],['Hand joints']];
r(s,'G27:G29').formulas=[["='Parts'!K27"],["='Parts'!I27"],["='Parts'!J27"]];r(s,'G27:G29').format.font.color=green;
for (let [j,c] of [...'BCD'].entries()){
 const q=c+'$5',g='$G$';
 const map={6:'SUM('+c+'15:'+c+'26)',7:'SUM('+c+'6,'+c+'27)',8:'ROUND('+c+'7/'+q+',2)',15:g+(j===2?21:20),16:g+6,17:g+7,18:g+8,19:'ROUND($G$9*$G$27,2)',20:g+10,21:'ROUND($G$11+$G$12*$G$13,2)',22:'ROUND($G$14*$G$28*'+q+',2)',23:'ROUND($G$15*$G$29*'+q+',2)',24:'ROUND('+c+'31*IF('+c+'31<=$G$18,$G$16,$G$17),2)',25:'ROUND('+c+'30*'+q+'*(1+$G$22),2)',26:g+23,27:g+24,30:"'Parts'!$"+(j===2?'H':'G')+'$27',31:'$G$19*'+q};
 for(let [i,v] of Object.entries(map)) f(s,c+i,v);
}
r(s,'B30:D30').format.font.color=green;
for(let [i,col] of [[11,'G'],[12,'H']]){f(s,'B'+i,"'Modules'!"+col+'18');f(s,'C'+i,'$B$7');f(s,'D'+i,'SUM(B'+i+':C'+i+')')}
note(s,'A33','Scope includes two local prints and final assembly by the owner. Vehicle wiring, power, wheel sensors, taxes, duties and testing are excluded.');
note(s,'A34','The USB dock and six lights are proposed. Confirm fit and electronics before ordering. Only the two-board lot is used in the hub totals.');
function check(actual,goal){assert(Math.abs(actual-goal)<.0001,JSON.stringify([actual,goal]))}
const get=(w,t)=>r(w,t).values[0][0];
put(s,'G24',0);wb.recalculate();check(get(s,'B7'),expected.lots[2].base.before_shipping);put(s,'G24',a.freight);
put(m,'C8',2);wb.recalculate();check(get(s,'D12'),expected.shared);put(m,'C8',1);
wb.recalculate();
for(let [j,c] of [...'BCD'].entries()){
 const v=expected.lots[[2,5,10][j]].base;
 [v.before_shipping,v.total,v.unit].forEach((value,i)=>check(get(s,c+(6+i)),value));
 Object.values(v.lines).forEach((value,i)=>check(get(s,c+(15+i)),value));
}
check(get(s,'D11'),expected.shared);check(get(s,'D12'),expected.both);
for(let [w,t] of [[s,'A1:I34'],[p,'A1:N29'],[m,'A1:K20']]) {
 const block=r(w,t);
 assert(!/#(REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!)/.test(JSON.stringify(block.values)));
 console.log((await wb.inspect({kind:'table',range:w.name+'!'+t,include:'values,formulas',tableMaxRows:8,tableMaxCols:4,maxChars:540})).ndjson);
 const png=await wb.render({sheetName:w.name,range:t,scale:w===s?.85:.65,format:'png'});
 await fs.writeFile(new URL(w.name+'.png',import.meta.url),new Uint8Array(await png.arrayBuffer()));
}
const out='outputs/8ac33338-65a0-462d-bb86-56ef41302bc9';
await fs.mkdir(out,{recursive:true});await (await SpreadsheetFile.exportXlsx(wb)).save(out+'/Roller-300-cost.xlsx');
console.log('Verified line costs and hub totals',r(s,'D11:D12').values);
