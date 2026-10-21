import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {prepareCatalogue,filterMeasures,classificationEvidence} from '../../web/js/model.js';

export async function checkAnimalFilters({browser,context,page,url,output,report,check,screenshot,observed}){
const raw=JSON.parse(await fs.readFile(new URL('../../web/data/catalog.json',import.meta.url),'utf8')),data=prepareCatalogue(raw),live=data.measures.filter(m=>!['placeholder','external'].includes(m.status));
const S='eurostat_animals',C=code=>'eurostat:animals:'+code,ids=rows=>rows.map(m=>m.id).sort(),expected=state=>ids(filterMeasures(live,state));
const originalCSVHeaders=['ID','Titel','Bundesland','Förderperiode','Maßnahmencode','Programm','Dokumentfassung',
 'CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien','Eurostat – Tierkategorien'];
const contextCSVHeaders=['CAPRI – Kontext und Belege','JRC – Kontext und Belege','JRC-CSP – Kontext und Belege','Eurostat – Kontext und Belege'];
const query=state=>{const p=new URLSearchParams();for(const [k,v]of Object.entries(state)){if(Array.isArray(v))v.forEach(value=>p.append(k,value));else if(v&&typeof v==='object')p.set(k,JSON.stringify(v));else if(v)p.set(k,v);}return p.toString()};
async function load(route='measures',state={}){
 await page.goto(url+'/#'+route+(Object.keys(state).length?'?'+query(state):''));
 await page.waitForSelector('[data-open-taxonomy="eurostat_animals"]',{state:'attached',timeout:60000});
 await page.waitForSelector(route==='combinations'?'#combo-body .catalogue-toolbar':'#catalogue-results .catalogue-toolbar');
}
const count=()=>page.locator('.catalogue-toolbar p strong').first().innerText().then(s=>Number(s.match(/[\d.]+/)[0].replaceAll('.','')));
async function assertCount(state){assert.equal(await count(),expected(state).length);return expected(state)}
async function visibleFilters(){if(await page.locator('[data-class-picker="eurostat_animals"]').isHidden())await page.locator('[data-action="toggle-filters"]').click();}
function parseCSV(text){
 const rows=[];let row=[],cell='',quoted=false;const input=text.replace(/^\uFEFF/,'');
 for(let i=0;i<input.length;i++){const c=input[i];if(c==='"'){if(quoted&&input[i+1]==='"'){cell+='"';i++}else quoted=!quoted;}else if(c===';'&&!quoted){row.push(cell);cell=''}else if(c==='\n'&&!quoted){row.push(cell.replace(/\r$/,''));rows.push(row);row=[];cell=''}else cell+=c;}
 if(row.length||cell){row.push(cell);rows.push(row)}assert.equal(quoted,false);const headers=rows.shift();assert.ok(rows.every(row=>row.length===headers.length));return {headers,rows,ids:rows.map(r=>r[headers.indexOf('ID')]).sort()};
}
function assertCSVHeaders({headers,rows}){
 assert.deepEqual(headers.slice(0,15),[...originalCSVHeaders,...contextCSVHeaders]);
 assert.equal(new Set(headers).size,headers.length,'Every CSV column has a unique name');
 const expectedContinuations=[];
 for(const label of contextCSVHeaders){
  const continuations=headers.slice(15).filter(header=>header.startsWith(label+' (Fortsetzung '));
  expectedContinuations.push(...continuations.map((_,i)=>label+' (Fortsetzung '+(i+2)+')'));
 }
 assert.deepEqual(headers.slice(15),expectedContinuations,'Only contiguous, explicitly named evidence continuation columns may follow');
 assert.ok(rows.every(row=>row.slice(11).every(cell=>cell.length<=30000)),'Evidence cells stay within spreadsheet capacity');
}
function csvContext(result,measureId,label){
 const row=result.rows.find(row=>row[0]===measureId);assert.ok(row,'Exported measure required: '+measureId);
 return result.headers.flatMap((header,i)=>header===label||header.startsWith(label+' (Fortsetzung ')?[row[i]]:[]).join(' || ');
}
async function csv(){const pending=page.waitForEvent('download');await page.locator('[data-action="export-csv"]').click();const download=await pending;const result=parseCSV(await fs.readFile(await download.path(),'utf8'));assertCSVHeaders(result);return result}
async function hookSources(){await page.evaluate(async()=>{const {SourceWorkspace}=await import('./js/source-workspace.js');for(const name of ['open','openJson']){const original=SourceWorkspace.prototype[name];SourceWorkspace.prototype[name]=function(...values){window.__animalSources=this;return original.apply(this,values)}}})}
async function detail(mid,field){await page.goto(url+'/#measure?'+query({id:mid,field}));await page.waitForSelector(`[data-detail-anchor="${field}"]`,{state:'visible',timeout:60000});await hookSources();return page.locator(`.classification-assertion[data-detail-anchor="${field}"]`)}
 await check('Initial animal filter is neutral; every regular measure edition remains available',async()=>{await load();assert.equal(await count(),live.length);assert.equal(new URLSearchParams(page.url().split('?')[1]).has('animalView'),false)});
 await check('All mentions without a selected class includes prohibitions, exceptions and unmapped mentions only where an assertion exists',async()=>{
  await visibleFilters();await page.locator('[data-animal-view="all"]').click();await assertCount({animalView:'all'});assert.ok((await count())>0&&(await count())<live.length);assert.equal(new URLSearchParams(page.url().split('?')[1]).get('animalView'),'all');
  return {measures:await count()};
 });
 let selectedState={[S]:[C('A4100'),C('A4200')],animalView:'husbandry',classFacets:{[S]:{contextMeaning:['permission']}},classHierarchy:{jrc:'descendants',[S]:'direct'}};
 await check('Real multi-selection keeps the picker open and combines sheep OR goats with one source-bound permission facet',async()=>{
  await load();await visibleFilters();const picker=page.locator('[data-class-picker="eurostat_animals"]');await picker.locator('summary').click();
  await picker.locator('[data-search-class]').fill('Schafe');await picker.locator(`[data-class-value="${C('A4100')}"]`).click();assert.equal(await picker.locator('details').getAttribute('open'),'');
  await picker.locator('[data-search-class]').fill('Ziegen');await picker.locator(`[data-class-value="${C('A4200')}"]`).click();
  assert.deepEqual(new URLSearchParams(page.url().split('?')[1]).getAll(S).sort(),selectedState[S].slice().sort());
  await page.locator('[data-animal-view="husbandry"]').click();await page.locator('.animal-facet-details>summary').click();
  await page.locator(`[data-class-scheme="${S}"][data-class-facet="contextMeaning"][value="permission"]`).check();
  await page.locator(`[data-class-hierarchy="${S}"][value="direct"]`).check();await assertCount(selectedState);
  assert.ok(expected(selectedState).includes('by-2007-a32-2012'));return {measures:await count(),includesA32:true};
 });
 await check('Repeated class URL, role view, facet checkboxes and direct hierarchy survive a real reload',async()=>{
  const saved=page.url();await page.reload();await page.waitForSelector('#catalogue-results .catalogue-toolbar',{timeout:60000});await assertCount(selectedState);assert.equal(page.url(),saved);
  for(const code of selectedState[S])assert.equal(await page.locator(`[data-select-class="${S}"][data-class-value="${code}"]`).getAttribute('aria-selected'),'true');
  assert.equal(await page.locator(`[data-class-scheme="${S}"][data-class-facet="contextMeaning"][value="permission"]`).isChecked(),true);
  assert.equal(await page.locator(`[data-class-hierarchy="${S}"][value="direct"]`).isChecked(),true);
 });
 await check('Measure CSV preserves the filtered set, original code columns and source-bound meanings in the appended context columns',async()=>{
  const result=await csv();assert.deepEqual(result.ids,expected(selectedState));
  const permitted=classificationEvidence(data.byId.get('by-2007-a32-2012'),S).find(a=>a.id==='cla-eurostat-bbfe07d32cc0291a');
  assert.ok(permitted,'Original A32 sheep permission must remain available');
  const permission=csvContext(result,'by-2007-a32-2012','Eurostat – Kontext und Belege').split(' || ').find(part=>part.includes('Aussage '+permitted.id+' |'));
  assert.ok(permission);assert.match(permission,/Ausdrücklich erlaubt/);assert.match(permission,/PDF-Seite 8/);
  for(const ref of permitted.source_refs)assert.ok(permission.includes('Annotation '+ref),'Permission keeps its exact original evidence: '+ref);
  const cattle=classificationEvidence(data.byId.get('by-2023-k18'),S).find(a=>a.id==='cla-eurostat-633c47bea088159b');
  assert.ok(cattle,'Original K18 cattle prohibition must remain available');
  const prohibition=csvContext(result,'by-2023-k18','Eurostat – Kontext und Belege').split(' || ').find(part=>part.includes('Aussage '+cattle.id+' |'));
  assert.ok(prohibition);assert.match(prohibition,/Verboten/);assert.match(prohibition,/PDF-Seite 65/);assert.doesNotMatch(prohibition,/Ausdrücklich erlaubt/);
  for(const ref of cattle.source_refs)assert.ok(prohibition.includes('Annotation '+ref),'Cattle ban keeps its own evidence: '+ref);
  return {rows:result.rows.length,columns:result.headers.length,originalColumns:11,contextColumns:4,continuationColumns:result.headers.length-15};
 });
 await check('Sheep plus prohibition cannot borrow the cattle ban from K18',async()=>{
  const state={region:'BY',period:'p2023',[S]:[C('A4100')],classFacets:{[S]:{contextMeaning:['prohibition']}}};await load('measures',state);await assertCount(state);assert.ok(!expected(state).includes('by-2023-k18'));
  const result=await csv();assert.deepEqual(result.ids,expected(state));
 });
 await check('All 213 official classes including zero-result classes remain searchable and selectable',async()=>{
  const zeroCode=C('A6011'),state={[S]:[zeroCode],classHierarchy:{[S]:'direct'}};await load('measures',state);await visibleFilters();const picker=page.locator('[data-class-picker="eurostat_animals"]');assert.equal(await picker.locator('[data-select-class][data-class-value^="eurostat:animals:"]').count(),213);
  await picker.locator('summary').click();await picker.locator('[data-search-class]').fill('A6011');assert.equal(await picker.locator(`[data-class-value="${zeroCode}"]`).isDisabled(),false);await assertCount(state);assert.equal(await count(),0);return {zeroClass:zeroCode,measures:0};
 });
 const comboState={region:'BY',period:'p2023',[S]:[C('A4100'),C('A4200')],animalView:'husbandry'};
 await check('Combination matrix uses the same exact filtered IDs on both axes',async()=>{
  await load('combinations',comboState);const wanted=await assertCount(comboState);assert.ok(wanted.length>1);
  const readLinks=selector=>page.locator(selector).evaluateAll(nodes=>nodes.map(n=>new URLSearchParams(n.getAttribute('href').split('?')[1]).get('id')).sort());
  assert.deepEqual(await readLinks('.combo-table thead th a'),wanted);assert.deepEqual(await readLinks('.combo-table tbody th a'),wanted);return {rows:wanted.length,columns:wanted.length};
 });
 await check('Combination rule list and CSV retain the matrix measure set',async()=>{
  await page.locator('[data-combo-view="list"]').click();await assertCount(comboState);const wanted=expected(comboState),endpoints=await page.locator('.combo-list-row a').evaluateAll(nodes=>nodes.map(n=>new URLSearchParams(n.getAttribute('href').split('?')[1]).get('id')));assert.ok(endpoints.every(id=>wanted.includes(id)));
  const result=await csv();assert.deepEqual(result.ids,wanted);return {measures:wanted.length,displayedRelationEndpoints:endpoints.length};
 });
 const k10=data.byId.get('by-2023-k10'),sheep=classificationEvidence(k10,S).find(a=>a.context.role==='eligible_land_use'&&a.class_id===C('A4100'));
 assert.ok(sheep,'Actual K10 sheep land-use assertion required');
 await check('K10 JSON action opens the saved assertion, with exact class, context and no generated owner list',async()=>{
  const card=await detail(k10.id,sheep.fieldId);await card.locator('[data-class-action="json"]').click();await page.waitForFunction(()=>window.__animalSources?.json.root!==undefined);
  const found=await page.evaluate(()=>{const j=__animalSources.json;let value=j.root;for(const key of j.descriptor.pointer.slice(1).split('/'))value=value[key];return {file:j.descriptor.file,pointer:j.descriptor.pointer,id:value.id,classId:value.class_id,role:value.context.role,meaning:value.context.meaning,owners:value.owners}});
  assert.equal(found.file,'data/classification_assertions.json');assert.equal(found.id,sheep.id);assert.equal(found.classId,C('A4100'));assert.equal(found.role,'eligible_land_use');assert.equal(found.meaning,'eligibility');assert.equal(found.owners,undefined);return found;
 });
 await check('Context JSON action focuses the canonical context field',async()=>{
  await page.locator(`.classification-assertion[data-detail-anchor="${sheep.fieldId}"] [data-json-field$=":context"]`).click();await page.waitForFunction(()=>__animalSources.json.descriptor.pointer.endsWith('/context')&&__animalSources.json.root!==undefined);
  assert.equal(await page.locator('.json-pointer-line code').first().innerText().then(s=>s.endsWith('/context')),true);
 });
 await check('K10 PDF action renders physical page 64 and selects exactly the original sheep source anchors',async()=>{
  await page.locator(`.classification-assertion[data-detail-anchor="${sheep.fieldId}"] [data-class-action="pdf"]`).last().click();await page.waitForFunction(()=>__animalSources.pdf.documentId==='doc-01'&&__animalSources.pdf.renderedPages?.has(64),null,{timeout:60000});
  const found=await page.evaluate(()=>({document:__animalSources.pdf.documentId,page:__animalSources.pdf.pageNo,refs:__animalSources.pdf.selectedIds.slice(),regions:__animalSources.pdf.selectedTargetRegions().map(r=>({page:r.page,rectangles:r.boxes.length})),selectedBoxes:__animalSources.pdf.host.querySelectorAll('.pdf-box.selected').length}));
  assert.equal(found.document,'doc-01');assert.equal(found.page,64);assert.deepEqual(found.refs.sort(),sheep.source_refs.slice().sort());assert.ok(found.regions.every(r=>r.page===64&&r.rectangles>0));assert.ok(found.selectedBoxes>0);
  const name='eurostat-k10-pdf-json.png';await page.screenshot({path:path.join(output,name)});report.screenshots.push(name);return found;
 });
 await check('An unmapped fish restriction remains searchable and opens a canonical null-class statement',async()=>{
  const state={[S]:['@unmapped'],classFacets:{[S]:{contextRole:['management'],contextMeaning:['prohibition']}}};await load('measures',state);await assertCount(state);
  const row=live.flatMap(m=>classificationEvidence(m,S).filter(a=>a.class_id===null&&/Fisch|Angel|Angeln/i.test(a.context.mention)&&a.context.meaning==='prohibition').map(a=>({m,a})))[0];assert.ok(row);
  const card=await detail(row.m.id,row.a.fieldId);assert.ok(await card.innerText().then(t=>t.includes('Abdeckungslücke')));await card.locator('[data-class-action="json"]').click();await page.waitForFunction(()=>window.__animalSources?.json.root!==undefined);
  const found=await page.evaluate(()=>{const j=__animalSources.json;let v=j.root;for(const k of j.descriptor.pointer.slice(1).split('/'))v=v[k];return {id:v.id,class_id:v.class_id,mention:v.context.mention}});assert.equal(found.class_id,null);assert.equal(found.id,row.a.id);return found;
 });
 await check('Filter controls work at a narrow viewport with keyboard focus and no horizontal page overflow',async()=>{
  await page.setViewportSize({width:760,height:800});await load('measures',{[S]:[C('A4100')]});await visibleFilters();await page.locator('[data-class-picker="eurostat_animals"]>details>summary').focus();await page.keyboard.press('Enter');await page.locator(`[data-search-class="${S}"]`).fill('A4200');await page.locator(`[data-select-class="${S}"][data-class-value="${C('A4200')}"]`).focus();await page.keyboard.press('Enter');assert.equal(await page.locator(`[data-select-class="${S}"][data-class-value="${C('A4200')}"]`).getAttribute('aria-selected'),'true');
  const width=await page.evaluate(()=>({scroll:document.documentElement.scrollWidth,viewport:innerWidth}));assert.ok(width.scroll<=width.viewport+2);await page.setViewportSize({width:1536,height:1024});
 });
 await check('Tested animal flows raised no uncaught JavaScript error or external runtime request',async()=>{assert.deepEqual(report.pageErrors,[]);assert.deepEqual(report.externalRequests,[])});
}
