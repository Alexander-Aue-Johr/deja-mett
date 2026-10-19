#!/usr/bin/env node
/**
 * Optional acceptance checks against the running, unmodified dashboard.
 * Requires Playwright only for this developer check, never at app runtime.
 * node tools/check_taxonomy_atlas_browser.mjs --url http://127.0.0.1:8000 --output /tmp/atlas-qa
 */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url),args=process.argv.slice(2);
const option=(name,fallback)=>args.includes(name)?args[args.indexOf(name)+1]:fallback;
const url=option('--url','http://127.0.0.1:8000');
const output=path.resolve(option('--output','/tmp/deja-mett-atlas-qa'));
let playwright;
try{playwright=require('playwright');}
catch(error){
 if(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES)playwright=require(path.join(process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES,'playwright'));
 else throw new Error('This optional browser check requires Playwright: npm install --no-save playwright, then npx playwright install chromium.',{cause:error});
}
const launch={headless:true};
if(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE)launch.executablePath=process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE;
if(process.env.ATLAS_CHROMIUM_ARGS_FILE)launch.args=JSON.parse(await fs.readFile(process.env.ATLAS_CHROMIUM_ARGS_FILE,'utf8'));
await fs.mkdir(output,{recursive:true});
const browser=await playwright.chromium.launch(launch);
const report={url,started:new Date().toISOString(),browser:browser.version(),checks:[],screenshots:[],pageErrors:[],failedResponses:[],externalRequests:[],limitations:[]};
const context=await browser.newContext({viewport:{width:1600,height:1000},deviceScaleFactor:1});
const page=await context.newPage();
const seen=new Set();
page.on('request',request=>{seen.add(request.url());if(!request.url().startsWith(new URL(url).origin))report.externalRequests.push(request.url());});
page.on('pageerror',error=>report.pageErrors.push(error.message));
page.on('response',response=>{if(response.status()>=400)report.failedResponses.push({url:response.url(),status:response.status()});});
const check=async(name,fn)=>{
 const start=Date.now();
 try{const result=await fn();report.checks.push({name,status:'passed',ms:Date.now()-start,...(result?{details:result}:{})});console.log('PASS',name);}
 catch(error){report.checks.push({name,status:'failed',ms:Date.now()-start,error:error.stack});console.error('FAIL',name,error.message);await page.screenshot({path:path.join(output,`failure-${report.checks.length}.png`)}).catch(()=>{});}
};
const screenshot=async name=>{const file=name+'.png';await page.screenshot({path:path.join(output,file)});report.screenshots.push(file);};
async function hook(target){
 await target.waitForSelector('[data-open-taxonomy="jrc"]',{state:'attached',timeout:60000});
 if(await target.locator('[data-open-taxonomy="jrc"]').isHidden()&&await target.locator('[data-action="toggle-filters"]').isVisible())await target.locator('[data-action="toggle-filters"]').click();
 // Test-only observation of the actual dialog used by app.js; production has no test globals.
 await target.evaluate(async()=>{const {TaxonomyDialog}=await import('./js/taxonomy-dialog.js');const open=TaxonomyDialog.prototype.open;TaxonomyDialog.prototype.open=function(...args){window.__atlas=this;return open.apply(this,args);};});
}
async function ready(target=page,dimension='3d'){
 await target.waitForFunction(d=>window.__atlas?.el.open&&__atlas.dimension===d&&(d!=='3d'||!!__atlas.depth?.graphics)&&__atlas.el.querySelector('.atlas-loading').hidden,dimension,{timeout:30000});
 if(dimension==='3d')await settle(target);
}
async function settle(target=page){
 // Wait for an actually painted label projection, including slow software GPUs.
 // A null transition alone also describes the interval before the first RAF.
 await target.waitForFunction(()=>{const view=window.__atlas?.depth;return !view?.graphics||(!view.rig?.transition&&!view.dirty&&!view.labelsDirty);},null,{timeout:15000});
}
async function open(scheme,id,measureId='',target=page){await target.evaluate(value=>__atlas.open(value),{scheme,id,measureId});await ready(target,scheme==='jrc_csp'?'2d':'3d');}
async function select(id,options={}){await page.evaluate(({id,options})=>__atlas.select(id,{navigate:false,...options}),{id,options});await settle();}
const selected=()=>page.evaluate(()=>__atlas.selected);
const camera=()=>page.evaluate(()=>__atlas.depth.rig.snapshot());
const cameraKeys=['targetX','targetY','targetZ','distance','yaw','pitch'];
function sameCamera(a,b,epsilon=.01){for(const key of cameraKeys)assert.ok(Math.abs(a[key]-b[key])<epsilon,`${key}: ${a[key]} vs ${b[key]}`);}
async function activeLabel(target=page){
 return target.evaluate(()=>{const button=[...document.querySelectorAll('.taxonomy-atlas-label.is-selected')].find(b=>!b.hidden),viewport=__atlas.viewport.getBoundingClientRect();if(!button)return null;const r=button.getBoundingClientRect();return {text:button.innerText,font:parseFloat(getComputedStyle(button.querySelector('.atlas-card-label')).fontSize),left:r.left,top:r.top,right:r.right,bottom:r.bottom,width:r.width,height:r.height,viewport:{left:viewport.left,top:viewport.top,right:viewport.right,bottom:viewport.bottom},overflow:button.scrollHeight>button.clientHeight+2};});
}
function readable(label){assert.ok(label,'Selected label is visible');assert.ok(label.font>=14,'Native label >=14px');assert.ok(!label.overflow,'Selected label is not clipped');assert.ok(label.left>=label.viewport.left-2&&label.right<=label.viewport.right+2,'Selected card horizontally visible');assert.ok(label.top>=label.viewport.top-2&&label.bottom<=label.viewport.bottom+2,'Selected card vertically visible');}

try{
 await page.goto(url);await hook(page);
 await check('Dashboard starts before Three.js is requested',async()=>{assert.ok(![...seen].some(value=>value.includes('/vendor/three/')));});
 await page.click('[data-open-taxonomy="jrc"]');await ready();
 await check('JRC overview: real WebGL, all source sections, reduced detail',async()=>{
  const state=await page.evaluate(()=>({mode:__atlas.depth.mode,sections:__atlas.depth.atlas.panels.length,visible:[...document.querySelectorAll('.taxonomy-atlas-chapter')].filter(b=>!b.hidden).length,labels:[...document.querySelectorAll('.taxonomy-atlas-label')].filter(b=>!b.hidden).length,webgl:__atlas.depth.graphics.renderer.isWebGLRenderer,perspective:__atlas.depth.rig.camera.isPerspectiveCamera,render:__atlas.depth.graphics.renderer.info.render}));
  assert.equal(state.mode,'overview');assert.equal(state.sections,state.visible);assert.equal(state.labels,0);assert.ok(state.webgl&&state.perspective);await screenshot('01-jrc-ueberblick');return state;
 });
 const fixture=await page.evaluate(()=>{const choices=[];for(const m of __atlas.data.measures){const assigned=__atlas.callbacks.assignments(m.id,'jrc');if(assigned.size>1)choices.push({measureId:m.id,id:assigned.has('jrc:G221')?'jrc:G221':assigned.keys().next().value,count:assigned.size});}return choices.find(c=>c.id==='jrc:G221')||choices[0];});
 assert.ok(fixture,'At least one original multi-assignment JRC fixture');
 await check('Direct class opening: immediate work view and exact measure assignments',async()=>{
  await open('jrc',fixture.id,fixture.measureId);assert.equal(await page.evaluate(()=>__atlas.depth.mode),'work');readable(await activeLabel());
  assert.equal(await page.evaluate(()=>__atlas.assigned.size),fixture.count);assert.ok(await page.locator('[data-tax-action="pdf"]').isVisible());await screenshot('02-jrc-arbeitsansicht');return fixture;
 });
 await check('Other assigned classes select their exact qualified definition',async()=>{
  const other=await page.locator('[data-tax-assigned-select] option:not([value=""])').first().getAttribute('value');await page.selectOption('[data-tax-assigned-select]',other);await settle();assert.equal(await selected(),other);assert.ok(await page.locator('[data-tax-action="pdf"]').isVisible());await select(fixture.id);
 });
 await check('Language and information modes preserve camera and stable positions',async()=>{
  const before=await camera(),layout=await page.evaluate(()=>JSON.stringify([...__atlas.depth.atlas.occurrences.values()].map(o=>[o.id,o.x,o.y,o.w,o.h])));
  await page.click('.taxonomy-dialog [data-tax-language="en"]');await page.click('[data-tax-mode="all"]');await settle();sameCamera(before,await camera());
  assert.equal(await page.evaluate(()=>JSON.stringify([...__atlas.depth.atlas.occurrences.values()].map(o=>[o.id,o.x,o.y,o.w,o.h]))),layout);
  assert.ok(await page.locator('.atlas-definition-metadata').isVisible());await page.click('.taxonomy-dialog [data-tax-language="de"]');await page.click('[data-tax-mode="labels"]');await settle();readable(await activeLabel());
 });
 await check('JRC parent navigation and cyclic section destination memory',async()=>{
  await select('jrc:P211');await page.locator('.taxonomy-viewport').focus();await page.keyboard.press('ArrowLeft');await settle();assert.equal(await selected(),'jrc:P21X');
  const previous=await selected(),panel=await page.evaluate(()=>__atlas.depth.current.id);
  await page.keyboard.press('Control+ArrowUp');await settle();assert.notEqual(await page.evaluate(()=>__atlas.depth.current.id),panel);
  await page.keyboard.press('Control+ArrowDown');await settle();assert.equal(await selected(),previous);assert.equal(await page.evaluate(()=>__atlas.depth.current.id),panel);
 });
 await check('Largest JRC section and long German labels remain readable',async()=>{
  const target=await page.evaluate(()=>{const panel=[...__atlas.depth.atlas.panels].sort((a,b)=>b.classCount-a.classCount)[0];const nodes=[...__atlas.depth.atlas.occurrences.values()].filter(o=>o.panelId===panel.id&&__atlas.index.nodes.get(o.definitionId)?.kind==='class');const node=nodes.sort((a,b)=>__atlas.label(__atlas.index.nodes.get(b.definitionId)).length-__atlas.label(__atlas.index.nodes.get(a.definitionId)).length)[0];return {id:node.definitionId,section:panel.id,classCount:panel.classCount};});
  await select(target.id);readable(await activeLabel());return target;
 });
 await check('Pointer wheel zoom remains anchored, drag pans and Alt-drag rotates without selection',async()=>{
  await select('jrc:P211');const r=await page.locator('.taxonomy-viewport').boundingBox(),point={x:r.width*.42,y:r.height*.48};
  const anchor=await page.evaluate(point=>{const v=__atlas.depth;window.__zoomAnchor=v.graphics.pick(point,v.rig.camera,v.graphics.width,v.graphics.height)?.point||v.rig.pointOnPlane(point);return v.graphics.project(__zoomAnchor,v.rig.camera,v.graphics.width,v.graphics.height);},point),before=await camera();
  await page.mouse.move(r.x+point.x,r.y+point.y);await page.mouse.wheel(0,-170);await settle();
  const after=await camera(),anchorAfter=await page.evaluate(()=>{const v=__atlas.depth;return v.graphics.project(__zoomAnchor,v.rig.camera,v.graphics.width,v.graphics.height);});assert.ok(after.distance<before.distance);const drift=Math.hypot(anchor.x-anchorAfter.x,anchor.y-anchorAfter.y);assert.ok(drift<1,`Wheel anchor drift ${drift.toFixed(3)} CSS px (event coordinates may be rounded to a device pixel)`);
  const id=await selected();await page.mouse.down();await page.mouse.move(r.x+point.x+75,r.y+point.y+30,{steps:5});await page.mouse.up();await settle();assert.equal(await selected(),id);assert.notEqual((await camera()).targetX,after.targetX);
  await page.keyboard.down('Alt');await page.mouse.down();await page.mouse.move(r.x+point.x+140,r.y+point.y+50,{steps:5});await page.mouse.up();await page.keyboard.up('Alt');await settle();assert.notEqual((await camera()).yaw,after.yaw);assert.equal(await selected(),id);
  await page.click('[data-tax-action="reset"]');await settle();readable(await activeLabel());
 });
 await check('Fast search switches interrupt rather than queue transitions; full ID search',async()=>{
  const state=await page.evaluate(()=>{const input=__atlas.el.querySelector('.taxonomy-find');for(const value of ['P211','P212','P213','jrc:P211']){input.value=value;__atlas.find();}return {id:__atlas.selected,to:__atlas.depth.rig.transition?.to,started:__atlas.depth.rig.transition?.start};});
  assert.equal(state.id,'jrc:P211');await settle();readable(await activeLabel());
  await page.fill('.taxonomy-find','jrc:P211');await page.locator('.taxonomy-find').press('Enter');await settle();assert.equal(await selected(),'jrc:P211');
 });
 await check('JRC original full 2D hierarchy and CSP remain available',async()=>{
  await page.click('[data-tax-dimension="2d"]');await ready(page,'2d');assert.equal(await page.locator('[data-tax-node]').count(),await page.evaluate(()=>__atlas.index.nodes.size));assert.equal(await page.locator('canvas.taxonomy-atlas-canvas').count(),0);
  await open('jrc_csp');assert.ok(await page.locator('.taxonomy-dimensions').isHidden());assert.equal(await page.locator('[data-tax-node]').count(),await page.evaluate(()=>__atlas.index.nodes.size));
  const alias=await page.evaluate(()=>{const n=[...__atlas.index.nodes.values()].find(n=>n.kind==='class'&&n.aliases?.length);return {id:n.id,query:n.aliases[0]};});
  await page.fill('.taxonomy-find',alias.query);await page.locator('.taxonomy-find').press('Enter');assert.equal(await selected(),alias.id);
 });
 await check('CAPRI overview: six semantic perspectives and full class coverage',async()=>{
  await open('capri');const state=await page.evaluate(()=>({panels:__atlas.depth.atlas.panels.map(p=>({id:p.id,classes:p.classCount,nonOfficial:p.nonOfficial})),occurrences:__atlas.depth.atlas.occurrences.size,definitions:__atlas.depth.atlas.definitionOccurrences.size,missing:[...__atlas.index.nodes.values()].filter(n=>n.kind==='class'&&!__atlas.depth.atlas.definitionOccurrences.has(n.id)).length}));
  assert.equal(state.panels.length,6);assert.ok(state.panels.every(p=>p.nonOfficial));assert.equal(state.missing,0);await screenshot('03-capri-ueberblick');return state;
 });
 let olivMapping;
 await check('OLIV linked perspectives: documented mapping, readable comparison and source evidence',async()=>{
  await select('capri:supply_activity:OLIV');readable(await activeLabel());
  olivMapping=await page.evaluate(()=>__atlas.index.tree.graph.relations.find(r=>r.from==='capri:supply_activity:OLIV'&&r.to==='capri:landuse:OLIVGR').id);
  await page.locator(`[data-tax-compare="capri:landuse:OLIVGR"][data-tax-relation="${olivMapping}"]`).click();await settle();
  assert.equal(await page.evaluate(()=>__atlas.depth.mode),'compare');
  for(const id of ['capri:supply_activity:OLIV','capri:landuse:OLIVGR'])assert.ok(await page.locator(`.taxonomy-atlas-label[data-definition-id="${id}"]:visible`).count());
  await screenshot('04-capri-vergleich-oliv');
  const offline=page.locator('.atlas-definition-source .atlas-source-evidence');await offline.locator('summary').click();const href=await offline.locator('a').filter({hasText:'Lokaler Quellenbeleg'}).getAttribute('href');const response=await page.request.get(new URL(href,url).href);assert.equal(response.status(),200);assert.ok((await response.text()).includes('Table 4'));
 });
 await check('Following a relation retains origin; Back restores comparison, path and camera',async()=>{
  const before=await camera(),occurrence=await page.evaluate(()=>__atlas.depth.selectedOccurrenceId);
  await page.locator(`[data-tax-follow="capri:landuse:OLIVGR"][data-tax-relation="${olivMapping}"]`).click();await settle();assert.equal(await selected(),'capri:landuse:OLIVGR');
  assert.ok((await page.locator('.atlas-origin-trail').innerText()).includes('Von OLIV'));readable(await activeLabel());
  await page.locator('.taxonomy-zoom [data-tax-action="back"]').click();await settle();assert.equal(await selected(),'capri:supply_activity:OLIV');assert.equal(await page.evaluate(()=>__atlas.depth.mode),'compare');assert.equal(await page.evaluate(()=>__atlas.depth.selectedOccurrenceId),occurrence);sameCamera(before,await camera());
 });
 await check('OLIV membership follows the chosen OILS branch, including keyboard parent choice',async()=>{
  await select('capri:activity_group:OILS');
  await page.locator('[data-tax-follow="capri:supply_activity:OLIV"]').click();await settle();
  assert.ok((await page.locator('.atlas-breadcrumb').innerText()).includes('OILS'));
  await page.locator('.taxonomy-viewport').focus();await page.keyboard.press('ArrowLeft');
  assert.ok(await page.locator('.taxonomy-atlas-parent-choices').isVisible());assert.ok(await page.evaluate(()=>!!document.activeElement.closest('.taxonomy-atlas-parent-choices')));
  const buttons=page.locator('.taxonomy-atlas-parent-choices button');assert.ok(await buttons.count()>=2);await buttons.filter({hasText:'OILS'}).click();await settle();assert.equal(await selected(),'capri:activity_group:OILS');
 });
 await check('Simultaneous documented SOWS memberships retain shared definition identity',async()=>{
  await select('capri:supply_activity:SOWS');
  const details=await page.evaluate(()=>({occurrences:__atlas.depth.atlas.definitionOccurrences.get(__atlas.selected),groups:__atlas.index.tree.graph.relations.filter(r=>r.type==='member_of'&&r.from===__atlas.selected).map(r=>r.to)}));
  assert.ok(details.groups.includes('capri:activity_group:PIG')&&details.groups.includes('capri:activity_group:DENNY'));assert.ok(details.occurrences.length>=2);
  await page.locator('[data-tax-compare-occurrence]').first().click();await settle();assert.equal(await page.evaluate(()=>__atlas.depth.comparisonIdentity),true);assert.ok(await page.locator('.taxonomy-atlas-label.is-comparison:visible').count()>=2);
  for(const parent of ['PIG','DENNY'])assert.ok(await page.locator(`.taxonomy-atlas-label.is-comparison[data-parent-definition-id="capri:activity_group:${parent}"]:visible`).count());await screenshot('05-capri-mehrfachmitgliedschaft');return details;
 });
 await check('GRAS keeps five qualified definitions and never inherits a homonym assignment',async()=>{
  await select('capri:supply_activity:GRAS');
  const state=await page.evaluate(()=>{const peers=[...__atlas.index.nodes.values()].filter(n=>n.code==='GRAS');return {ids:peers.map(n=>n.id),occurrences:__atlas.depth.atlas.definitionOccurrences.get(__atlas.selected)};});
  assert.equal(state.ids.length,5);await page.locator('.taxonomy-peers summary').click();
  assert.ok((await page.locator('.taxonomy-peers').innerText()).includes('Namensgleichheit behauptet keine Gleichwertigkeit'));
  const compare=page.locator('[data-tax-compare="capri:regio_row:GRAS"]');await compare.click();await settle();assert.ok(await page.locator('.taxonomy-atlas-label[data-definition-id="capri:regio_row:GRAS"]:visible').count());await screenshot('06-capri-gras-definitionen');return state;
 });
 await check('Mapping row retains every source column, roles and unresolved tokens',async()=>{
  const id=await page.evaluate(()=>__atlas.index.tree.graph.mappings.find(m=>m.row?.regio_columns?.filter(Boolean).length>=3).participants.find(p=>p.role==='source_activity').definition_id);
  await select(id);const original=page.locator('.atlas-original-row').first();await original.locator('summary').click();assert.equal(await original.locator('th').count(),5);assert.equal(await original.locator('tbody td').count(),5);assert.ok((await page.locator('.atlas-mapping').first().innerText()).includes('keine Eltern-Kind-Kette'));
 });
 await check('Small window preserves readable selected card, touch control and sources',async()=>{
  await page.setViewportSize({width:800,height:650});await select('capri:supply_activity:OLIV');readable(await activeLabel());assert.ok(await page.locator('[data-tax-action="touch-rotate"]').isVisible());
  assert.ok(await page.locator('.taxonomy-selection').isVisible());assert.ok(await page.locator('[data-tax-action="close"]').isVisible());await screenshot('07-kleines-fenster');await page.setViewportSize({width:1600,height:1000});await select('capri:supply_activity:OLIV');
 });
 await check('200% browser-zoom equivalent: half CSS viewport, DPR2 and correct picking',async()=>{
  const c=await browser.newContext({viewport:{width:800,height:500},deviceScaleFactor:2}),p=await c.newPage();await p.goto(url);await hook(p);await p.click('[data-open-taxonomy="capri"]');await ready(p);await open('capri','capri:supply_activity:OLIV','',p);
  readable(await activeLabel(p));const button=p.locator('.taxonomy-atlas-label.is-selected:visible');await button.click();assert.equal(await p.evaluate(()=>__atlas.selected),'capri:supply_activity:OLIV');
  const dpr=await p.evaluate(()=>devicePixelRatio);assert.equal(dpr,2);await p.screenshot({path:path.join(output,'08-zoom-200-prozent.png')});report.screenshots.push('08-zoom-200-prozent.png');await c.close();
  return {method:'CSS viewport 800×500 and DPR2 reproduces layout/picking of 1600×1000 at 200%; browser chrome zoom UI not used'};
 });
 await check('Reduced motion stops transitions and idle rendering; visibility pauses rendering',async()=>{
  await page.emulateMedia({reducedMotion:'reduce'});await select('capri:supply_activity:OLIV');assert.equal(await page.evaluate(()=>__atlas.depth.rig.transition),null);
  const count=await page.evaluate(()=>__atlas.depth.graphics.renderer.info.render.frame);await page.waitForTimeout(650);assert.equal(await page.evaluate(()=>__atlas.depth.graphics.renderer.info.render.frame),count);
  const state=await page.evaluate(()=>{__atlas.depth.visible=false;__atlas.depth.pause();__atlas.depth.requestRender();return {frame:__atlas.depth.animationFrame,pulse:__atlas.depth.pulseTimer};});assert.ok(!state.frame&&!state.pulse);
  await page.evaluate(()=>{__atlas.depth.visible=true;__atlas.depth.requestRender();});await page.emulateMedia({reducedMotion:'no-preference'});
 });
 await check('Qualified measure assignment, JSON pointer and dashboard target remain exact',async()=>{
  await page.evaluate(()=>localStorage.removeItem('deja-mett.taxonomy-dimension.jrc'));await open('jrc',fixture.id,fixture.measureId);
  const target=await page.evaluate(()=>{const d=__atlas.currentTargets[0];return {file:d.file,pointer:d.pointer,fieldId:d.fieldId,refs:d.refs,dashboardField:d.dashboardTarget.fieldId};});
  await page.locator('[data-tax-action="json"]').click();await page.waitForSelector('.json-selected',{timeout:30000});
  assert.equal(await page.locator('.json-file-line code').innerText(),target.file);assert.equal(await page.locator('.json-pointer-line code').first().innerText(),target.pointer||'/');await page.locator('[data-source-ui="close"]').click();
  await open('jrc',fixture.id,fixture.measureId);await page.locator('[data-tax-action="requirement"]').click();await page.locator('[data-tax-action="close"]').click();
  await page.waitForFunction(value=>location.hash.includes(encodeURIComponent(value)),target.dashboardField);assert.ok(await page.locator('[data-detail-anchor]').count());return target;
 });
 await check('PDF action hands original annotation IDs to existing source viewer',async()=>{
  await open('jrc',fixture.id,fixture.measureId);const expected=await page.evaluate(()=>__atlas.currentTargets[0].refs);
  await page.evaluate(()=>{const original=__atlas.callbacks.openPdf;__atlas.callbacks.openPdf=d=>{window.__pdfHandoff={measureId:d.measureId,refs:[...d.refs],fieldId:d.fieldId};return original(d);};});
  await page.locator('[data-tax-action="pdf"]').click();await page.waitForSelector('.source-workspace');assert.deepEqual(await page.evaluate(()=>__pdfHandoff.refs),expected);
  await page.waitForTimeout(500);await page.locator('[data-source-ui="close"]').click();return {annotationRefs:expected,scope:'Exact handoff and viewer opening; document rendering depends on local original PDFs'};
 });
 await check('Repeated opening/closing releases each WebGL canvas and resources',async()=>{
  const results=[];for(let i=0;i<8;i++){
   await open(i%2?'jrc':'capri',i%2?'jrc:P211':'capri:supply_activity:GRAS');assert.equal(await page.locator('canvas.taxonomy-atlas-canvas').count(),1);
   await page.locator('[data-tax-action="close"]').click();results.push(await page.evaluate(()=>({canvas:document.querySelectorAll('canvas.taxonomy-atlas-canvas').length,graphics:__atlas.depth.graphics,labels:__atlas.depth.labels,frame:__atlas.depth.animationFrame,pulse:__atlas.depth.pulseTimer})));
  }assert.ok(results.every(r=>r.canvas===0&&!r.graphics&&!r.labels&&!r.frame&&!r.pulse));return {cycles:results.length};
 });
 await check('WebGL context loss returns to full 2D with exact selection',async()=>{
  await open('capri','capri:supply_activity:OLIV');await page.evaluate(()=>__atlas.depth.graphics.renderer.getContext().getExtension('WEBGL_lose_context').loseContext());await ready(page,'2d');
  assert.equal(await selected(),'capri:supply_activity:OLIV');assert.equal(await page.locator('[data-tax-node]').count(),472);assert.ok(await page.locator('.taxonomy-render-status').isVisible());assert.equal(await page.locator('canvas.taxonomy-atlas-canvas').count(),0);
 });
 await check('Missing WebGL capability isolates failure from dashboard startup',async()=>{
  const c=await browser.newContext({viewport:{width:1100,height:800}}),p=await c.newPage();
  await p.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...options){return /^(webgl2?|experimental-webgl)$/.test(type)?null:original.call(this,type,...options);};});
  await p.goto(url);await hook(p);await p.click('[data-open-taxonomy="jrc"]');await ready(p,'2d');assert.equal(await p.locator('[data-tax-node]').count(),385);assert.ok(await p.locator('.taxonomy-render-status').isVisible());await c.close();
 });
 await check('Failed lazy renderer download preserves dashboard and 2D taxonomy',async()=>{
  const c=await browser.newContext({viewport:{width:1100,height:800}}),p=await c.newPage();await p.route('**/js/taxonomy-depth-view.js',route=>route.abort('failed'));
  await p.goto(url);await hook(p);await p.click('[data-open-taxonomy="capri"]');await ready(p,'2d');assert.equal(await p.locator('[data-tax-node]').count(),472);assert.ok(await p.locator('.taxonomy-render-status').isVisible());await c.close();
 });
 await check('Touch drag, pinch and explicit rotation avoid accidental selections',async()=>{
  const c=await browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:2}),p=await c.newPage();await p.goto(url);await hook(p);await p.click('[data-open-taxonomy="capri"]');await ready(p);await open('capri','capri:supply_activity:OLIV','',p);
  assert.ok(await p.locator('[data-tax-action="touch-rotate"]').isVisible());const id=await p.evaluate(()=>__atlas.selected),r=await p.locator('.taxonomy-viewport').boundingBox();
  const session=await c.newCDPSession(p),x=r.x+r.width*.45,y=r.y+r.height*.5;
  const send=(type,points)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:points.map(([px,py,id])=>({x:px,y:py,id,radiusX:8,radiusY:8,force:1}))});
  const before=await p.evaluate(()=>__atlas.depth.rig.snapshot());await send('touchStart',[[x-35,y,1],[x+35,y,2]]);await send('touchMove',[[x-58,y+6,1],[x+58,y+6,2]]);await send('touchEnd',[]);await settle(p);assert.equal(await p.evaluate(()=>__atlas.selected),id);assert.ok((await p.evaluate(()=>__atlas.depth.rig.snapshot())).distance<before.distance);
  await p.locator('[data-tax-action="touch-rotate"]').tap();const yaw=await p.evaluate(()=>__atlas.depth.rig.state.yaw);await send('touchStart',[[x,y,3]]);await send('touchMove',[[x+65,y+15,3]]);await send('touchEnd',[]);await settle(p);assert.equal(await p.evaluate(()=>__atlas.selected),id);assert.notEqual(await p.evaluate(()=>__atlas.depth.rig.state.yaw),yaw);
  await p.locator('[data-tax-action="focus"]').click();await settle(p);await p.screenshot({path:path.join(output,'09-touch-schmal.png')});report.screenshots.push('09-touch-schmal.png');await c.close();
 });
 await check('All runtime 3D assets load locally; no unhandled application errors',async()=>{
  assert.equal(report.externalRequests.length,0);assert.equal(report.pageErrors.length,0);
  const unexpected=report.failedResponses.filter(r=>!/(?:assets\/(?:deja-mett-sidebar|slate-texture)\.png|pdf\/doc-\d+\.pdf)$/.test(r.url));assert.deepEqual(unexpected,[]);
 });
}catch(error){report.checks.push({name:'Acceptance harness',status:'failed',error:error.stack});console.error(error);}
finally{
 report.finished=new Date().toISOString();report.passed=report.checks.filter(c=>c.status==='passed').length;report.failed=report.checks.filter(c=>c.status==='failed').length;
 if(report.failedResponses.some(r=>/\/pdf\//.test(r.url)))report.limitations.push('The input project does not contain the requested original PDF; annotation handoff was checked, page rendering was unavailable.');
 report.limitations.push('Chromium/WebGL acceptance is not a substitute for a hardware benchmark or testing every browser/touch device.');
 await fs.writeFile(path.join(output,'browser-report.json'),JSON.stringify(report,null,2)+'\n');await browser.close();console.log(`${report.passed} passed, ${report.failed} failed. ${output}`);process.exitCode=report.failed?1:0;
}
