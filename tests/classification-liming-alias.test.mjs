/** One evidenced liming exception, with statement-local bookmark compatibility. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as M from '../web/js/model.js';

const raw=JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json',import.meta.url),'utf8'));
const catalogue=M.prepareCatalogue({...raw,classification_filter_policy:undefined});
const k51=catalogue.byId.get('by-2023-k51');
const values=record=>record.facets.find(field=>field.key==='exception')?.values||[];
const options=(measures,state)=>M.classificationFacetOptions(measures,state,'jrc').find(field=>field.key==='exception')?.options||[];
const state=value=>({jrc:'jrc:F14',classFacets:{jrc:{exception:[value]}}});

function ban(id,{normalized=true,documented=true,exceptionId='liming',qualifier='',conditional=false}={}){
  return {id,kind:'action',modality:'prohibition',operator:'prohibited',
    subject:{id,label:'Düngen',normalized:{topic:'fertilisation',action:'fertilise',object:'grass_strip',
      ...(normalized?{exceptions:[{action:'lime'}]}:{})}},
    ...(documented?{exception_status:'documented',exceptions:[{id:exceptionId,label:'Kalkung',qualifier,conditional}]}:{}),
    evidence:{source_refs:['fixture-source'],quote:'Synthetic exception fixture; not a source review.'}};
}

function fixture(entries){
  const requirements=[],measures=[],assertions=[],assignments=[];
  for(const entry of entries){
    const rid='req-'+entry.id;
    requirements.push({id:rid,text:'Synthetic statement-bound exceptions.',source_refs:['fixture-source'],
      structured:{facts:entry.facts,rules:[]}});
    measures.push({id:entry.id,title:entry.id,code:entry.id,region:'BY',period_id:'p2023',program:'QA',
      status:'extracted',payments:[],requirement_ids:[rid]});
    assignments.push({requirement_id:rid,measure_ids:[entry.id],scope:'direct'});
    for(const source of entry.assertions)assertions.push({id:source.id,scheme:'jrc',class_id:'jrc:F14',
      relation:'practice_reference',status:'proposed',measure_ids:[entry.id],requirement_id:rid,
      fact_id:source.fact_id,facet_fact_ids:source.facet_fact_ids||[],source_refs:['fixture-source'],rule_context:[],
      context:{role:'management',meaning:'prohibition',scope:'plot',mapping_status:'exact',evidence_kind:'explicit_mention',
        review:{source:'pdf_text',taxonomy:'machine_reviewed',human:'not_reviewed'}}});
  }
  // These cases deliberately exercise V1 bookmark compatibility. Their facts
  // replace the catalogue, so the current build's index cannot describe them.
  return M.prepareCatalogue({...raw,classification_filter_policy:undefined,classification_context_index:undefined,fact_search_index:undefined,
    measures,requirements,relations:[],requirement_applicability:{groups:[],assignments},
    classification_assertions:{schema_version:'2.0.0',assertions},
    documents:[{id:'fixture-doc',title:'Synthetic fixture'}],
    annotations:[{id:'fixture-source',doc:'fixture-doc',page:1,boxes:[[0,0,1,1]]}]});
}

test('K51 exposes one liming value and keeps its documented metadata on the actual prohibition',()=>{
  const record=M.classificationEvidence(k51,'jrc','jrc:F14').find(row=>row.fact_id==='fact-a9ec311d40e371f2');
  assert.ok(record);
  assert.deepEqual(values(record),[{value:'exception:lime',label:'Kalken'}]);
  assert.ok(record._origins.get('exception\0exception:lime').some(origin=>
    origin.reviewed===true&&origin.kind==='documented_exception'&&origin.conditional===false));
  assert.equal(record.context.meaning,'prohibition');
  assert.deepEqual(record.source_refs,['a-2cf7159895daa33c']);
  const source=raw.annotations.find(row=>row.id==='a-2cf7159895daa33c');
  assert.equal(source.doc,'doc-01');assert.equal(source.page,70);
  assert.equal(options([k51],{jrc:'jrc:F14'}).length,1);
});

test('Both old documented liming tokens still find K51 and remain one removable selected option',()=>{
  for(const token of ['exception:documented:lime','exception:documented:liming']){
    const selected=state(token),before=JSON.stringify(selected);
    const matches=M.matchingClassificationEvidence(k51,selected,'jrc');
    assert.deepEqual(matches.map(row=>row.fact_id),['fact-a9ec311d40e371f2']);
    const offered=options([k51],selected);
    assert.deepEqual(offered.map(row=>[row.value,row.label,row.count,row.selected,row.unavailable]),
      [[token,'Kalken',1,true,false]]);
    assert.deepEqual(M.filterMeasures([k51],selected).map(row=>row.id),[k51.id]);
    assert.equal(JSON.stringify(selected),before,'Reading an old URL does not rewrite its state');
  }
  const sowing={jrc:'jrc:L21X',classFacets:{jrc:{exception:['exception:documented:liming']}}};
  assert.deepEqual(M.matchingClassificationEvidence(k51,sowing,'jrc'),[]);
});

test('Several saved names for the same K51 exception form one removable option without rewriting URL state',()=>{
  const groups=[
    ['exception:lime','exception:documented:liming'],
    ['exception:documented:lime','exception:lime'],
    ['exception:documented:liming','exception:documented:lime'],
    ['exception:documented:lime','exception:lime','exception:documented:liming'],
  ];
  for(const selectedValues of groups){
    const selected={jrc:'jrc:F14',classFacets:{jrc:{exception:selectedValues}}};
    const before=JSON.stringify(selected),offered=options([k51],selected);
    assert.equal(offered.length,1);
    assert.equal(offered[0].value,selectedValues.includes('exception:lime')?'exception:lime':selectedValues[0]);
    assert.deepEqual(offered[0].selectedValues,selectedValues,
      'The checkbox receives exactly the selected legacy values it must remove');
    assert.equal(offered[0].count,1);assert.equal(offered[0].selected,true);assert.equal(offered[0].unavailable,false);
    assert.deepEqual(M.matchingClassificationEvidence(k51,selected,'jrc').map(row=>row.fact_id),['fact-a9ec311d40e371f2']);
    assert.equal(JSON.stringify(selected),before,'Rendering and counting do not mutate the stored filter');
    const restored=JSON.parse(before);
    assert.deepEqual(options([k51],restored),offered,'Reloading the original URL reconstructs the same grouped option');
  }
});

test('Selected names with different factual coverage keep separate options and truthful overlap counts',()=>{
  const c=fixture([
    {id:'paired',facts:[ban('both')],assertions:[{id:'paired-claim',fact_id:'both'}]},
    {id:'normalized-only',facts:[ban('one',{documented:false})],assertions:[{id:'one-claim',fact_id:'one'}]},
    {id:'documented-only',facts:[ban('documented',{normalized:false})],assertions:[{id:'documented-claim',fact_id:'documented'}]},
  ]);
  for(const [selectedValues,expected] of [
    [['exception:lime','exception:documented:lime'],[['exception:lime',2],['exception:documented:lime',1]]],
    [['exception:documented:lime','exception:documented:liming'],[['exception:documented:lime',1],['exception:documented:liming',2]]],
  ]){
    const selected={jrc:'jrc:F14',classFacets:{jrc:{exception:selectedValues}}};
    const offered=options(c.measures,selected).filter(row=>row.selected);
    assert.equal(offered.length,2,'Distinct bindings are not merged merely because their labels both say Kalken');
    assert.deepEqual(new Map(offered.map(row=>[row.value,row.count])),new Map(expected));
    assert.ok(offered.every(row=>row.selectedValues===undefined&&row.unavailable===false));
  }
});

test('An alias is local to the fact that has both representations, with truthful option counts',()=>{
  const c=fixture([
    {id:'paired',facts:[ban('both')],assertions:[{id:'paired-claim',fact_id:'both'}]},
    {id:'normalized-only',facts:[ban('one',{documented:false})],assertions:[{id:'one-claim',fact_id:'one'}]},
  ]);
  assert.equal(M.filterMeasures(c.measures,state('exception:lime')).length,2);
  for(const token of ['exception:documented:lime','exception:documented:liming']){
    assert.deepEqual(M.filterMeasures(c.measures,state(token)).map(row=>row.id),['paired']);
    const offered=options(c.measures,state(token));
    assert.deepEqual(offered.map(row=>[row.value,row.count]),[[token,1]]);
  }
});

test('An explicitly bound fact can supply the same exception without losing its conditional metadata',()=>{
  const c=fixture([{id:'bound',facts:[ban('main',{normalized:false,documented:false}),
    ban('companion',{exceptionId:'lime',conditional:true})],
    assertions:[{id:'bound-claim',fact_id:'main',facet_fact_ids:['companion']}]}]);
  const record=M.classificationEvidence(c.byId.get('bound'))[0];
  assert.deepEqual(values(record),[{value:'exception:lime',label:'Kalken'}]);
  assert.ok(record._origins.get('exception\0exception:lime').some(origin=>
    origin.reviewed===true&&origin.conditional===true&&origin.kind==='documented_exception'));
  assert.equal(M.filterMeasures(c.measures,state('exception:documented:liming')).length,1);
  assert.equal(record.context.meaning,'prohibition');
  assert.equal(M.filterMeasures(c.measures,{...state('exception:lime'),
    classFacets:{jrc:{exception:['exception:lime'],contextMeaning:['permission']}}}).length,0,
  'An exception to a ban is not itself an affirmative permission');
  assert.ok(!(record.facets.find(field=>field.key==='action')?.values||[]).some(item=>item.value==='action:lime'));
});

test('Unbound neighbouring facts cannot supply documentation or aliases to an atomic statement',()=>{
  const c=fixture([{id:'neighbours',facts:[ban('normalized',{documented:false}),ban('documented',{normalized:false})],
    assertions:[{id:'normalized-claim',fact_id:'normalized'},{id:'documented-claim',fact_id:'documented'}]}]);
  const records=M.classificationEvidence(c.byId.get('neighbours'));
  const normalized=records.find(row=>row.id==='normalized-claim');
  assert.deepEqual(values(normalized).map(row=>row.value),['exception:lime']);
  assert.ok(!normalized._origins.get('exception\0exception:lime')?.some(origin=>origin.kind==='documented_exception'));
  assert.deepEqual(M.matchingClassificationEvidence(c.byId.get('neighbours'),state('exception:documented:liming'),'jrc')
    .map(row=>row.id),['documented-claim']);
  assert.deepEqual(M.matchingClassificationEvidence(c.byId.get('neighbours'),state('exception:documented:lime'),'jrc'),[]);
});

test('Even an explicit bundle does not equate normalisation on one fact with documentation on another',()=>{
  const c=fixture([{id:'separate',facts:[ban('normalized',{documented:false}),ban('documented',{normalized:false})],
    assertions:[{id:'separate-claim',fact_id:'normalized',facet_fact_ids:['documented']}]}]);
  const record=M.classificationEvidence(c.byId.get('separate'))[0];
  assert.deepEqual(new Set(values(record).map(row=>row.value)),new Set(['exception:lime','exception:documented:liming']));
  assert.equal(record._valueAliases.size,0);
});

test('Qualified or differently identified documented exceptions are never merged by label similarity',()=>{
  for(const extra of [{qualifier:'nach Zustimmung',conditional:true},{exceptionId:'calcium'}]){
    const c=fixture([{id:'distinct',facts:[ban('different',extra)],assertions:[{id:'distinct-claim',fact_id:'different'}]}]);
    const record=M.classificationEvidence(c.byId.get('distinct'))[0];
    assert.equal(values(record).length,2);
    assert.equal(record._valueAliases.size,0);
    if(extra.qualifier)assert.ok(values(record).some(row=>row.label==='Kalkung nach Zustimmung'));
  }
});
