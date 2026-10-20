import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';

export async function checkAnimalAtlas({browser,context,page,url,output,report,check,screenshot,observed}){
async function hook(target){
 await target.goto(url);await target.waitForSelector('[data-open-taxonomy="eurostat_animals"]',{state:'attached',timeout:60000});
 await target.evaluate(async()=>{const {TaxonomyDialog}=await import('./js/taxonomy-dialog.js');const open=TaxonomyDialog.prototype.open;TaxonomyDialog.prototype.open=function(...values){window.__atlas=this;return open.apply(this,values)}});
 const trigger=target.locator('[data-open-taxonomy="eurostat_animals"]');if(await trigger.isHidden())await target.locator('[data-action="toggle-filters"]').click();await trigger.click();
 await target.waitForFunction(()=>window.__atlas?.el.open&&__atlas.el.querySelector('.atlas-loading').hidden);
}
async function settled(target=page){await target.waitForFunction(()=>__atlas.dimension!=='3d'||(__atlas.depth?.graphics&&!__atlas.depth.rig.transition&&!__atlas.depth.dirty&&!__atlas.depth.labelsDirty),null,{timeout:30000})}
async function openAnimal(id,measureId='',target=page){await target.evaluate(({id,measureId})=>__atlas.open({scheme:'eurostat_animals',id,measureId}),{id,measureId});await target.waitForFunction(()=>__atlas.el.querySelector('.atlas-loading').hidden);await settled(target)}
async function dimension(value,target=page){await target.locator(`[data-tax-dimension="${value}"]`).click();await target.waitForFunction(value=>__atlas.dimension===value&&__atlas.el.querySelector('.atlas-loading').hidden,value);await settled(target)}
async function waitModel(target=page){await target.waitForFunction(()=>__atlas.depth?.animals?.instances.size>0,null,{timeout:20000})}
const state=()=>page.evaluate(()=>({id:__atlas.selected,measureId:__atlas.measureId,language:__atlas.language,mode:__atlas.mode,occurrence:__atlas.dimension==='3d'?__atlas.depth.selectedOccurrenceId:__atlas.animalOccurrenceId,field:__atlas.assignmentField||null}));
 await hook(page);
 await check('All 213 official classes are reachable from the real dashboard atlas',async()=>{
  const found=await page.evaluate(()=>({scheme:__atlas.scheme,nodes:__atlas.index.tree.nodes.filter(n=>n.kind==='class').length,definitions:__atlas.depth.atlas.definitionOccurrences.size,panels:__atlas.depth.layers.length,diagnostics:__atlas.depth.atlas.diagnostics}));
  assert.equal(found.scheme,'eurostat_animals');assert.equal(found.nodes,213);assert.equal(found.definitions,213);assert.equal(found.panels,7);assert.deepEqual(found.diagnostics,[]);return found;
 });
 await check('Exact local Sheep.glb renders with a named idle clip in the one diagram renderer',async()=>{
  await openAnimal('eurostat:animals:A4100');await waitModel();
  const found=await page.evaluate(()=>({canvas:__atlas.viewport.querySelectorAll('canvas').length,models:[...__atlas.depth.animals.instances.values()].map(i=>({classId:i.definitionId,clip:i.clip.name,duration:i.clip.duration,tracks:i.clip.tracks.length,visible:i.group.visible})),rendererCalls:__atlas.depth.graphics.renderer.info.render.calls}));
  const sheep=found.models.find(model=>model.classId==='eurostat:animals:A4100');
  assert.equal(found.canvas,1);assert.ok(found.models.length>0);assert.equal(sheep.clip,'idle');assert.ok(sheep.duration<2);assert.equal(sheep.visible,true);return found;
 });
 await check('Idle animation advances actual rig state without playing the attack, death or walk tracks',async()=>{
  const before=await page.evaluate(()=>[...__atlas.depth.animals.instances.values()].map(i=>i.mixer.time));await page.waitForTimeout(250);const after=await page.evaluate(()=>[...__atlas.depth.animals.instances.values()].map(i=>({time:i.mixer.time,clip:i.action.getClip().name,actions:i.mixer._actions.filter(a=>a.isRunning()).map(a=>a.getClip().name)})));
  assert.ok(after[0].time>before[0]);assert.deepEqual(after[0].actions,['idle']);return {before,after};
 });
 await check('Animation toggle preserves a visible still model and stops its mixer',async()=>{
  await page.locator('[data-tax-animal="animations"]').click();const before=await page.evaluate(()=>[...__atlas.depth.animals.instances.values()][0].mixer.time);await page.waitForTimeout(250);const found=await page.evaluate(()=>{const i=[...__atlas.depth.animals.instances.values()][0];return {time:i.mixer.time,paused:i.action.paused,visible:i.group.visible}});assert.equal(found.time,before);assert.equal(found.paused,true);assert.equal(found.visible,true);return found;
 });
 await check('System reduced motion is respected and shown in accessible animation controls',async()=>{
  await page.emulateMedia({reducedMotion:'reduce'});await page.waitForFunction(()=>__atlas.el.querySelector('[data-tax-animal="animations"]').disabled);assert.equal(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed'),'false');
  assert.equal(await page.evaluate(()=>[...__atlas.depth.animals.instances.values()].every(i=>i.action.paused)),true);await page.emulateMedia({reducedMotion:'no-preference'});
 });
 await check('2D and 3D preserve exact class identity, occurrence, language, information mode and measure context',async()=>{
  await page.locator('[data-tax-language="en"]').click();await page.locator('[data-tax-mode="all"]').click();await settled();const before=await state();await dimension('2d');assert.deepEqual(await state(),before);
  assert.equal(await page.locator('.taxonomy-node.selected').count(),1);assert.ok(await page.locator('.taxonomy-node.selected').innerText().then(s=>s.includes('Live sheep')));
  await dimension('3d');assert.deepEqual(await state(),before);await page.locator('[data-tax-language="de"]').click();await page.locator('[data-tax-mode="labels"]').click();
 });
 await check('Full-list search reaches the donkey class and explicit hierarchy paths remain available',async()=>{
  await dimension('2d');await page.locator('.taxonomy-find').fill('A1210');await page.locator('[data-tax-action="find"]').click();assert.equal((await state()).id,'eurostat:animals:A1210');
  const result=await page.evaluate(()=>({panel:__atlas.animalPanelId,count:__atlas.callbacks.counts('eurostat_animals',__atlas.selected),node:__atlas.stage.querySelector('.taxonomy-node.selected')?.innerText}));assert.ok(result.node.includes('A1210'));return result;
 });
 await check('Keyboard navigation and local panel selector work in 2D',async()=>{
  const before=(await state()).id;await page.locator('.taxonomy-viewport').focus();await page.keyboard.press('ArrowDown');assert.notEqual((await state()).id,before);
  await page.locator('[data-tax-layer-select]').selectOption('eurostat:animals:view:sheep_goat');assert.equal(await page.evaluate(()=>__atlas.animalPanelId),'eurostat:animals:view:sheep_goat');
 });
 await check('Tiermodelle switch removes and restores model previews without changing the active class',async()=>{
  await openAnimal('eurostat:animals:A4100');if((await page.evaluate(()=>__atlas.dimension))!=='2d')await dimension('2d');const before=(await state()).id;
  await page.locator('[data-tax-animal="models"]').click();assert.equal(await page.locator('.taxonomy-animal-preview').count(),0);assert.equal((await state()).id,before);await page.locator('[data-tax-animal="models"]').click();assert.ok(await page.locator('.taxonomy-animal-preview').count()>0);
 });
 await check('Broad cattle and pig classes show examples, while limited livestock shows all four members',async()=>{
  await dimension('3d');
  for(const id of ['A2000','A3000']){
   await openAnimal('eurostat:animals:'+id);
   await page.waitForFunction(id=>[...__atlas.depth.animals.instances.values()].some(model=>model.definitionId==='eurostat:animals:'+id&&model.group.visible),id);
  }
  await openAnimal('eurostat:animals:A0020');
  await page.waitForFunction(()=>[...__atlas.depth.animals.instances.values()].filter(model=>model.definitionId===__atlas.selected&&model.group.visible).length===4);
  const assets=await page.evaluate(()=>[...__atlas.depth.animals.instances.values()].filter(model=>model.definitionId===__atlas.selected).map(model=>model.descriptor.asset).sort());
  assert.deepEqual(assets,['goat','highlandcow','pig','sheep']);
  await openAnimal('eurostat:animals:A2400');
  assert.equal(await page.evaluate(()=>[...__atlas.depth.animals.instances.values()].some(model=>model.definitionId===__atlas.selected)),false);
 });
 await check('Hidden-tab lifecycle pauses idle mixers and safely resumes the same rigs',async()=>{
  await openAnimal('eurostat:animals:A4100');await waitModel();
  if(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed')==='false')await page.locator('[data-tax-animal="animations"]').click();
  // Exercise the actual visibilitychange branch; headless Chromium does not
  // consistently mark tabs hidden merely by creating a second page.
  const before=await page.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'));return [...__atlas.depth.animals.instances.values()][0].mixer.time});
  await page.waitForTimeout(220);const paused=await page.evaluate(()=>[...__atlas.depth.animals.instances.values()][0].mixer.time);assert.equal(paused,before);
  await page.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))});
  // A software GPU may need more than one frame budget to resume a full atlas.
  // Wait for the observable mixer change, rather than a hardware-speed guess.
  await page.waitForFunction(time=>[...__atlas.depth.animals.instances.values()][0].mixer.time>time,paused,{timeout:5000});
 });
 await check('A nearby unselected class gets a model, including when zooming into the overview',async()=>{
  await page.evaluate(()=>{
   const depth=__atlas.depth;
   const sheep=[...depth.graphics.occurrences.values()].find(card=>card.definitionId==='eurostat:animals:A4100'&&card.panelId.endsWith(':sheep_goat'));
   __atlas.select(sheep.definitionId,{navigate:false,occurrenceId:sheep.id});
  });await settled();
  const frame=()=>page.evaluate(()=>{
   const depth=__atlas.depth,card=[...depth.graphics.occurrences.values()].find(card=>card.definitionId==='eurostat:animals:A4121'&&card.panelId.endsWith(':sheep_goat'));
   depth.rig.frame(depth.graphics.worldPoint(card.id),{width:card.box.w*card.entry.scale*2.7,height:card.box.h*card.entry.scale*3.5,yaw:card.entry.rotationY*180/Math.PI,animate:false});depth.requestRender();
  });
  const visible=()=>page.waitForFunction(()=>[...__atlas.depth.animals.instances.values()].some(model=>model.definitionId==='eurostat:animals:A4121'&&model.group.visible));
  await frame();await visible();assert.equal(await page.evaluate(()=>__atlas.selected),'eurostat:animals:A4100');
  await page.evaluate(()=>__atlas.depth.overview({animate:false,history:false}));
  await page.waitForFunction(()=>[...__atlas.depth.animals.instances.values()].every(i=>__atlas.depth.animals.footprint(i.card,i.bay,i.offset,__atlas.depth.rig.camera).pixels>=__atlas.depth.animals.minPixels*.85));
  await frame();await visible();assert.equal(await page.evaluate(()=>__atlas.depth.mode),'overview');
 });
 await check('Projected labels scale without changing their natural text wrapping',async()=>{
  await openAnimal('eurostat:animals:A2030');await waitModel();await settled();
  const measure=()=>page.evaluate(()=>{
   const label=__atlas.depth.labels.layer.querySelector('.taxonomy-atlas-label.is-selected');
   return {width:label.offsetWidth,height:label.offsetHeight,projected:label.getBoundingClientRect().width};
  });
  const before=await measure();await page.evaluate(()=>__atlas.depth.zoom(.5));await settled();const after=await measure();
  assert.equal(after.width,before.width);assert.equal(after.height,before.height);assert.ok(after.projected<before.projected);
 });
 await check('Animal previews appear in chapter headings and the active selection',async()=>{
  await openAnimal('eurostat:animals:A2030');await waitModel();
  await page.waitForFunction(()=>__atlas.el.querySelector('.animal-inspector-models .is-rendered'));
  await page.evaluate(()=>__atlas.depth.overview({animate:false,history:false}));await settled();
  await page.waitForFunction(()=>__atlas.el.querySelector('.atlas-chapter-animals .is-rendered'));
  assert.equal(await page.locator('.animal-preview-canvas').count(),1);
  assert.ok(await page.locator('.atlas-chapter-index svg').count()>0);
 });
 await check('Closing the dialog releases models and the WebGL renderer',async()=>{
  await openAnimal('eurostat:animals:A4200');await waitModel();await page.locator('[data-tax-action="close"]').click();assert.equal(await page.locator('.taxonomy-atlas-canvas').count(),0);assert.equal(await page.evaluate(()=>__atlas.depth.animals),null);
 });
 await check('WebGL context loss automatically returns to complete 2D with the same selection',async()=>{
  await openAnimal('eurostat:animals:A4100');await waitModel();const before=(await state()).id;
  await page.evaluate(()=>__atlas.depth.graphics.renderer.getContext().getExtension('WEBGL_lose_context').loseContext());await page.waitForFunction(()=>__atlas.dimension==='2d');assert.equal((await state()).id,before);assert.ok(await page.locator('.taxonomy-node.selected').isVisible());assert.ok(await page.locator('.taxonomy-render-status').innerText().then(s=>s.includes('2D')));
 });
 await check('No WebGL support still permits class search and all 2D controls',async()=>{
  const fallbackContext=await browser.newContext({viewport:{width:1250,height:850}});await fallbackContext.addInitScript(()=>{const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){return /webgl/i.test(type)?null:get.call(this,type,...args)}});const fallback=await fallbackContext.newPage();await hook(fallback);await fallback.waitForFunction(()=>__atlas.dimension==='2d');await openAnimal('eurostat:animals:A4200','',fallback);assert.equal(await fallback.evaluate(()=>__atlas.selected),'eurostat:animals:A4200');await fallbackContext.close();
 });
 await check('An individual model load failure does not disable classification, hierarchy or source actions',async()=>{
  const failedContext=await browser.newContext({viewport:{width:1250,height:850}});await failedContext.route('**/Goat.glb',route=>route.abort());const failed=await failedContext.newPage();await hook(failed);await openAnimal('eurostat:animals:A4200','',failed);await failed.waitForFunction(()=>!__atlas.el.querySelector('.taxonomy-render-status').hidden);assert.equal(await failed.evaluate(()=>__atlas.dimension),'3d');assert.equal(await failed.evaluate(()=>__atlas.selected),'eurostat:animals:A4200');await failedContext.close();
 });
 await check('Small viewport keeps dialog controls reachable with visible keyboard focus',async()=>{
  await page.setViewportSize({width:760,height:690});await page.locator('[data-tax-action="close"]').focus();assert.equal(await page.evaluate(()=>document.activeElement.dataset.taxAction),'close');
  const b=await page.locator('.taxonomy-dialog').boundingBox();assert.ok(b.width<=762);assert.ok(b.height<=692);await page.locator('.taxonomy-find').fill('A6710');await page.locator('.taxonomy-find').press('Enter');assert.equal((await state()).id,'eurostat:animals:A6710');await page.setViewportSize({width:1600,height:1000});
 });
 await check('A 150 percent pixel-scale viewport retains the selected class and readable labels',async()=>{
  const zoomContext=await browser.newContext({viewport:{width:1067,height:667},deviceScaleFactor:1.5});const zoomPage=await zoomContext.newPage();
  await hook(zoomPage);await openAnimal('eurostat:animals:A4100','',zoomPage);await dimension('2d',zoomPage);
  const bounds=await zoomPage.locator('.taxonomy-node.selected').boundingBox(),viewport=await zoomPage.locator('.taxonomy-viewport').boundingBox();
  assert.ok(bounds&&bounds.x>=viewport.x-1&&bounds.x+bounds.width<=viewport.x+viewport.width+1);assert.ok(bounds.y>=viewport.y-1&&bounds.y+bounds.height<=viewport.y+viewport.height+1);
  assert.equal(await zoomPage.evaluate(()=>__atlas.selected),'eurostat:animals:A4100');await zoomContext.close();
 });
 await check('Real K10 assignments expose distinct sheep and grazing-group contexts with PDF/JSON actions',async()=>{
  const found=await page.evaluate(()=>{for(const measure of __atlas.data.byId.values()){if(measure.code!=='K10')continue;const assigned=__atlas.callbacks.assignments(measure.id,'eurostat_animals');if(assigned.has('eurostat:animals:A4100')&&assigned.has('eurostat:animals:A0011'))return {id:measure.id,sheep:assigned.get('eurostat:animals:A4100').map(d=>({fieldId:d.fieldId,context:d.contextText||d.context,role:d.role,refs:d.refs?.length})),group:assigned.get('eurostat:animals:A0011').map(d=>({fieldId:d.fieldId,context:d.contextText||d.context,role:d.role,refs:d.refs?.length}))}}return null});
  assert.ok(found,'No substituted test data: K10 must exist with both actual assertion classes');await openAnimal('eurostat:animals:A4100',found.id);await dimension('2d');assert.ok(await page.locator('.animal-assertion-context').innerText().then(s=>s.length>40));assert.ok(await page.locator('[data-tax-action="pdf"]').isVisible());assert.ok(await page.locator('[data-tax-action="json"]').isVisible());await screenshot('eurostat-animals-2d-k10');
  await dimension('3d');await waitModel();await screenshot('eurostat-animals-3d-k10');await page.locator('[data-tax-action="overview"]').click();await settled();await screenshot('eurostat-animals-3d-overview');return found;
 });
 await check('CAPRI direct bands expose alternative parents and navigate to their far endpoint',async()=>{
  await page.evaluate(()=>__atlas.open({scheme:'capri',id:'capri:supply_activity:CITR'}));await settled();
  assert.ok(await page.evaluate(()=>__atlas.depth.graphics.bridges.some(b=>b.id.startsWith('parent-path:')&&b.targetId.endsWith(':FRU'))));
  const point=await page.evaluate(()=>{
   const d=__atlas.depth,g=d.graphics,r=d.host.getBoundingClientRect();
   for(const bridge of g.bridges)for(const segment of bridge.segments)for(const p of segment.points.slice(5,-5)){
    const q=g.project(p,d.rig.camera,g.width,g.height);
    if(!q.visible||q.x<20||q.y<20||q.x>g.width-20||q.y>g.height-20)continue;
    if(document.elementFromPoint(r.x+q.x,r.y+q.y)!==g.renderer.domElement||g.pick(q,d.rig.camera,g.width,g.height)?.kind==='card')continue;
    const hit=g.bridgeAt(q,d.rig.camera,g.width,g.height);
    if(hit&&hit.targetOccurrenceId!==d.selectedOccurrenceId)return {x:r.x+q.x,y:r.y+q.y,target:hit.targetOccurrenceId};
   }
   return null;
  });
  assert.ok(point,'An unobstructed band must be available');await page.mouse.move(point.x,point.y);
  await page.waitForFunction(()=>!!document.querySelector('.atlas-bridge-tooltip:not([hidden])'));
  await page.mouse.click(point.x,point.y);await page.waitForFunction(target=>__atlas.depth.selectedOccurrenceId===target,point.target);await settled();
  assert.ok(await page.evaluate(()=>__atlas.depth.graphics.bridges.every(b=>!b.participants)));
 });
 await check('No external runtime downloads are needed for taxonomy, labels, models or licenses',async()=>{assert.deepEqual(report.externalRequests,[]);return {localModelRequests:observed.filter(url=>/\/animals\/.*\.(glb|png)$/.test(url)),externalRequests:0}});
 await check('No uncaught JavaScript errors were raised by the tested dashboard',async()=>{assert.deepEqual(report.pageErrors,[])});
}
