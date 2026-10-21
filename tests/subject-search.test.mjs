/** Controlled concepts and bound exceptions; synthetic data, no PDF-review claim. */
import test from 'node:test';
import assert from 'node:assert/strict';
import * as M from '../web/js/model.js';
import {createFilterHarness} from './helpers/filter-harness.mjs';

const term=(id,label,role,aliases=[])=>({id,label,role,aliases,hidden_aliases:[],parents:[],definition:`Definition für ${label}.`,scope_note:'Nur innerhalb dieser Begriffsrolle.'});
function fixture(){
 const vocabulary={version:'2',topics:[term('fertilisation','Düngung','topic',['Düngungsverwendung'])],
  actions:[term('fertilise','Düngen','action',['Düngung']),term('lime','Kalken','action',['Kalkung']),term('mow','Mähen','action',['Mahd'])],
  objects:[term('grassland','Grünland','object',['Wiese'])],properties:[term('minimum','Mindestwert','property')],
  references:[term('water_edge','Gewässerrand','reference')],
  materials:[term('mineral_fertiliser','Mineraldünger','material'),term('organic_fertiliser','Organischer Dünger','material'),term('solid_manure','Festmist','material',['Stallmist'])],
  methods:[term('strip','Streifenverfahren','method',['Streifen'])],events:[term('mowing','Mahd','event')],bases:[term('eligible_area','Förderfläche','basis')]};
 vocabulary.actions[0].hidden_aliases=['Düngun'];
 const subject=(id,material)=>({id,label:id,normalized:{version:'2',status:'decomposed',mapping_status:'mapped',topic:'fertilisation',action:'fertilise',object:'grassland',material}});
 const main={id:'ban',kind:'action',modality:'prohibition',operator:'prohibited',subject:{id:'fertiliser_group',label:'Mineralischer und organischer Dünger',
  normalized:{version:'2',status:'decomposed',mapping_status:'mapped',topic:'fertilisation',action:'fertilise',object:'grassland'},
  items:[subject('mineral_part','mineral_fertiliser'),subject('organic_part','organic_fertiliser')]},exception_status:'documented',
  exceptions:[{id:'manure_exception',label:'Festmist',concept:{role:'material',id:'solid_manure'},conditional:true,applies_to:['organic_part'],source_refs:['quote']},
   {id:'liming',label:'Kalkung',concept:{role:'action',id:'lime'},conditional:false,applies_to:['mineral_part'],source_refs:['quote']}],
  evidence:{source_refs:['quote'],quote:'Synthetic compound prohibition with bound exceptions.'}};
 const mowing={id:'mowing',kind:'action',modality:'obligation',operator:'required',subject:{id:'mowing',label:'Mahd',normalized:{version:'2',status:'decomposed',mapping_status:'mapped',topic:'fertilisation',action:'mow',object:'grassland'}},evidence:{source_refs:['quote']}};
 const deadline={id:'deadline',kind:'date',modality:'obligation',operator:'gte',unit:'date',value:'06-01',subject:{id:'deadline',label:'Termin',normalized:{version:'2',status:'grouped',mapping_status:'partial',topic:'fertilisation'}},temporal:{event:'mowing'},evidence:{source_refs:['quote']}};
 const rejected={id:'unreviewed',kind:'action',modality:'obligation',operator:'required',subject:{id:'false_liming',label:'Kalkmuster ohne Prüfung',normalized:{version:'2',status:'decomposed',mapping_status:'mapped',topic:'fertilisation',action:'lime'}},evidence:{source_refs:['quote']}};
 const facts=[main,mowing,deadline,rejected];
 const req={id:'req',text:'Synthetic facts with explicit bindings.',source_refs:['quote'],structured:{facts,rules:[]},
  constraints:[{fact_id:'unreviewed',dimension:'action',modality:'obligation',subject_model:rejected.subject.normalized}]};
 const raw={version:'test',measures:[{id:'measure',title:'Belegmaßnahme',code:'M1',status:'extracted',region:'BY',period_id:'p2023',program:'QA',edition:'Testfassung',requirement_ids:['req'],source_documents:['doc'],title_source_refs:['quote'],payments:[],classifications:[]}],requirements:[req],
  documents:[{id:'doc',title:'Testquelle',short_title:'Testquelle',page_count:1,url:'fixture.pdf'}],annotations:[{id:'quote',doc:'doc',page:1,boxes:[[1,1,10,10]],quote:'Synthetic source.'}],relations:[],
  regions:[{id:'BY',name:'Bayern'}],periods:[{id:'p2023',label:'2023–2027'}],vocabularies:{subject_model:vocabulary,filter_vocabulary:{},jrc:[{id:'jrc:F14',code:'F14',label:'Düngeverzicht'}]},
  taxonomies:{schemes:{}},requirement_applicability:{groups:[],assignments:[{requirement_id:'req',measure_ids:['measure'],scope:'direct'}]},
  classification_assertions:{assertions:[{id:'claim',scheme:'jrc',class_id:'jrc:F14',fact_id:'ban',requirement_id:'req',measure_ids:['measure'],source_refs:['quote'],status:'proposed',relation:'practice_reference',rule_context:[],
   context:{role:'management',meaning:'prohibition',scope:'plot',mapping_status:'exact',evidence_kind:'explicit_mention',review:{source:'pdf_text',taxonomy:'machine_reviewed',human:'not_reviewed'}}}]},
  fact_search_index:{version:'1',facts:facts.map(fact=>({requirement_id:'req',fact_id:fact.id,indexable:fact.id!=='unreviewed',reason_code:fact.id==='unreviewed'?'unreviewed_pattern':'indexable',reason:fact.id==='unreviewed'?'Erfassungsmuster noch nicht geprüft.':'Faktgebundener Beleg.',mapping_status:fact.subject.normalized.mapping_status,rule_positions:fact.id==='mowing'?[{branch:'body',alternative:true}]:[],related_fact_ids:[],events:fact.id==='deadline'?['mowing']:[],bases:[]})),
   exceptions:main.exceptions.map(exception=>({...exception,requirement_id:'req',fact_id:'ban',origin:'inline'})),links:[{requirement_id:'req',source_fact_id:'deadline',target_fact_id:'mowing',relation:'time_constrains_action'}],
   coverage:{facts:4,indexable:3,excluded:1,mapped:3,partial:1,unresolved:0,requirements_with_facts:1,requirements_without_facts:0,by_topic:[{id:'fertilisation',label:'Düngung',facts:4,indexable:3,excluded:1,mapped:3,partial:1,unresolved:0}]}}};
 return raw;
}
const query=(catalogue,rule)=>M.filterMeasures(catalogue.measures,{rules:[rule]}).map(m=>m.id);
const classification=(catalogue,facets)=>M.filterMeasures(catalogue.measures,{jrc:'jrc:F14',classFacets:{jrc:facets}}).map(m=>m.id);

test('Aliases resolve to exact IDs within their role, preserving originals and spelling variants',()=>{
 const raw=fixture(),catalogue=M.prepareCatalogue(raw),before=JSON.stringify(raw.requirements);
 assert.equal(M.normalizeRule({action:'Düngung'}).action,'fertilise');
 assert.equal(M.normalizeRule({action:'Düngun'}).action,'fertilise');
 assert.equal(M.normalizeRule({material:'Stallmist'}).material,'solid_manure');
 assert.equal(M.normalizeRule({event:'Mahd'}).event,'mowing');
 assert.equal(M.normalizeRule({action:'Mahd'}).action,'mow');
 assert.equal(M.normalizeRule({material:'Kalkung'}).material,'Kalkung','An action alias is not a material ID');
 assert.ok(M.searchSubjectConcepts('Mahd').some(row=>row.field==='action'&&row.value==='mow'));
 assert.ok(M.searchSubjectConcepts('Mahd').some(row=>row.field==='event'&&row.value==='mowing'));
 assert.deepEqual(query(catalogue,{modality:'prohibition',action:'Düngung'}),['measure']);
 assert.equal(JSON.stringify(raw.requirements),before);
});

test('Authoritative eligibility excludes unreviewed patterns and their compatibility facets, while keeping details',()=>{
 const raw=fixture();raw.classification_assertions.assertions.push({...raw.classification_assertions.assertions[0],id:'bad-claim',fact_id:'unreviewed'});
 const catalogue=M.prepareCatalogue(raw);
 assert.deepEqual(query(catalogue,{modality:'obligation',action:'lime'}),[]);
 assert.ok(catalogue.requirements[0].structured.facts.some(f=>f.id==='unreviewed'));
 assert.equal(M.factSearchStatus('req','unreviewed').indexable,false);
 const bad=M.classificationEvidence(catalogue.measures[0]).find(row=>row.id==='bad-claim');
 assert.ok(bad,'The original classification evidence remains accessible');
 assert.ok(!bad.facets.some(row=>row.key==='action'));
 assert.deepEqual(classification(catalogue,{action:['action:lime']}),[]);
});

test('A reviewed source assertion without an atomic fact retains its explicitly bound terms',()=>{
 const raw=fixture();raw.classification_assertions.assertions.push({...raw.classification_assertions.assertions[0],id:'heading-claim',fact_id:undefined,
  facet_terms:{species:[{id:'species:donkey',label:'Esel'}]}});
 const catalogue=M.prepareCatalogue(raw);
 assert.deepEqual(classification(catalogue,{species:['species:donkey']}),['measure']);
 assert.deepEqual(query(catalogue,{animal:'donkey',modality:'obligation'}),[],'The heading does not invent an atomic husbandry obligation');
});

test('Exception roles stay separate from the prohibited activity and do not inherit its material',()=>{
 const catalogue=M.prepareCatalogue(fixture());
 assert.deepEqual(query(catalogue,{modality:'exception',material:'solid_manure'}),['measure']);
 assert.deepEqual(query(catalogue,{modality:'exception',action:'lime'}),['measure']);
 assert.deepEqual(query(catalogue,{modality:'prohibition',material:'solid_manure'}),[]);
 assert.deepEqual(query(catalogue,{modality:'exception',material:'mineral_fertiliser'}),[]);
 assert.deepEqual(query(catalogue,{modality:'exception',material:'solid_manure',action:'fertilise'}),[]);
 assert.deepEqual(query(catalogue,{modality:'prohibition',action:'lime'}),[]);
});

test('Classification material and exception must concern the same compound member; aliases stay local',()=>{
 const catalogue=M.prepareCatalogue(fixture()),solid='exception:material:solid_manure';
 assert.deepEqual(classification(catalogue,{material:['material:organic_fertiliser'],exception:[solid]}),['measure']);
 assert.deepEqual(classification(catalogue,{material:['material:mineral_fertiliser'],exception:[solid]}),[]);
 assert.deepEqual(classification(catalogue,{material:['material:mineral_fertiliser'],exception:['exception:lime']}),['measure']);
 assert.deepEqual(classification(catalogue,{material:['material:organic_fertiliser'],exception:['exception:documented:liming']}),[]);
 assert.deepEqual(classification(catalogue,{material:['material:mineral_part'],exception:['exception:documented:liming']}),['measure']);
 const options=M.classificationFacetOptions(catalogue.measures,{jrc:'jrc:F14',classFacets:{jrc:{material:['material:mineral_fertiliser']}}},'jrc').find(row=>row.key==='exception')?.options||[];
 assert.ok(options.some(row=>row.value==='exception:lime'));
 assert.ok(!options.some(row=>row.value===solid&&row.count>0));
 const incompatible=M.classificationFacetOptions(catalogue.measures,{jrc:'jrc:F14',classFacets:{jrc:{material:['material:mineral_fertiliser'],exception:[solid]}}},'jrc').find(row=>row.key==='exception').options.find(row=>row.value===solid);
 assert.equal(incompatible.count,0);assert.equal(incompatible.unavailable,true,'Saved incompatible selections remain removable with truthful zero counts');
});

test('Only explicit time-to-action links allow a joint action/date query, with both scopes applied',()=>{
 const raw=fixture();raw.requirements[0].structured.facts[2].subject.normalized.topic='other';
 const catalogue=M.prepareCatalogue(raw);
 const rule={dimension:'date',unit:'date',topic:'fertilisation',action:'mow',event:'mowing',position:'alternative',value:'2026-06-15'};
 assert.deepEqual(query(catalogue,rule),['measure']);
 assert.deepEqual(query(catalogue,{...rule,action:'fertilise'}),[]);
 const missing=fixture();missing.fact_search_index.links=[];
 assert.deepEqual(query(M.prepareCatalogue(missing),rule),[],'An unbound sibling action cannot constrain the date');
 const notAction=fixture();notAction.fact_search_index.links[0].relation='time_constrains_fact';
 assert.deepEqual(query(M.prepareCatalogue(notAction),rule),[],'A quantity/time link is not an action');
 const scoped=fixture();scoped.requirements[0].structured.facts[1].applies_to={excluded_measure_ids:['measure']};
 assert.deepEqual(query(M.prepareCatalogue(scoped),rule),[],'The target fact scope is checked too');
});

test('Old catalogues remain readable without the generated index; current exceptions use one canonical field',()=>{
 const raw=fixture();delete raw.fact_search_index;
 raw.requirements[0].structured.facts=[raw.requirements[0].structured.facts[0]];raw.requirements[0].constraints=[];
 const catalogue=M.prepareCatalogue(raw);
 assert.deepEqual(query(catalogue,{modality:'exception',material:'solid_manure'}),['measure']);
 assert.deepEqual(classification(catalogue,{exception:['exception:documented:liming']}),['measure']);
 const parts=M.normalizedSubjectParts(raw.requirements[0].structured.facts[0]);
 assert.equal(parts.filter(row=>row.label==='Ausnahme · Tätigkeit'&&row.id==='lime').length,1);
});

test('Rule exceptions obey their own fact eligibility and measure scope in both query views',()=>{
 const raw=fixture(),ban=raw.requirements[0].structured.facts[0],exception=raw.requirements[0].structured.facts[1];
 ban.exceptions=[];ban.exception_status='reviewed_none';
 exception.subject.normalized.action='lime';exception.modality='exception';exception.applies_to={excluded_measure_ids:['measure']};
 raw.fact_search_index.exceptions=[{requirement_id:'req',fact_id:'ban',id:'bound-exception',exception_fact_id:exception.id,origin:'rule',concept:{role:'action',id:'lime'},applies_to:['mineral_part'],conditional:true,source_refs:['quote']}];
 let catalogue=M.prepareCatalogue(raw);
 assert.deepEqual(query(catalogue,{modality:'exception',action:'lime'}),[]);
 assert.deepEqual(classification(catalogue,{exception:['exception:lime']}),[]);
 assert.deepEqual(classification(catalogue,{exception:['exception:reviewed_none']}),[],'An indexed rule exception precludes an absence claim');
 delete exception.applies_to;raw.fact_search_index.facts.find(row=>row.fact_id===exception.id).indexable=false;
 catalogue=M.prepareCatalogue(structuredClone(raw));
 assert.deepEqual(query(catalogue,{modality:'exception',action:'lime'}),[]);
 assert.deepEqual(classification(catalogue,{exception:['exception:lime']}),[]);
});

test('UI concept lookup does not change results; choosing a synonym stores the canonical role ID in the URL',async()=>{
 const harness=await createFilterHarness({catalogue:fixture()});
 harness.click('action','add-rule');
 const before=harness.ids(),hash=harness.hash(),labels=harness.labelPreferences();
 const choices=harness.searchConcept('Stallmist');
 assert.match(choices,/data-rule-concept="material"/);
 assert.match(choices,/data-concept-id="solid_manure"/);
 assert.deepEqual(harness.ids(),before);assert.equal(harness.hash(),hash);
 harness.chooseConcept('material','solid_manure');
 assert.equal(harness.state().rules[0].material,'solid_manure');
 assert.deepEqual(harness.labelPreferences(),labels);
 const decoded=harness.readFilters(harness.hash().split('?')[1]);assert.equal(decoded.rules[0].material,'solid_manure');
 assert.match(harness.panel(),/data-rule="mapping"/);assert.match(harness.panel(),/Definitionen &amp; Abfrageabdeckung/);
 harness.setRoute('about','section=concepts');
 assert.match(harness.html(),/Kontrollierte Bezüge &amp; Abfrageabdeckung|Kontrollierte Bezüge & Abfrageabdeckung/);
 assert.match(harness.html(),/vorerst nicht im Faktenfilter/);
 assert.match(harness.html(),/data-concept-glossary-query/);
});
