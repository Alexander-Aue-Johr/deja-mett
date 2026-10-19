/** Original application handlers with synthetic DOM; visual browser QA is separate. */
import test from 'node:test';
import assert from 'node:assert/strict';
import {createFilterHarness} from './helpers/filter-harness.mjs';
import {classificationContextFixture} from './helpers/classification-context-fixture.mjs';
import {defaultClassificationLabelPreferences,CLASSIFICATION_LABEL_STORAGE_KEY} from '../web/js/classification-labels.js';
import {TaxonomyDialog} from '../web/js/taxonomy-dialog.js';
const harness=options=>createFilterHarness({catalogue:classificationContextFixture(),...options});

test('Label controls are compact, German and independent from measure filtering, URL and CSV',async()=>{
 const app=await harness(),before=app.ids(),hash=app.hash();
 assert.match(app.html(),/data-class-label-settings/);
 assert.match(app.html(),/Klassifikationslabels/);
 assert.match(app.html(),/Maßnahmenfilter, Ergebnisanzahl und CSV-Auswahl bleiben davon unabhängig/);
 assert.equal((app.labelTags('own').match(/scheme-capri compact/g)||[]).length,1);
 assert.match(app.labelTags('own'),/data-class-field="classification-assertion:own-grass"/);
 app.click('action','export-csv');const csvBefore=(await app.downloads()).at(-1).bytes;
 app.labelSetting('systems','capri',false);app.labelSetting('origins','shared_rule');app.labelSetting('contexts','input_origin');
 assert.doesNotMatch(app.labelTags('own'),/scheme-capri compact/);
 assert.deepEqual(app.ids(),before);assert.equal(app.hash(),hash);
 app.click('action','export-csv');assert.deepEqual((await app.downloads()).at(-1).bytes,csvBefore);
 app.labelSetting('systems','capri');assert.match(app.labelTags('own'),/Betriebsmittel/);
 assert.equal((app.labelTags('own').match(/data-class-field="classification-assertion:own-grass"/g)||[]).length,4,'all four actions use the same own statement');
});
test('Preferences survive reload and reset without changing selected semantic filters',async()=>{
 const storage=new Map(),app=await harness({storage});
 app.classificationFacet('capri','contextRole','management');const state=app.state(),hash=app.hash();
 app.labelSetting('origins','measure',false);app.labelSetting('origins','shared_rule');app.labelSetting('contexts','input_origin');
 assert.ok(storage.has(CLASSIFICATION_LABEL_STORAGE_KEY));
 const reloaded=await harness({storage,initialHash:hash});assert.deepEqual(reloaded.labelPreferences(),app.labelPreferences());
 app.labelPreset();assert.deepEqual(app.labelPreferences(),defaultClassificationLabelPreferences());
 assert.deepEqual(app.state(),state);assert.equal(app.hash(),hash);
});
test('Every common context facet works without a selected code and round-trips on both routes',async()=>{
 const app=await harness();
 for(const route of ['measures','combinations']){
  app.setRoute(route,'region=BY&period=p2023');
  for(const scheme of ['capri','jrc','jrc_csp','eurostat_animals'])assert.match(app.panel(),new RegExp('data-class-facets="'+scheme+'"'));
  app.classificationFacet('capri','contextOrigin','shared_rule');app.classificationFacet('capri','contextRole','input_origin');
  assert.deepEqual(app.ids(),['own']);if(route==='combinations')assert.deepEqual(app.comboIds(),['own']);
  const url=new URLSearchParams(app.hash().split('?')[1]),saved=app.readFilters(url.toString());
  assert.deepEqual(saved.classFacets.capri,{contextOrigin:['shared_rule'],contextRole:['input_origin']});
  assert.equal(saved.capri,'');
  app.change('filter','capri','capri:OPOU');
  assert.deepEqual(app.state().classFacets.capri,{contextOrigin:['shared_rule'],contextRole:['input_origin']},'picking a code retains independent common context selections');
 }
});
test('Source actions select the visible own or shared assertion, including exact taxonomy evidence',async()=>{
 const app=await harness(),ownField='classification-assertion:own-grass';
 app.classificationAction('pdf','capri','capri:GRAS','own',ownField);
 assert.deepEqual(app.sourceCalls().at(-1).args.refs,['quote-own-grass']);
 app.classificationAction('json','capri','capri:GRAS','own',ownField);
 assert.equal(app.sourceCalls().at(-1).descriptor.file,'data/classification_assertions.json');
 assert.equal(app.sourceCalls().at(-1).descriptor.pointer,'/assertions/0');
 app.classificationAction('taxonomy','capri','capri:GRAS','own',ownField);
 assert.equal(app.taxonomyCalls().at(-1).fieldId,ownField);
 app.labelSetting('origins','measure',false);app.labelSetting('origins','direct_parent',false);app.labelSetting('origins','shared_rule');
 const field='classification-assertion:shared-grass';assert.match(app.labelTags('own'),new RegExp('data-class-field="'+field+'"'));
 app.classificationAction('pdf','capri','capri:GRAS','own',field);
 assert.deepEqual(app.sourceCalls().at(-1).args.refs,['quote-shared-grass']);
});
test('Full details preserve nonvisible statements, separate three review stages, and support null classes in any system',async()=>{
 const app=await harness();
 for(const system of ['capri','jrc','jrc_csp','eurostat_animals'])app.labelSetting('systems',system,false);
 const details=app.classificationDetails('own');assert.match(details,/classification-assertion:shared-poultry/);
 for(const label of ['Quellenprüfung','Taxonomische Passung','Menschliche Freigabe','Nicht menschlich freigegeben'])assert.ok(details.includes(label));
 const open=app.classificationDetails('open');assert.match(open,/Nicht abgedeckter Begriff/);assert.match(open,/scheme-jrc_csp unmapped/);
 assert.match(open,/classification-assertion:unmapped-csp:context/);assert.doesNotMatch(open,/data-json-field="[^"]+:animal_context"/);
});
test('Cards identify inherited, alternative and prohibited classes without turning them into positive labels',async()=>{
 const app=await harness();assert.match(app.labelTags('parent'),/marker-parent/);assert.match(app.labelTags('alternative'),/Alternative/);
 assert.doesNotMatch(app.labelTags('banned'),/scheme-eurostat_animals compact/);
 app.labelSetting('contexts','other');assert.match(app.labelTags('banned'),/marker-prohibition/);
 assert.match(app.labelTags('jrc-ban'),/marker-prohibition/);
 app.labelSetting('contexts','land_use');assert.match(app.labelTags('land'),/Nutzcode-Option/);
});
test('Changing the atlas evidence refreshes the displayed context for every classification system',()=>{
 const previous=globalThis.document,handlers=new Map(),nodes=new Map();
 const node=selector=>{
  if(!nodes.has(selector))nodes.set(selector,{addEventListener(){},focus(options){this.focused=options;}});
  return nodes.get(selector);
 };
 const element={setAttribute(){},addEventListener:(type,callback)=>handlers.set(type,callback),querySelector:node};
 globalThis.document={createElement:()=>element,body:{append(){}}};
 try{
  const dialog=new TaxonomyDialog({}),rendered=[];
  dialog.selection=()=>rendered.push({scheme:dialog.scheme,field:dialog.assignmentField});
  dialog.currentTargets=[{fieldId:'own-source'},{fieldId:'common-source'}];
  for(const scheme of ['capri','jrc','jrc_csp','eurostat_animals']){
   dialog.scheme=scheme;dialog.assignmentField='own-source';
   handlers.get('change')({target:{value:'1',matches:selector=>selector==='.taxonomy-evidence'}});
   assert.deepEqual(rendered.at(-1),{scheme,field:'common-source'});
   assert.equal(node('.taxonomy-evidence').focused.preventScroll,true);
  }
  assert.equal(rendered.length,4);
 }finally{if(previous===undefined)delete globalThis.document;else globalThis.document=previous;}
});
