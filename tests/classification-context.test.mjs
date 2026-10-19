import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue,filterMeasures,classificationEvidence,matchingClassificationEvidence,classificationFacetOptions,classificationCountOptions,normalizeClassificationFacets,classificationCodes} from '../web/js/model.js';
import {selectClassificationLabels,defaultClassificationLabelPreferences,normalizeClassificationLabelPreferences,readClassificationLabelPreferences,saveClassificationLabelPreferences} from '../web/js/classification-labels.js';
import {classificationContextMarkers,classificationEvidenceTooltip,resolveClassificationContext,CONTEXT_FACET_LABELS} from '../web/js/classification-context.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
import {measuresToCSV} from '../web/js/csv-export.js';
import {classificationContextFixture} from './helpers/classification-context-fixture.mjs';
const ids=rows=>rows.map(m=>m.id).sort();
const load=()=>prepareCatalogue(classificationContextFixture());
const labels=(c,id,prefs)=>selectClassificationLabels(classificationEvidence(c.byId.get(id)),prefs);

test('One shared source context distinguishes own measure, direct parent, ancestors and common rules',()=>{
 const c=load();
 assert.equal(labels(c,'own').find(row=>row.scheme==='capri').id,'own-grass');
 assert.equal(labels(c,'parent')[0].context.origin,'direct_parent');
 assert.equal(labels(c,'ancestor').length,0);assert.equal(labels(c,'common').length,0);
 const expanded={...defaultClassificationLabelPreferences(),origins:['ancestor','shared_rule']};
 assert.equal(labels(c,'ancestor',expanded)[0].context.inheritance_path.length,3);
 assert.equal(labels(c,'common',expanded)[0].id,'common-grass');
});
test('A heading without a real parent measure never becomes direct measure inheritance',()=>{
 const assertion={context:{role:'management',meaning:'obligation',scope:'plot'}},requirement={id:'r'};
 const m={id:'m',requirementScopes:new Map([['r',{scope:'parent',label:'Paketgruppe 1000'}]])};
 assert.equal(resolveClassificationContext(assertion,requirement,[],m).origin,'shared_rule');
 m.requirementScopes.set('r',{scope:'parent',parent_measure_id:'base'});
 assert.equal(resolveClassificationContext(assertion,requirement,[],m).origin,'direct_parent');
});
test('A reviewed fact position keeps a payment disjunction out of management alternatives',()=>{
 const occurrence={rule_id:'payment',branch:'then',alternative:true,negated:false};
 const assertion={context:{role:'management',meaning:'obligation',scope:'plot',position:'fact',conditional:false},rule_context:[occurrence]};
 const record=resolveClassificationContext(assertion,{id:'r'},[{id:'f',modality:'obligation'}],{id:'m',requirementScopes:new Map([['r',{scope:'direct'}]])});
 assert.deepEqual(record.positions,['fact']);assert.equal(record.conditional,false);
 assert.ok(!classificationContextMarkers({context:record}).some(marker=>marker.kind==='alternative'));
 assert.equal(assertion.rule_context[0].alternative,true);
});
test('Build-derived ownership supplies inherited contexts without copied canonical measure IDs',()=>{
 const raw=classificationContextFixture(),assertion=raw.classification_assertions.assertions.find(row=>row.id==='inherited-grass');
 assertion.measure_ids=['parent'];
 const c=prepareCatalogue(raw),inherited=classificationEvidence(c.byId.get('own')).find(row=>row.id===assertion.id);
 assert.equal(inherited.context.origin,'direct_parent');
 assert.equal(inherited.context.origin_measure_id,'parent');
 assert.ok(!classificationEvidence(c.byId.get('parent')).some(row=>row.id===assertion.id),'the projection, not a copied or stale measure list, owns this runtime context');
});
test('A class and every selected facet bind to the same statement in all four systems',()=>{
 const c=load();
 assert.deepEqual(ids(filterMeasures(c.measures,{capri:'capri:OPOU',classFacets:{capri:{contextOrigin:['measure']}}})),[]);
 assert.deepEqual(ids(filterMeasures(c.measures,{capri:'capri:OPOU',classFacets:{capri:{contextOrigin:['shared_rule'],contextRole:['input_origin']}}})),['own']);
 for(const scheme of ['capri','jrc','jrc_csp','eurostat_animals']){
  const options=classificationFacetOptions(c.measures,{},scheme);
  assert.ok(options.some(field=>field.key==='contextOrigin'),scheme);
  assert.ok(options.every(field=>!field.key.startsWith('animal')),scheme);
 }
});
test('Context-only searches are effective without selecting a code and do not join unrelated roles',()=>{
 const c=load();
 assert.deepEqual(ids(filterMeasures(c.measures,{classFacets:{capri:{contextOrigin:['shared_rule'],contextRole:['input_origin']}}})),['own']);
 assert.deepEqual(ids(filterMeasures(c.measures,{classFacets:{capri:{contextOrigin:['measure'],contextRole:['input_origin']}}})),[]);
});
test('Nutzcode options and explicit husbandry alternatives retain distinct policy and concrete code',()=>{
 const c=load();assert.equal(labels(c,'land').length,0);
 const land=labels(c,'land',{...defaultClassificationLabelPreferences(),contexts:['land_use']})[0];
 assert.equal(land._values.get('contextLandUseCode').get('422').label,'Nutzcode 422');
 const alternative=labels(c,'alternative')[0];assert.equal(alternative.context.position,'alternative');
 assert.ok(classificationContextMarkers(alternative).some(marker=>marker.label==='Alternative'));
});
test('Conditions, exceptions and formal applicability do not imply actual farm-level applicability',()=>{
 const c=load();
 assert.deepEqual(ids(filterMeasures(c.measures,{classFacets:{capri:{contextOrigin:['shared_rule'],contextPosition:['condition'],contextApplicability:['conditional']}}})),['condition']);
 const exception=classificationEvidence(c.byId.get('exception'))[0];
 assert.ok(classificationContextMarkers(exception).some(marker=>marker.kind==='exception'));
 assert.equal(labels(c,'exception').length,0);
 assert.deepEqual(ids(filterMeasures(c.measures,{capri:'capri:OPOU'})),['own']);
 assert.deepEqual(ids(filterMeasures(c.measures,{capri:'capri:OPOU',classFacets:{capri:{contextApplicability:['not_applicable']}}})),['unused']);
});
test('Taxonomic meaning permits defining JRC bans and forbids an unmarked positive animal-ban label',()=>{
 const c=load();assert.equal(labels(c,'banned').length,0);
 const ban=labels(c,'banned',{...defaultClassificationLabelPreferences(),contexts:['other']})[0];
 assert.ok(classificationContextMarkers(ban).some(marker=>marker.kind==='prohibition'));
 assert.ok(classificationContextMarkers(labels(c,'jrc-ban')[0]).some(marker=>marker.kind==='prohibition'));
});
test('Roughage-eater and statistical group membership never create an unsupported specific sheep class',()=>{
 const c=load();
 assert.ok(!ids(filterMeasures(c.measures,{eurostat_animals:['eurostat:animals:A4100']})).includes('group'));
 assert.deepEqual(classificationCodes(c.byId.get('group'),'eurostat_animals'),['A0011']);
});
test('A qualified aggregate or mixed land use stays visibly qualified at its label',()=>{
 const record={context:{mapping_status:'qualified',qualification:'Nur die Obstbaumkomponente; keine Umwidmung des Unterwuchses.'}};
 assert.ok(classificationContextMarkers(record).some(marker=>marker.label==='Teilbezug'));
 assert.ok(classificationEvidenceTooltip(record).includes('Eingeschränkte Abbildung'));
 assert.ok(classificationEvidenceTooltip(record).includes('keine Umwidmung des Unterwuchses'));
});
test('Repeated sources yield one label with one matching PDF/JSON target; own source wins',()=>{
 const raw=classificationContextFixture(),c=prepareCatalogue(raw),selected=labels(c,'own'),index=createDetailIndex(c);
 assert.equal(selected.filter(row=>row.class_id==='capri:GRAS').length,1);
 const record=selected.find(row=>row.class_id==='capri:GRAS'),descriptor=index.get('own',record.fieldId);
 assert.deepEqual(descriptor.refs,['quote-own-grass']);
 assert.equal(valueAtPointer(raw.classification_assertions,descriptor.pointer).id,'own-grass');
 assert.equal(valueAtPointer(raw.classification_assertions,index.get('own',record.fieldId+':context').pointer).role,'management');
 const shared=labels(c,'own',{...defaultClassificationLabelPreferences(),origins:['shared_rule']})[0];
 assert.equal(index.get('own',shared.fieldId).refs[0],'quote-shared-grass');
});
test('Open candidate codes remain detail-addressable but do not count as established classes or CSV codes',()=>{
 const c=load(),open=c.byId.get('open');assert.equal(labels(c,'open').length,0);
 assert.ok(!ids(filterMeasures(c.measures,{capri:'capri:GRAS'})).includes('open'));
 assert.deepEqual(ids(filterMeasures(c.measures,{capri:'capri:GRAS',classFacets:{capri:{contextMapping:['open']}}})),['open']);
 assert.deepEqual(classificationCodes(open,'capri'),[]);
 assert.equal(classificationCountOptions([open],{},'capri').find(row=>row.id==='capri:GRAS').count,0);
 assert.ok(!measuresToCSV([open],c).includes('GRAS'));
 const nullClass=classificationEvidence(open,'jrc_csp')[0];assert.ok(createDetailIndex(c).get(open.id,nullClass.fieldId+':context'));
});
test('Offered context options count actual same-statement matches, including explicit open and nonapplicable choices',()=>{
 const c=load();
 for(const [scheme,code]of [['capri','capri:GRAS'],['capri','capri:OPOU'],['jrc','jrc:F111'],['eurostat_animals','eurostat:animals:A4100']]){
  const state={[scheme]:code};
  for(const field of classificationFacetOptions(c.measures,state,scheme))for(const choice of field.options){
   const matches=filterMeasures(c.measures,{...state,classFacets:{[scheme]:{[field.key]:[choice.value]}}});
   assert.equal(choice.count,matches.length,scheme+'/'+field.key+'/'+choice.value);
  }
 }
 const open=c.byId.get('open'),fields=classificationFacetOptions([open],{capri:'capri:GRAS'},'capri');
 assert.ok(fields.some(field=>field.key==='contextMapping'&&field.options.some(option=>option.value==='open'&&option.count===1)));
 assert.ok(!fields.some(field=>field.key==='contextOrigin'),'open-only source origins are not offered as an established class match');
});
test('Legacy animal bookmarks normalize into shared context facets without writing duplicate models',()=>{
 const input={eurostat_animals:{animalRole:['husbandry'],animalApplicability:['common'],animalScope:['appendix'],animalMeaning:['permission']}},before=JSON.stringify(input);
 assert.deepEqual(normalizeClassificationFacets(input),{eurostat_animals:{contextRole:['funding_object'],contextOrigin:['shared_rule'],contextScope:['general'],contextMeaning:['permission']}});
 assert.equal(JSON.stringify(input),before);assert.ok(CONTEXT_FACET_LABELS.contextHumanReview);
});
test('Preference persistence validates all choices and tolerates unavailable browser storage',()=>{
 const map=new Map(),storage={getItem:key=>map.get(key),setItem:(key,value)=>map.set(key,value)};
 const prefs={systems:['capri'],origins:['shared_rule'],contexts:['calculation','input_origin']};
 saveClassificationLabelPreferences(prefs,storage);assert.deepEqual(readClassificationLabelPreferences(storage),prefs);
 const hostile={getItem(){throw new Error('blocked');},setItem(){throw new Error('blocked');}};
 assert.deepEqual(readClassificationLabelPreferences(hostile),defaultClassificationLabelPreferences());
 assert.equal(saveClassificationLabelPreferences(prefs,hostile),false);
 assert.deepEqual(normalizeClassificationLabelPreferences({systems:['capri','invalid'],origins:[],contexts:['other','other']}),{systems:['capri'],origins:[],contexts:['other']});
});
