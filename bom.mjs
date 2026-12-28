/** Current BOM builder. Run node bom.mjs; --inspect only renders the existing workbook. */
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {FileBlob,SpreadsheetFile,Workbook} from '@oai/artifact-tool';
const root=path.dirname(fileURLToPath(import.meta.url));
const scratch=process.env.BOM_SCRATCH||path.join(os.tmpdir(),'roller300-bom-current-22d06320');
await fs.mkdir(scratch,{recursive:true});
async function render(w,range,name){const b=await w.render({sheetName:'BOM',range,scale:1,format:'png'});await fs.writeFile(path.join(scratch,name),new Uint8Array(await b.arrayBuffer()));}
if(process.argv.includes('--inspect')){
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(root,'BOM.xlsx')));
 const q=await w.inspect({kind:'workbook,sheet,table',maxChars:2400,tableMaxRows:3,tableMaxCols:8});
 await fs.writeFile(path.join(scratch,'before-inspection.ndjson'),q.ndjson);
 await render(w,'A1:K15','before-header.png');await render(w,'A56:Q62','before-holders.png');console.log(q.ndjson);process.exit(0);
}
const d=JSON.parse(await fs.readFile(path.join(root,'parts-sources.json'),'utf8')),rs=d.bom.rows,c=d.cost_review;
const first=10,last=9+rs.length,f=last+2,bottom=f+8;
if(new Set(rs.map(r=>r.id)).size!==rs.length||rs.some(r=>r.pack_qty!==null&&(!Number.isFinite(r.pack_qty)||r.pack_qty<=0)))throw Error('Invalid BOM IDs or pack quantities');
if(process.argv.includes('--sync-notes')){
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(root,'BOM.xlsx'))),s=w.worksheets.getItem('BOM');
 const beforeValues=s.getRange('A1:Q'+bottom).values,beforeFormulas=s.getRange('A1:Q'+bottom).formulas;
 s.getRange('A2').values=[[d.current_model.revision+'. Unpowered one-drive PETG fit. Bambu X2D, 0.4 mm nozzle. Updated '+d.checked_date_local+'.']];
 rs.forEach((r,i)=>{
  const row=first+i;if(s.getRange('A'+row).values[0][0]!==r.id)throw Error('BOM row identity changed');
  const model=r.item+'\n'+r.model,notes=r.notes;
  if(s.getRange('B'+row).values[0][0]!==model)s.getRange('B'+row).values=[[model]];
  if(s.getRange('N'+row).values[0][0]!==notes){s.getRange('N'+row).values=[[notes]];s.getRange('A'+row+':Q'+row).format.rowHeight=Math.max(72,Math.ceil(notes.length/72)*14+14);}
 });
 w.recalculate();
 if(JSON.stringify(s.getRange('A1:Q'+bottom).formulas)!==JSON.stringify(beforeFormulas))throw Error('Formula changed during notes sync');
 const after=s.getRange('A1:Q'+bottom).values;
 for(let row=0;row<beforeValues.length;row++)for(let col=0;col<17;col++){
  const a=beforeValues[row][col],b=after[row][col];
  const equivalentBlankFormula=beforeFormulas[row][col]&&(a===null||a==='')&&(b===null||b==='');
  if(!(row===1&&col===0)&&!(row>=9&&row<last&&(col===1||col===13))&&!equivalentBlankFormula&&JSON.stringify(a)!==JSON.stringify(b))throw Error('Unrelated value changed at '+row+','+col+': '+JSON.stringify(a)+' -> '+JSON.stringify(b));
 }
 const errors=(await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:1200})).ndjson;
 if(after.flat().some(v=>typeof v==='string'&&/^#(REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!|SPILL!|CALC!)/.test(v)))throw Error('Formula error');
 await (await SpreadsheetFile.exportXlsx(w)).save(path.join(root,'BOM.xlsx'));
 const reopened=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(root,'BOM.xlsx'))),delivered=reopened.worksheets.getItem('BOM');
 if(JSON.stringify(delivered.getRange('A1:Q'+bottom).formulas)!==JSON.stringify(beforeFormulas))throw Error('Formula export changed');
 await render(reopened,'A1:Q17','header.png');await render(reopened,'A56:Q62','holders.png');await render(reopened,'A23:Q24','battery.png');
 await fs.writeFile(path.join(scratch,'verification.json'),JSON.stringify({date:d.checked_date_local,revision:d.current_model.revision,rows:rs.length,notes_only:true,unrelated_values_preserved:true,formula_export_preserved:true,formula_error_scan:errors,first_purchase_usd:Number(delivered.getRange('E3').values[0][0]),two_drive_purchase_usd:Number(delivered.getRange('E8').values[0][0]),scratch},null,2));
 console.log(JSON.stringify({file:'BOM.xlsx',revision:d.current_model.revision,rows:rs.length,notes_only:true,scratch}));process.exit(0);
}
const w=Workbook.create(),s=w.worksheets.add('BOM');s.showGridLines=false;
s.getRange('A1:Q'+bottom).format={font:{name:'Arial',size:10,color:'#203444'},verticalAlignment:'center'};
function note(r,t){s.mergeCells('A'+r+':Q'+r);s.getRange('A'+r).values=[[t]];s.getRange('A'+r+':Q'+r).format.rowHeight=24;}
note(1,'Roller-300 current BOM');s.getRange('A1:Q1').format={rowHeight:30,font:{size:16,bold:true,color:'#203F4B'}};
note(2,d.current_model.revision+'. Unpowered one-drive PETG fit. Bambu X2D, 0.4 mm nozzle. Updated '+d.checked_date_local+'.');
s.getRange('A2:Q2').format.fill='#DFECEC';
for(const [r,label,col,text] of [[3,'Priced first-purchase subtotal (USD)','K','Partial purchasing subtotal. Unpriced items, tax, shipping and print material excluded.'],[8,'Priced two-drive purchase subtotal (USD)','Q','Additional servo and confirmed inventory credit included. Complete vehicle cost remains unknown.']]){
 s.mergeCells('A'+r+':D'+r);s.getRange('A'+r).values=[[label]];s.getRange('E'+r).formulas=[['=SUM('+col+first+':'+col+last+')']];
 s.mergeCells('G'+r+':Q'+r);s.getRange('G'+r).values=[[text]];s.getRange('A'+r+':Q'+r).format={rowHeight:30,fill:r===3?'#D8EDE4':'#DFECEC'};
 s.getRange('E'+r).setNumberFormat('$0.00');s.getRange('E'+r).format.font={size:16,bold:true,color:'#1D5A44'};
}
note(4,'Blue quantities and prices are editable. Blanks are unknown. Unconfirmed Owned / Ordered receive no purchase credit.');
note(5,'Buy quantities subtract confirmed inventory; cost rounds up to whole packs. H11 plain nuts are supplied by the H21 kit.');
note(6,'Offers retain checked dates. Record workbook input changes in parts-sources.json before regeneration.');
note(7,'Receiving interfaces first, then carrier roof/bearings, then fixture and selected wheel. New holders, guards and panel remain HOLD.');
s.getRange('A9:Q9').values=[['ID','Part / exact model','Stage','Vehicle qty','First target','Owned','Ordered','Buy qty','Pack qty','Pack USD','Buy USD','Source','Checked','Fit / sourcing notes','Group','Vehicle buy qty','Vehicle buy USD']];
s.getRange('A10:Q'+last).values=rs.map(r=>[r.id,r.item+'\n'+r.model,r.stage,r.vehicle_qty,r.first_stage_qty,r.owned_qty,r.ordered_qty,null,r.pack_qty,r.pack_price_usd,null,r.source||null,r.checked?new Date(r.checked+'T12:00:00Z'):null,r.notes,r.group,null,null]);
for(const [col,formula] of [
 ['H',r=>'=IF(ISNUMBER(E'+r+'),MAX(E'+r+'-F'+r+'-G'+r+',0),"")'],
 ['K',r=>'=IF(ISNUMBER(H'+r+'),IF(H'+r+'=0,0,IF(AND(ISNUMBER(J'+r+'),ISNUMBER(I'+r+'),I'+r+'>0),ROUNDUP(H'+r+'/I'+r+',0)*J'+r+',"")),"")'],
 ['P',r=>'=IF(ISNUMBER(D'+r+'),MAX(D'+r+'-F'+r+'-G'+r+',0),"")'],
 ['Q',r=>'=IF(ISNUMBER(P'+r+'),IF(P'+r+'=0,0,IF(AND(ISNUMBER(J'+r+'),ISNUMBER(I'+r+'),I'+r+'>0),ROUNDUP(P'+r+'/I'+r+',0)*J'+r+',"")),"")']
])s.getRange(col+first+':'+col+last).formulas=rs.map((_,i)=>[formula(first+i)]);
s.tables.add('A9:Q'+last,true,'RollerBOM').showFilterButton=true;
s.getRange('A9:Q9').format={fill:'#203F4B',font:{bold:true,color:'#FFFFFF'},rowHeight:32,wrapText:true};
s.getRange('A10:Q'+last).format={rowHeight:72,wrapText:true,verticalAlignment:'center'};
for(const [col,width] of Object.entries({A:7,B:43,C:18,D:10,E:10,F:9,G:10,H:9,I:9,J:12,K:12,L:41,M:13,N:72,O:15,P:13,Q:15}))s.getRange(col+'1:'+col+bottom).format.columnWidth=width;
for(const col of ['D','E','F','G','I','J'])s.getRange(col+first+':'+col+last).format.font.color='#2166B1';
for(const col of ['D','E','F','G','H','I','P'])s.getRange(col+first+':'+col+last).setNumberFormat('0;[Red](0);"-"');
for(const col of ['J','K','Q'])s.getRange(col+first+':'+col+last).setNumberFormat('$0.00;[Red]($0.00);"-"');
s.getRange('L10:M'+last).format.font.size=9;s.getRange('L10:L'+last).format.font.color='#287277';s.getRange('M10:M'+last).setNumberFormat('yyyy-mm-dd');
s.getRange('E10:G'+last).dataValidation={rule:{type:'whole',operator:'between',formula1:0,formula2:1000}};
for(const [text,fill,color] of [['HOLD','#FCE3C9','#865422'],['BUY','#D8EDE4','#1D5A44'],['OWNED','#E4ECF3','#203444']])s.getRange('C10:C'+last).conditionalFormats.add('containsText',{text,format:{fill,font:{color,bold:text!=='OWNED'}}});
rs.forEach((r,i)=>s.getRange('A'+(first+i)+':Q'+(first+i)).format.rowHeight=Math.max(72,Math.ceil(r.notes.length/72)*14+14));
note(f,'Printed material estimate for the unpowered one-drive fit article');s.getRange('A'+f+':Q'+f).format={fill:'#203F4B',font:{bold:true,color:'#FFFFFF'},rowHeight:28};
for(const [o,label,v,text] of [[1,'Complete fit plate including supports (g)',c.current_fit_set_grams_including_supports,'Reference plate; remove already printed fit pieces before arranging later stages.'],[2,'Selected open wheel including supports (g)',c.current_wheel_slice_grams_including_supports,'Outboard face down; receiving and carrier fits precede this print.'],[3,'Filament USD/kg: editable assumption',c.filament_usd_per_kg_assumption,'Budget assumption, not a supplier quote.'],[4,'Estimated consumed material (USD)',null,'Tread, failed prints, calibration waste and electricity excluded.']]){
 const r=f+o;s.mergeCells('A'+r+':D'+r);s.getRange('A'+r).values=[[label]];s.getRange('E'+r).values=[[v]];s.mergeCells('G'+r+':Q'+r);s.getRange('G'+r).values=[[text]];s.getRange('A'+r+':Q'+r).format.rowHeight=27;
}
s.getRange('E'+(f+1)+':E'+(f+2)).setNumberFormat('0.00');s.getRange('E'+(f+3)+':E'+(f+4)).setNumberFormat('$0.00');s.getRange('E'+(f+3)).format.font.color='#2166B1';
s.getRange('E'+(f+4)).formulas=[['=SUM(E'+(f+1)+':E'+(f+2)+')/1000*E'+(f+3)]];
note(f+6,'Unpriced: complete equipment, board fasteners, harness/power protection, textile straps and tread attachment.');
note(f+7,'Uncut shafts: 302 mm envelope, 2 mm center gap. Hardware seating, belt handling, endplay and PETG fits remain open.');
note(f+8,'Strength optimization and powered tests deferred. No physical print, test or new purchase recorded.');
s.freezePanes.freezeRows(9);s.freezePanes.freezeColumns(2);w.recalculate();
const sum=field=>rs.reduce((a,r)=>a+(typeof r[field]==='number'&&typeof r.pack_price_usd==='number'?Math.ceil(Math.max(r[field]-(r.owned_qty||0)-(r.ordered_qty||0),0)/r.pack_qty)*r.pack_price_usd:0),0);
const pricedFirst=Number(s.getRange('E3').values[0][0]),pricedVehicle=Number(s.getRange('E8').values[0][0]),material=Number(s.getRange('E'+(f+4)).values[0][0]);
for(const [a,b] of [[pricedFirst,sum('first_stage_qty')],[pricedVehicle,sum('vehicle_qty')],[pricedFirst,d.bom.priced_first_stage_subtotal_usd],[pricedVehicle,d.bom.priced_vehicle_purchase_subtotal_usd],[material,(c.current_fit_set_grams_including_supports+c.current_wheel_slice_grams_including_supports)/1000*c.filament_usd_per_kg_assumption]])if(Math.abs(a-b)>.005)throw Error('Total mismatch '+a+' != '+b);
const bi=rs.findIndex(r=>r.id==='M03'),br=first+bi,belt=rs[bi];
s.getRange('F'+br).values=[[(belt.owned_qty||0)+1]];w.recalculate();
if(Math.abs(pricedFirst-Number(s.getRange('E3').values[0][0])-belt.pack_price_usd)>.005)throw Error('Inventory credit failed');
s.getRange('F'+br).values=[[belt.owned_qty]];w.recalculate();
const errors=(await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:1200})).ndjson;
if(s.getRange('A1:Q'+bottom).values.flat().some(v=>typeof v==='string'&&/^#(REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!|SPILL!|CALC!)/.test(v)))throw Error('Formula error');
const formulas=s.getRange('A1:Q'+bottom).formulas;
await (await SpreadsheetFile.exportXlsx(w)).save(path.join(root,'BOM.xlsx'));
const reopened=await SpreadsheetFile.importXlsx(await FileBlob.load(path.join(root,'BOM.xlsx'))),delivered=reopened.worksheets.getItem('BOM');
if(JSON.stringify(delivered.getRange('A1:Q'+bottom).formulas)!==JSON.stringify(formulas))throw Error('Formula export changed');
if(Math.abs(Number(delivered.getRange('E3').values[0][0])-pricedFirst)>.005||Math.abs(Number(delivered.getRange('E8').values[0][0])-pricedVehicle)>.005)throw Error('Reopened totals changed');
await render(reopened,'A1:Q17','header.png');await render(reopened,'A'+f+':Q'+bottom,'material.png');await render(reopened,'A'+(last-6)+':Q'+last,'holders.png');
await fs.writeFile(path.join(scratch,'verification.json'),JSON.stringify({date:d.checked_date_local,rows:rs.length,first_purchase_usd:pricedFirst,two_drive_purchase_usd:pricedVehicle,material_usd:material,independent_first_usd:sum('first_stage_qty'),independent_vehicle_usd:sum('vehicle_qty'),inventory_credit_and_restore:true,formula_export_preserved:true,reopened_totals_preserved:true,formula_error_scan:errors,table:'A9:Q'+last,frozen_pane:'C10',scratch},null,2));
console.log(JSON.stringify({file:'BOM.xlsx',rows:rs.length,pricedFirst,pricedVehicle,material,scratch}));
