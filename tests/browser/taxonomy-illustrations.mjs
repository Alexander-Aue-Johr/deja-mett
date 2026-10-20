import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {runBrowserSuite} from './browser-session.mjs';

/** Optional real-browser regression: generated catalogue and installed models. */
export async function checkTaxonomyIllustrations({page,url,check,screenshot,report}){
 const launch=async()=>{
  // A same-URL goto can be a hash navigation and leave the modal open.
  await page.goto('about:blank');
  await page.goto(url+'/#measures');
  await page.waitForSelector('[data-open-taxonomy="jrc"]',{state:'attached',timeout:60000});
  await page.evaluate(async()=>{
   const {TaxonomyDialog}=await import('./js/taxonomy-dialog.js'),open=TaxonomyDialog.prototype.open;
   TaxonomyDialog.prototype.open=function(...args){window.__illustrationAtlas=this;return open.apply(this,args);};
  });
  const button=page.locator('[data-open-taxonomy="jrc"]').first();
  if(await button.isHidden())await page.locator('[data-action="toggle-filters"]').click();
  await button.click();await page.waitForFunction(()=>window.__illustrationAtlas?.el.open&&__illustrationAtlas.el.querySelector('.atlas-loading').hidden);
 };
 const open=async(scheme,id)=>{
  await page.evaluate(({scheme,id})=>__illustrationAtlas.open({scheme,id}),{scheme,id});
  await page.waitForFunction(()=>__illustrationAtlas.el.querySelector('.atlas-loading').hidden);
  if(scheme!=='jrc_csp'&&await page.evaluate(()=>__illustrationAtlas.dimension!=='3d')){
   await page.locator('[data-tax-dimension="3d"]').click();await page.waitForFunction(()=>__illustrationAtlas.dimension==='3d'&&__illustrationAtlas.el.querySelector('.atlas-loading').hidden);
  }
 };
 const findClass=async(scheme,asset)=>page.evaluate(({scheme,asset})=>{
  const data=__illustrationAtlas.data.taxonomies,registry=data.model_illustrations,ids=new Set(data.schemes[scheme].nodes.filter(n=>n.kind==='class').map(n=>n.id));
  const recipes=new Map(registry.recipes.filter(r=>r.components.some(c=>c.asset_id===asset)).map(r=>[r.id,r]));
  // Prefer the specific single-species motif, not a broad aggregate that also
  // needs unrelated pre-existing assets absent from an incomplete export.
  return registry.assignments.filter(a=>ids.has(a.class_id)&&recipes.has(a.recipe_id)).sort((a,b)=>recipes.get(a.recipe_id).components.length-recipes.get(b.recipe_id).components.length)[0]?.class_id;
 },{scheme,asset});
 const waitSelected=async()=>page.waitForFunction(()=>[...(__illustrationAtlas.depth?.animals?.instances.values()||[])].some(i=>i.definitionId===__illustrationAtlas.selected&&i.group.visible),null,{timeout:30000});
 const results=async()=>page.evaluate(()=>({
  ids:[...new Set([...document.querySelectorAll('#catalogue-results [data-class-action="json"][data-measure]')].map(n=>n.dataset.measure))].sort(),hash:location.hash,
 }));
 await launch();
 const baseline=await results(),selections={};
 await check('The generated registry covers exactly the three illustrated schemes',async()=>{
  assert.ok(baseline.ids.length>0,'The dashboard must show actual measure result IDs');
  const value=await page.evaluate(()=>{
   const data=__illustrationAtlas.data.taxonomies,r=data.model_illustrations;
   return {nodes:Object.fromEntries(['capri','jrc','eurostat_animals'].map(s=>[s,data.schemes[s].nodes.length])),assignments:r.assignments.length,assets:r.assets.length,
    csp:r.assignments.filter(a=>data.schemes.jrc_csp.nodes.some(n=>n.id===a.class_id)).length};
  });assert.equal(value.assignments,Object.values(value.nodes).reduce((sum,n)=>sum+n,0));assert.equal(value.csp,0);return {...value,visibleMeasureResults:baseline.ids.length};
 });
 for(const [scheme,asset]of [['jrc','spray-bottle'],['capri','wheat'],['eurostat_animals','rabbit']]){
  await check(`${scheme}: a real sourced model renders beside its selected class`,async()=>{
   const id=await findClass(scheme,asset);assert.ok(id,`${scheme} has an explicit ${asset} illustration`);selections[scheme]=id;
   await open(scheme,id);await waitSelected();
   assert.ok(await page.locator('[data-tax-animal="models"]').isVisible());
   assert.ok(await page.locator('[data-tax-animal="animations"]').isVisible());
   const value=await page.evaluate(()=>({id:__illustrationAtlas.selected,calls:__illustrationAtlas.depth.graphics.renderer.info.render.calls,
    components:[...__illustrationAtlas.depth.animals.instances.values()].filter(i=>i.definitionId===__illustrationAtlas.selected).map(i=>i.object.children.length)}));
   assert.equal(value.id,id);assert.ok(value.calls>0);assert.ok(value.components.length>0);
   await page.waitForFunction(()=>__illustrationAtlas.footer.querySelector('.animal-model-slot.is-rendered'),null,{timeout:30000});
   await screenshot('models-'+scheme);return value;
  });
  await check(`${scheme}: the inspector credits every sourced component and keeps its qualifier visible`,async()=>{
   const value=await page.evaluate(()=>{
    const d=__illustrationAtlas,r=d.data.taxonomies.model_illustrations,a=r.assignments.find(a=>a.class_id===d.selected),recipe=r.recipes.find(recipe=>recipe.id===a.recipe_id);
    const assets=[...new Set(recipe.components.map(c=>c.asset_id).filter(Boolean))].map(id=>r.assets.find(a=>a.id===id));
    return {expected:assets.map(a=>({title:a.title,author:a.author,license:a.license.id,url:a.source_url})),text:d.footer.querySelector('.taxonomy-illustration-info').textContent,links:[...d.footer.querySelectorAll('.taxonomy-illustration-credits a')].map(a=>a.href),rows:d.footer.querySelectorAll('.taxonomy-illustration-credits li').length};
   });
   assert.equal(value.rows,value.expected.length);
   for(const asset of value.expected){assert.ok(value.text.includes(asset.title));assert.ok(value.text.includes(asset.author));assert.ok(value.text.includes(asset.license));assert.ok(value.links.includes(asset.url));}
   assert.match(value.text,/Illustration/);return {components:value.expected.length};
  });
 }
 await check('Model visibility and animation choices never change measure result IDs or search state',async()=>{
  const before=await results(),selected=await page.evaluate(()=>__illustrationAtlas.selected);
  assert.ok(before.ids.length>0,'Result invariance must not be satisfied by two empty lists');
  await page.locator('[data-tax-animal="models"]').click();
  assert.equal(await page.evaluate(()=>__illustrationAtlas.depth.animals.instances.size),0);
  assert.equal(await page.locator('.animal-inspector-models').count(),0);
  await page.locator('[data-tax-animal="animations"]').click();
  assert.deepEqual(await results(),before);assert.deepEqual(await results(),baseline);
  assert.equal(await page.evaluate(()=>__illustrationAtlas.selected),selected);
  await page.locator('[data-tax-animal="models"]').click();await waitSelected();
  assert.equal(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed'),'false');
  return {unchangedMeasureResults:before.ids.length,hash:before.hash};
 });
 await check('Saved choices apply to JRC, CAPRI and animals after reload',async()=>{
  await launch();
  for(const [scheme,id]of Object.entries(selections)){
   await open(scheme,id);assert.equal(await page.locator('[data-tax-animal="models"]').getAttribute('aria-pressed'),'true');
   assert.equal(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed'),'false');
  }
 });
 await check('JRC-CSP keeps its 2D-only interface and has no illustration controls or credits',async()=>{
  const id=await page.evaluate(()=>__illustrationAtlas.data.taxonomies.schemes.jrc_csp.root);await open('jrc_csp',id);
  assert.equal(await page.evaluate(()=>__illustrationAtlas.dimension),'2d');assert.equal(await page.locator('.taxonomy-animal-options').isVisible(),false);
  assert.equal(await page.locator('.taxonomy-illustration-info').count(),0);
 });
 await check('Keyboard controls, reduced motion, English labels and a narrow viewport remain usable',async()=>{
  await open('jrc',selections.jrc);await waitSelected();
  await page.locator('[data-tax-language="en"]').click();assert.equal(await page.locator('[data-tax-animal="models"]').innerText(),'3D models');
  await page.emulateMedia({reducedMotion:'reduce'});await page.waitForFunction(()=>__illustrationAtlas.el.querySelector('[data-tax-animal="animations"]').disabled);
  assert.equal(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed'),'false');
  await page.setViewportSize({width:760,height:780});await page.locator('[data-tax-animal="models"]').focus();await page.keyboard.press('Space');
  assert.equal(await page.locator('[data-tax-animal="models"]').getAttribute('aria-pressed'),'false');
  await page.keyboard.press('Space');await waitSelected();await screenshot('models-narrow-keyboard');
  await page.keyboard.press('Escape');assert.equal(await page.locator('.taxonomy-dialog').evaluate(el=>el.open),false);
  await page.emulateMedia({reducedMotion:'no-preference'});await page.setViewportSize({width:1536,height:1000});
 });
 report.limitations.push('Unavailable pre-existing binary assets are reported separately; this suite exercises installed new models and does not replace missing legacy files.');
}

if(process.argv[1]&&fileURLToPath(import.meta.url)===path.resolve(process.argv[1])){
 const args=process.argv.slice(2),option=(name,fallback)=>args.includes(name)?args[args.indexOf(name)+1]:fallback;
 if(args.includes('--help'))console.log('Usage: node tests/browser/taxonomy-illustrations.mjs --url http://127.0.0.1:8765 --output /tmp/deja-mett-model-check');
 else{
  const result=await runBrowserSuite({name:'taxonomy-illustrations',url:option('--url','http://127.0.0.1:8765'),output:option('--output','/tmp/deja-mett-model-check'),viewport:{width:1536,height:1000},run:checkTaxonomyIllustrations});
  if(result.failed)process.exitCode=1;
 }
}
