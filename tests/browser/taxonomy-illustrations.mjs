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
 await check('Every existing atlas panel has a visible overview motif in its reserved left-side bay',async()=>{
  const panels={};
  for(const [scheme,expected]of [['jrc',18],['capri',6],['eurostat_animals',7]]){
   await open(scheme,selections[scheme]);
   await page.evaluate(()=>__illustrationAtlas.depth.overview({animate:false,history:false}));
   await page.waitForFunction(expected=>[...(__illustrationAtlas.depth.animals?.instances.values()||[])].filter(i=>i.overview&&i.group.visible).length===expected,expected,{timeout:60000});
   const value=await page.evaluate(()=>{
    const d=__illustrationAtlas,view=d.depth,models=[...view.animals.instances.values()].filter(i=>i.overview);
    return {panels:view.atlas.panels.length,motifs:models.length,positions:models.map(i=>({id:i.card.panelId,x:i.group.position.x,edge:view.graphics.panels.get(i.card.panelId).origin.x-view.graphics.panels.get(i.card.panelId).width/2})),
     credits:!!d.footer.querySelector('.taxonomy-overview-credits'),nodes:d.index.nodes.size};
   });
   assert.equal(value.panels,expected);assert.equal(value.motifs,expected);assert.ok(value.positions.every(p=>p.x<p.edge));assert.equal(value.credits,true);
   await screenshot('overview-motifs-'+scheme);panels[scheme]=value.panels;
  }
  return {panels,total:Object.values(panels).reduce((sum,n)=>sum+n,0)};
 });
 await check('An original farm plot replaces the presentation disc in the real rendered composition',async()=>{
  const id=await page.evaluate(()=>{
   const r=__illustrationAtlas.data.taxonomies.model_illustrations,ground=new Set(r.recipes.filter(r=>r.components.some(c=>c.placement==='ground'&&c.asset_id==='farm-plot')).map(r=>r.id));
   return r.assignments.find(a=>a.class_id.startsWith('jrc:')&&ground.has(a.recipe_id))?.class_id;
  });assert.ok(id);await open('jrc',id);await waitSelected();
  const value=await page.evaluate(()=>{const i=[...__illustrationAtlas.depth.animals.instances.values()].find(i=>i.definitionId===__illustrationAtlas.selected);return {ground:i.ground?.length||0,disc:!!i.group.getObjectByName('illustration-display-disc'),grounded:i.presentation.grounded};});
  assert.equal(value.ground,1);assert.equal(value.disc,false);assert.equal(value.grounded,true);await screenshot('original-farm-ground');return value;
 });
 await check('The 20–50 kg piglet composition shows two solid and three translucent weight symbols with a visible legend',async()=>{
  const id=await page.evaluate(()=>{
   const r=__illustrationAtlas.data.taxonomies.model_illustrations,recipes=new Set(r.recipes.filter(r=>{
    const w=r.components.filter(c=>c.primitive==='weight');return r.components.some(c=>c.asset_id==='piglet')&&w.length===5&&w.filter(c=>c.material?.opacity<1).length===3;
   }).map(r=>r.id));return r.assignments.find(a=>a.class_id.startsWith('eurostat:animals:')&&recipes.has(a.recipe_id))?.class_id;
  });assert.ok(id);await open('eurostat_animals',id);await waitSelected();
  const value=await page.evaluate(()=>{
   const d=__illustrationAtlas,i=[...d.depth.animals.instances.values()].find(i=>i.definitionId===d.selected),frames=i.object.children.filter(c=>c.userData.illustrationComponent?.primitive==='weight');
    return {weights:frames.map(frame=>{const opacity=[];frame.traverse(n=>{if(n.isMesh)for(const m of Array.isArray(n.material)?n.material:[n.material])opacity.push(m.opacity);});return [...new Set(opacity)];}),legend:d.footer.querySelector('.taxonomy-model-legend')?.textContent,label:d.footer.querySelector('.taxonomy-selected-title')?.textContent};
  });
  assert.equal(value.weights.length,5);assert.equal(value.weights.filter(values=>values.every(v=>v===1)).length,2);assert.equal(value.weights.filter(values=>values.every(v=>v>0&&v<1)).length,3);assert.match(value.legend,/10\s*kg/);assert.match(value.label,/20\s*kg/);assert.match(value.label,/weniger als 50\s*kg/);
  await screenshot('piglet-weight-range');return value;
 });
 await check('Rising breeding hearts animate in the browser and stop when the shared animation switch is off',async()=>{
  const id=await page.evaluate(()=>{
   const r=__illustrationAtlas.data.taxonomies.model_illustrations,recipes=new Set(r.recipes.filter(r=>r.components.some(c=>c.asset_id==='heart'&&c.motion==='rise')&&r.components.some(c=>c.asset_id==='pig')).map(r=>r.id));
   return r.assignments.find(a=>a.class_id.startsWith('eurostat:animals:')&&recipes.has(a.recipe_id))?.class_id;
  });assert.ok(id);await open('eurostat_animals',id);await waitSelected();
  if(await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed')!=='true')await page.locator('[data-tax-animal="animations"]').click();
  await page.evaluate(()=>{const i=[...__illustrationAtlas.depth.animals.instances.values()].find(i=>i.definitionId===__illustrationAtlas.selected);window.__heartFrame=i.object.children.find(c=>c.userData.illustrationComponent?.motion==='rise');window.__heartStart=__heartFrame.position.y;});
  await page.waitForFunction(()=>Math.abs(__heartFrame.position.y-__heartStart)>.001,null,{timeout:10000});
  await page.locator('[data-tax-animal="animations"]').click();
  const before=await page.evaluate(()=>__heartFrame.position.y);
  await page.evaluate(()=>new Promise(resolve=>setTimeout(resolve,180)));
  assert.equal(await page.evaluate(()=>__heartFrame.position.y),before);await screenshot('pig-breeding-family');
  await page.locator('[data-tax-animal="animations"]').click();return {id,animatedAndStopped:true};
 });
 await check('The under-20 kg piglet is visibly smaller than the 20–50 kg piglet after scene fitting',async()=>{
  const sizes={};
  for(const [id,key]of [['eurostat:animals:A3110','under20'],['eurostat:animals:A3131','from20to50']]){
   await open('eurostat_animals',id);await waitSelected();
   sizes[key]=await page.evaluate(async()=>{
    const THREE=await import('./vendor/three/three.module.min.js'),i=[...__illustrationAtlas.depth.animals.instances.values()].find(i=>i.definitionId===__illustrationAtlas.selected);
    i.group.updateMatrixWorld(true);const piglet=i.object.children.find(c=>c.userData.illustrationComponent?.asset_id==='piglet'),size=new THREE.Box3().setFromObject(piglet).getSize(new THREE.Vector3());
    return {height:size.y/ i.card.entry.scale,weights:i.object.children.filter(c=>c.userData.illustrationComponent?.primitive==='weight').length};
   });
   await screenshot('piglet-'+key);
  }
  assert.equal(sizes.under20.weights,2);assert.equal(sizes.from20to50.weights,5);assert.ok(sizes.under20.height<sizes.from20to50.height*.9);return sizes;
 });
 await check('Animals, repeated quantity symbols and grazing grass stand on their shared real surface',async()=>{
  const heavy=await page.evaluate(()=>{
   const r=__illustrationAtlas.data.taxonomies.model_illustrations,recipes=new Set(r.recipes.filter(r=>r.components.filter(c=>c.primitive==='weight').length===11&&r.components.some(c=>c.asset_id==='pig')).map(r=>r.id));
   return r.assignments.find(a=>a.class_id.startsWith('eurostat:animals:')&&recipes.has(a.recipe_id))?.class_id;
  });assert.ok(heavy);
  const restore=await page.locator('[data-tax-animal="animations"]').getAttribute('aria-pressed')==='true';
  if(restore)await page.locator('[data-tax-animal="animations"]').click();
  const values=[];
  for(const [scheme,id]of [['eurostat_animals','eurostat:animals:A3110'],['eurostat_animals','eurostat:animals:A3131'],['eurostat_animals',heavy],['jrc','jrc:G1X']]){
   await open(scheme,id);
   await page.evaluate(async()=>{__illustrationAtlas.depth.animals?.clear();await __illustrationAtlas.depth.updateAnimals();});await waitSelected();
   const value=await page.evaluate(async()=>{
    const THREE=await import('./vendor/three/three.module.min.js'),{animalBounds}=await import('./js/taxonomy-animal-models.js'),d=__illustrationAtlas,i=[...d.depth.animals.instances.values()].find(i=>i.definitionId===d.selected);
    i.group.updateMatrixWorld(true);const surface=i.ground?.length?animalBounds(i.ground[0]).max.y:i.group.localToWorld(new THREE.Vector3()).y;
    const frames=i.object.children.filter(c=>c.userData.illustrationComponent?.placement==='surface'),scale=i.object.scale.y*i.card.entry.scale;
    return {id:d.selected,parts:frames.length,errors:frames.map(frame=>Math.abs(animalBounds(frame).min.y-surface-(frame.userData.illustrationComponent.position?.[1]||0)*scale)),tolerance:i.bay.modelSize*i.card.entry.scale*.002};
   });
   assert.ok(value.parts>=3);assert.ok(value.errors.every(error=>error<value.tolerance),JSON.stringify(value));values.push(value);
   if(id===heavy||id==='jrc:G1X')await screenshot(id===heavy?'heavy-pig-surface':'grazing-plot-surface');
  }
  if(restore)await page.locator('[data-tax-animal="animations"]').click();return values;
 });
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
}

if(process.argv[1]&&fileURLToPath(import.meta.url)===path.resolve(process.argv[1])){
 const args=process.argv.slice(2),option=(name,fallback)=>args.includes(name)?args[args.indexOf(name)+1]:fallback;
 if(args.includes('--help'))console.log('Usage: node tests/browser/taxonomy-illustrations.mjs --url http://127.0.0.1:8765 --output /tmp/deja-mett-model-check');
 else{
  const result=await runBrowserSuite({name:'taxonomy-illustrations',url:option('--url','http://127.0.0.1:8765'),output:option('--output','/tmp/deja-mett-model-check'),viewport:{width:1536,height:1000},run:checkTaxonomyIllustrations});
  if(result.failed)process.exitCode=1;
 }
}
