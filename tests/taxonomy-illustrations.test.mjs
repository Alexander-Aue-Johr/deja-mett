import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {taxonomyIllustrations,illustrationAssignment,illustrationCredits,illustrationCreditsHTML,illustrationLegendHTML,overviewIllustrations,overviewCreditsHTML,overviewModelPlacement,modelAvailabilityMessage} from '../web/js/taxonomy-illustrations.js';
import {animalAssetPath,animalDisplayPreferences,saveAnimalDisplayPreference} from '../web/js/animal-illustrations.js';
import {animalIllustrations} from '../web/js/animal-display.js';

const node=(id)=>({id,code:'SAME',kind:'class',parent_id:null});
function fixture(){
 const registry={sources:{},schemes:{},model_illustrations:{assets:[{
  id:'water',title:'Water',author:'Example author',source_url:'https://example.org/water',entry_path:'assets/taxonomy-models/water/model.glb',
  license:{id:'CC0-1.0',url:'https://creativecommons.org/publicdomain/zero/1.0/',attribution:'Water by Example author'},animation_clip:null,
 }],recipes:[{id:'slurry',label:{de:'Gülle',en:'Slurry'},components:[{asset_id:'water',material:{color:'#735435',roughness:.2}},{primitive:'tank'}]}],assignments:[]}};
 for(const scheme of ['jrc','capri','eurostat_animals','jrc_csp'])registry.schemes[scheme]={root:scheme+':same',nodes:[node(scheme+':same'),node(scheme+':other')]};
 registry.model_illustrations.assignments=[{class_id:'jrc:same',recipe_id:'slurry',kind:'symbolic',note:{de:'Bedingter Bezug',en:'Conditional context'}},{class_id:'capri:same',recipe_id:null,kind:'unavailable',note:{de:'Kein geeignetes Motiv'}},{class_id:'jrc_csp:same',recipe_id:'slurry'}];
 return registry;
}

test('illustrations use full class IDs and explicit assignments, not shared codes or ancestors',()=>{
 const data=fixture(),before=JSON.stringify(data),jrc=taxonomyIndex(data,'jrc'),capri=taxonomyIndex(data,'capri');
 const result=taxonomyIllustrations('jrc:same',jrc);
 assert.equal(result.length,1);assert.equal(result[0].recipe.id,'slurry');
 assert.strictEqual(taxonomyIllustrations('jrc:same',jrc),result,'Resolution is cached outside the render loop');
 assert.deepEqual(taxonomyIllustrations('jrc:other',jrc),[]);
 assert.deepEqual(taxonomyIllustrations('capri:same',capri),[]);
 assert.equal(illustrationAssignment('capri:same',capri).kind,'unavailable');
 assert.equal(JSON.stringify(data),before,'Display resolution must not change definitions or assignments');
});

test('JRC-CSP is excluded even if supplied with an illustration assignment',()=>{
 const index=taxonomyIndex(fixture(),'jrc_csp');
 assert.deepEqual(taxonomyIllustrations('jrc_csp:same',index),[]);
 assert.equal(illustrationAssignment('jrc_csp:same',index),null);
 assert.equal(illustrationCreditsHTML('jrc_csp:same',index),'');
});

test('a shared drawing never lends its other class label to the current class',()=>{
 const data=fixture();data.schemes.jrc.nodes[0].labels={de:'Einarbeitung innerhalb von 24 Stunden',en:'Incorporation within 24h'};
 data.model_illustrations.recipes[0].label={de:'Einarbeitung innerhalb von 6 Stunden',en:'Incorporation within 6h'};
 const index=taxonomyIndex(data,'jrc'),model=taxonomyIllustrations('jrc:same',index)[0];
 assert.match(model.caption.de,/24 Stunden/);assert.match(model.caption.en,/24h/);
 assert.doesNotMatch(model.caption.de,/6 Stunden/);assert.doesNotMatch(illustrationCreditsHTML('jrc:same',index),/6 Stunden/);
});

test('missing models point to the correct project sources, including mixed recipes',()=>{
 const legacy=modelAvailabilityMessage(null,{asset:'sheep',file:'Sheep.glb'});
 assert.match(legacy,/Originalprojekt/);assert.doesNotMatch(legacy,/Projektbestand wiederherstellen/);
 const mixed=modelAvailabilityMessage({assetLegacy:true,assetTitle:'Sheep'},{asset:'recipe:mixed',recipe:{}});
 assert.match(mixed,/Originalprojekt/);assert.match(mixed,/Sheep/);
 assert.match(modelAvailabilityMessage(null,{asset:'recipe:wheat',recipe:{}}),/python download_taxonomy_models\.py/);
});

test('all component sources, licence attribution and material changes reach the inspector',()=>{
 const index=taxonomyIndex(fixture(),'jrc'),credits=illustrationCredits('jrc:same',index),html=illustrationCreditsHTML('jrc:same',index);
 assert.equal(credits.length,1);assert.equal(credits[0].asset.author,'Example author');
 for(const text of ['Water','Example author','CC0-1.0','https://example.org/water','#735435','Rauheit 0.2','Bedingter Bezug','projektinterne Komposition','keine Klassenzuordnung'])assert.ok(html.includes(text),text);
 const english=illustrationCreditsHTML('jrc:same',index,'en');assert.match(english,/Models, sources and licences/);assert.match(english,/Conditional context/);
});

test('the same asset in multiple components has one credit with every alteration',()=>{
 const data=fixture();data.model_illustrations.recipes[0].components.push({asset_id:'water',material:{opacity:.4}});
 const index=taxonomyIndex(data,'jrc');assert.equal(illustrationCredits('jrc:same',index).length,1);
 const html=illustrationCreditsHTML('jrc:same',index);assert.equal((html.match(/<li>/g)||[]).length,1);assert.match(html,/Deckkraft 0.4/);
});

test('model credits escape text and reject script and data URLs',()=>{
 const data=fixture(),asset=data.model_illustrations.assets[0];
 asset.title='<img src=x onerror=alert(1)>';asset.author='<script>bad</script>';asset.source_url='javascript:alert(1)';asset.license.url='data:text/html,bad';asset.notes='<svg onload=bad>';
 const html=illustrationCreditsHTML('jrc:same',taxonomyIndex(data,'jrc'));
 assert.doesNotMatch(html,/<img|<script|<svg|href="(?:javascript:|data:)/);
 assert.match(html,/&lt;img/);assert.match(html,/&lt;script/);assert.match(html,/&lt;svg/);
});

test('existing Eurostat animal rigs and aggregate bays are preserved for the same explicit model set',()=>{
 const registry=JSON.parse(fs.readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
 const beforeIndex=taxonomyIndex(registry,'eurostat_animals'),id='eurostat:animals:A0020',legacy=animalIllustrations(id,beforeIndex);
 assert.equal(legacy.length,4);
 registry.model_illustrations={assets:legacy.map(d=>({id:d.asset,entry_path:animalAssetPath(d),title:d.asset,author:'Gobkit',license:{id:'CC0'}})),recipes:[{id:'group',label:{de:'Tiergruppe'},components:legacy.map(d=>({asset_id:d.asset}))}],assignments:[{class_id:id,recipe_id:'group',kind:'representative',note:{de:'Belegte Gruppenmitglieder'}}]};
 const index=taxonomyIndex(registry,'eurostat_animals'),models=taxonomyIllustrations(id,index);
 assert.deepEqual(models.map(d=>d.asset),legacy.map(d=>d.asset));
 assert.ok(models.every(d=>!d.recipe&&d.creditRecipe),'Legacy rendering and registry credits stay separate');
 assert.equal(illustrationCredits(id,index).length,4);
});

test('missing optional registry preserves existing animals and leaves other schemes usable',()=>{
 const data=fixture();delete data.model_illustrations;
 assert.equal(taxonomyIndex(data,'jrc').illustrations,null);
 assert.deepEqual(taxonomyIllustrations('jrc:same',taxonomyIndex(data,'jrc')),[]);
});

test('overview motifs resolve only an explicit panel and scheme, independently of class assignments',()=>{
 const data=fixture();data.model_illustrations.overview_assignments=[{scheme:'jrc',panel_id:'jrc:MX',recipe_id:'slurry',note:{de:'Festmist und Gülle',en:'Solid and liquid manure'}}];
 const before=JSON.stringify(data),index=taxonomyIndex(data,'jrc'),motifs=overviewIllustrations('jrc:MX',index);
 assert.equal(motifs.length,1);assert.strictEqual(overviewIllustrations('jrc:MX',index),motifs);
 assert.deepEqual(taxonomyIllustrations('jrc:MX',index),[],'A panel motif never creates a class illustration assignment');
 assert.deepEqual(overviewIllustrations('jrc:same',index),[]);
 assert.deepEqual(overviewIllustrations('jrc:MX',taxonomyIndex(data,'capri')),[]);
 assert.deepEqual(overviewIllustrations('jrc:MX',taxonomyIndex(data,'jrc_csp')),[]);
 const html=overviewCreditsHTML('jrc:MX',index);for(const text of ['Motiv dieser Ebene','Water','Example author','CC0-1.0','Festmist und Gülle','keine Klassenzuordnung'])assert.ok(html.includes(text),text);
 assert.equal(JSON.stringify(data),before);
});

test('weight and age legends are explicitly authored, localised and safely escaped',()=>{
 const data=fixture();data.model_illustrations.recipes[0].legend={de:'1 Gewicht = 10 kg; 3 halbtransparente Gewichte bis 50 kg. <Grenze>',en:'One weight = 10 kg.'};
 const index=taxonomyIndex(data,'jrc'),html=illustrationLegendHTML('jrc:same',index);
 assert.match(html,/1 Gewicht = 10 kg/);assert.match(html,/&lt;Grenze&gt;/);assert.doesNotMatch(html,/<Grenze>/);
 assert.match(illustrationLegendHTML('jrc:same',index,'en'),/One weight/);
 assert.equal(illustrationLegendHTML('jrc:other',index),'');
});

test('panel motif placement reserves a left-side bay without mutating the panel or its cards',()=>{
 const entry={origin:{x:100,y:200,z:0},width:1280,height:920},before=JSON.stringify(entry);
 const placement=overviewModelPlacement(entry);
 assert.ok(placement.x+placement.size/2<entry.origin.x-entry.width/2);
 assert.equal(placement.size,320);assert.equal(JSON.stringify(entry),before);
 assert.deepEqual(overviewModelPlacement(entry),placement,'Visibility choices do not enter the layout');
});

test('explicit scale and placement are never discarded by the legacy animal optimisation',()=>{
 const data=JSON.parse(fs.readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8')),id='eurostat:animals:A3100';
 const legacy=animalIllustrations(id,taxonomyIndex(data,'eurostat_animals'))[0];
 data.model_illustrations={assets:[{id:legacy.asset,entry_path:animalAssetPath(legacy)}],recipes:[{id:'small',label:{de:'Klein'},components:[{asset_id:legacy.asset,scale:.45}]}],assignments:[{class_id:id,recipe_id:'small',kind:'illustration'}]};
 const model=taxonomyIllustrations(id,taxonomyIndex(data,'eurostat_animals'))[0];assert.equal(model.recipe.components[0].scale,.45);assert.equal(model.asset,'recipe:small');
});

test('shared illustration preferences preserve existing saved animal choices without touching search state',t=>{
 const old=Object.getOwnPropertyDescriptor(globalThis,'localStorage'),store=new Map([['deja-mett.animals.models','off'],['measure-search','unchanged']]);
 Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{getItem:key=>store.get(key),setItem:(key,value)=>store.set(key,value)}});
 t.after(()=>{if(old)Object.defineProperty(globalThis,'localStorage',old);else delete globalThis.localStorage;});
 assert.deepEqual(animalDisplayPreferences(),{models:false,animations:true,minPixels:12});
 saveAnimalDisplayPreference('models',true);saveAnimalDisplayPreference('animations',false);
 saveAnimalDisplayPreference('query','bad');
 assert.deepEqual(animalDisplayPreferences(),{models:true,animations:false,minPixels:12});assert.equal(store.get('measure-search'),'unchanged');assert.equal(store.size,3);
 saveAnimalDisplayPreference('minPixels',35);assert.equal(animalDisplayPreferences().minPixels,35);
 store.set('deja-mett.animals.minPixels','invalid');assert.equal(animalDisplayPreferences().minPixels,12);
 saveAnimalDisplayPreference('minPixels',-5);assert.equal(animalDisplayPreferences().minPixels,2);
});
