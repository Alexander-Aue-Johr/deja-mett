/** Regression risks: clause joins, aggregate leakage, alternatives and gaps. */
import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareCatalogue,filterMeasures,classificationFacetOptions,classificationCountOptions,classificationEvidence,matchingClassificationEvidence} from '../web/js/model.js';
import {measuresToCSV} from '../web/js/csv-export.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
import {ANIMAL_SCHEME as S,UNMAPPED_ANIMAL,selectedAnimalClasses,normalizeAnimalView,animalReviewFor} from '../web/js/animal-model.js';

const C=code=>'eurostat:animals:'+code;
const ids=rows=>rows.map(m=>m.id).sort();
function fixture(){
 const specifications=[
  ['mixed','A4100','management','permission'],['mixed','A2000','management','prohibition'],
  ['group','A0011','stocking_requirement','obligation'],
  ['specific','A2300G','husbandry','obligation'],
  ['table','A4100','calculation','definition'],['table','A4200','calculation','definition'],
  ['manure',null,'input_origin','definition'],['wild',null,'conservation_target','definition'],
  ['alternative','A4100','management','permission'],['alternative','A4200','management','permission'],
  ['land','A4100','eligible_land_use','eligibility'],
 ];
 const requirements=[],assertions=[],assignments=[];
 for(const [i,[mid,code,role,meaning]] of specifications.entries()){
  const rid='req-'+i,fid='fact-'+i,conditional=mid==='alternative';
  const fact={id:fid,kind:conditional?'quantity':'action',subject:{id:'animal',label:'Belegtes Tier'},modality:meaning==='eligibility'?'condition':meaning,
   operator:conditional?'gte':'required',evidence:{source_refs:['ann-'+i]},...(conditional?{value:10,unit:'head',dimension:'animal_count'}:{})};
  requirements.push({id:rid,text:'Synthetischer Prüfkontext '+mid,source_refs:['ann-'+i],structured:{facts:[fact],rules:[]}});
  assignments.push({requirement_id:rid,measure_ids:[mid],scope:mid==='table'?'common':'direct'});
  assertions.push({id:'animal-'+i,scheme:S,class_id:code?C(code):null,relation:'animal_reference',requirement_id:rid,fact_id:fid,facet_fact_ids:[],source_refs:['ann-'+i],rule_context:[],measure_ids:[mid],status:'proposed',taxonomy_version:'ESTAT:ANIMALS(7.0)',
   animal_context:{mention:code==='A4100'?'Schafe':code==='A4200'?'Ziegen':mid==='wild'?'Wiesenbrüter':mid==='manure'?'Huf- und Klauentiere':'Tiergruppe',role,meaning,scope:mid==='table'?'appendix':mid==='land'?'land_use':'plot',evidence_kind:'explicit_mention',mapping_status:code?'exact':'unmapped',qualification:code?undefined:'Keine vollständig passende Klasse',review_status:'machine_reviewed',source_basis:'pdf_text_and_layout',conditional}});
 }
 const codes=['A0011','A2000','A2300G','A4100','A4200','A6710'];
 const raw={measures:[...new Set(specifications.map(r=>r[0]))].map(id=>({id,title:id,code:id,region:'BY',period_id:'p2023',program:'test',status:'extracted',requirement_ids:assertions.filter(a=>a.measure_ids.includes(id)).map(a=>a.requirement_id),classifications:[]})),requirements,
  documents:[{id:'pdf',page_count:1}],annotations:specifications.map((_,i)=>({id:'ann-'+i,doc:'pdf',page:1,boxes:[[1,1,10,10]],quote:'Synthetischer Test'})),relations:[],
  requirement_applicability:{groups:[],assignments},classification_assertions:{assertions,animal_model_version:'1.0.0'},
  vocabularies:{[S]:codes.map(code=>({id:C(code),code,label:code,labels:{de:code,en:code},taxonomy_version:'ESTAT:ANIMALS(7.0)'}))},
  taxonomies:{schemes:{[S]:{graph:{relations:[{from:C('A2300G'),to:C('A2000'),type:'subclass_of'},{from:C('A4100'),to:C('A0011'),type:'member_of'}]}}}}};
 return {raw,catalogue:prepareCatalogue(raw)};
}

test('Animal and facets must match one assertion, never separate sheep and cattle clauses',()=>{
 const {catalogue:c}=fixture();
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A4100')],classFacets:{[S]:{animalMeaning:['prohibition']}}})),[]);
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A4100'),C('A2000')],classFacets:{[S]:{animalMeaning:['prohibition']}}})),['mixed']);
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A4100')],classFacets:{[S]:{animalMeaning:['permission','prohibition'],animalRole:['management']}}})),['alternative','mixed']);
 const matched=matchingClassificationEvidence(c.byId.get('mixed'),{[S]:[C('A4100')],classFacets:{[S]:{animalMeaning:['permission']}}},S);
 assert.equal(matched.length,1);assert.equal(matched[0].class_id,C('A4100'));assert.equal(matched[0].animalContext.meaning,'permission');
});
test('An assigned group never invents sheep; only real subclass edges expand broad searches',()=>{
 const {catalogue:c}=fixture();
 assert.ok(!ids(filterMeasures(c.measures,{[S]:[C('A4100')]})).includes('group'));
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A2000')]})),['mixed','specific']);
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A2000')],classHierarchy:{[S]:'direct'}})),['mixed']);
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A0011')]})),['group']);
});
test('Practical view includes prohibitions and alternatives and separates land codes, calculation and manure',()=>{
 const {catalogue:c}=fixture();
 assert.deepEqual(ids(filterMeasures(c.measures,{animalView:'husbandry'})),['alternative','group','mixed','specific']);
 assert.deepEqual(ids(filterMeasures(c.measures,{animalView:'other'})),['land','manure','table','wild']);
 assert.equal(filterMeasures(c.measures,{animalView:'all'}).length,c.measures.length);
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[C('A4100')],classFacets:{[S]:{animalConditional:['conditional']}}})),['alternative']);
});
test('Choosing all mentions without a class filters to actual mentions; the initial state is neutral',()=>{
 const {raw}=fixture();raw.measures.push({id:'no-animal',title:'No animal mention',status:'extracted',region:'BY',period_id:'p2023',requirement_ids:[],classifications:[]});
 const c=prepareCatalogue(raw);
 assert.equal(filterMeasures(c.measures,{}).length,c.measures.length);
 assert.equal(filterMeasures(c.measures,{animalView:'all'}).length,c.measures.length-1);
 assert.ok(!ids(filterMeasures(c.measures,{animalView:'all'})).includes('no-animal'));
});
test('Unmapped mentions remain source-addressable and never become made-up CSV codes',()=>{
 const {raw,catalogue:c}=fixture();
 assert.deepEqual(ids(filterMeasures(c.measures,{[S]:[UNMAPPED_ANIMAL]})),['manure','wild']);
 const record=classificationEvidence(c.byId.get('wild'),S)[0],descriptor=createDetailIndex(c).get('wild',record.fieldId);
 assert.equal(descriptor.file,'data/classification_assertions.json');
 assert.equal(valueAtPointer(raw.classification_assertions,descriptor.pointer).animal_context.mention,'Wiesenbrüter');
 assert.deepEqual(descriptor.refs,record.source_refs);
 const context=createDetailIndex(c).get('wild',record.fieldId+':animal_context');
 assert.equal(valueAtPointer(raw.classification_assertions,context.pointer).role,'conservation_target');
 assert.ok(!measuresToCSV([c.byId.get('wild')],c).includes('@unmapped'));
});
test('Counts deduplicate measures and retain all official zero-result classes',()=>{
 const {catalogue:c}=fixture(),options=classificationCountOptions(c.measures,{},S);
 assert.equal(options.find(r=>r.id===C('A4100')).count,4);
 assert.equal(options.find(r=>r.id===C('A6710')).count,0);
 assert.equal(options.find(r=>r.id===C('A6710')).disabled,false);
 const counted=classificationCountOptions(c.measures,{classFacets:{[S]:{animalMeaning:['permission']}}},S);
 assert.equal(counted.find(r=>r.id===C('A4100')).count,2);
});
test('Facet values use a single evidence bundle and existing quantities without changing canonical assertions',()=>{
 const {raw,catalogue:c}=fixture(),before=JSON.stringify(raw.classification_assertions);
 const record=classificationEvidence(c.byId.get('alternative'),S,C('A4100'))[0];
 assert.equal(record._values.get('quantity').size,1);
 assert.ok([...record._values.get('quantity').values()][0].label.includes('10'));
 assert.equal(record.animalContext.conditional,true);
 assert.equal(raw.classification_assertions.assertions.find(a=>a.id===record.id).animal_context.value,undefined);
 const options=classificationFacetOptions(c.measures,{[S]:[C('A4100')]},S);
 assert.ok(options.some(field=>field.key==='contextRole'));
 assert.ok(!options.some(field=>field.key==='animalRole'),'old animal bookmarks are read into the shared facet vocabulary');
 assert.equal(JSON.stringify(raw.classification_assertions),before);
 assert.deepEqual(selectedAnimalClasses(['A4100','A4200','A4100']),['A4100','A4200']);
 assert.equal(normalizeAnimalView('unknown'),'all');
});

test('Review states separate source gaps, unresolved applicability, missing context and canonical review JSON',()=>{
 const {raw}=fixture();
 raw.measures.push({id:'empty',title:'Reviewed source without animal mention',status:'extracted',requirement_ids:[],classifications:[]});
 raw.animal_review={measure_contexts:[
  {status:'reviewed_context',measure_ids:['mixed','group','specific','table','manure','wild','alternative','empty']},
  {status:'reviewed_available_context_only',measure_ids:['land']}
 ],open_contexts:[{id:'open-source-scope',measure_ids:['table'],reason:'The appendix scope needs clarification',source_refs:['ann-4']} ]};
 const c=prepareCatalogue(raw),review=id=>animalReviewFor(c,c.byId.get(id));
 assert.equal(review('mixed').status,'captured');
 assert.equal(review('wild').status,'gap');
 assert.equal(review('table').status,'open');
 assert.equal(review('empty').status,'no_reference');
 assert.equal(review('land').limited,true);
 assert.equal(animalReviewFor(c,{id:'unread'}).status,'not_reviewed');
 const index=createDetailIndex(c),address=index.get('table','animal-review-open:open-source-scope');
 assert.equal(address.file,'data/animal_review.json');
 assert.equal(valueAtPointer(raw.animal_review,address.pointer).id,'open-source-scope');
 assert.deepEqual(address.refs,['ann-4']);
 assert.equal(valueAtPointer(raw.animal_review,index.get('land','animal-review:land').pointer).status,'reviewed_available_context_only');
 assert.equal(index.get('','animal-review').pointer,'');
});
