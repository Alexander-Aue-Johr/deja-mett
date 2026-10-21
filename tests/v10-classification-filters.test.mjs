/** V10 contracts: real catalogue + explicitly synthetic evidence bundles. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as M from '../web/js/model.js';

const read=path=>JSON.parse(fs.readFileSync(new URL('../'+path,import.meta.url),'utf8'));
const raw=read('web/data/catalog.json');
for(const key of ['requirements','vocabularies','classification_assertions','classification_filter_policy'])raw[key]=read('data/'+key+'.json');
raw.measures=fs.readdirSync(new URL('../data/measures/',import.meta.url)).filter(name=>name.endsWith('.json')).map(name=>read('data/measures/'+name));
const catalogue=M.prepareCatalogue(raw),live=catalogue.measures.filter(m=>!['placeholder','external'].includes(m.status));
const ids=rows=>rows.map(row=>row.id).sort();
const group=(rows,state,scheme,key)=>M.classificationFacetOptions(rows,state,scheme).find(row=>row.key===key);
const plain=value=>JSON.parse(JSON.stringify(value));

function fixture(entries){
  const requirements=[],measures=[],assertions=[];
  for(const [i,input]of entries.entries()){
    const id=input.id||'fixture-'+i,req='req-'+id;
    const facts=input.facts||[];
    requirements.push({id:req,text:'Synthetic fixture, not source data.',source_refs:['qa-source'],constraints:[],structured:{facts,rules:[]}});
    measures.push({id,title:id,code:id,region:input.region||'BY',period_id:'p2023',program:'QA',status:'extracted',payments:[],
      requirement_ids:[req],classifications:(input.codes||[]).map(([scheme,code])=>({scheme,class_ids:[code],status:'proposed',source_refs:['qa-source']}))});
    for(const [ai,source]of (input.assertions||[]).entries())assertions.push({id:id+'-assertion-'+ai,scheme:source.scheme||'jrc',class_id:source.class_id||'jrc:G2X',relation:'practice_reference',
      measure_ids:[id],requirement_id:req,fact_id:source.fact_id,facet_fact_ids:source.facet_fact_ids||[],facet_terms:source.facet_terms||{},rule_context:[],status:'proposed',source_refs:['qa-source']});
  }
  return M.prepareCatalogue({...raw,measures,requirements,requirement_applicability:undefined,fact_search_index:undefined,classification_assertions:{schema_version:'1.0.0',assertions},
    annotations:[{id:'qa-source',doc:'qa-doc',page:1,boxes:[[0,0,1,1]]}],documents:[{id:'qa-doc'}],relations:[]});
}
const fact=(id,extra={})=>({id,kind:'action',subject:{id,label:id},operator:'required',modality:'obligation',evidence:{source_refs:['qa-source'],quote:id},...extra});

test('Facet normalization reads old scalar URLs and new checkbox arrays without accepting objects or arbitrary fields',()=>{
  assert.deepEqual(M.normalizeClassificationFacets({jrc:{action:'mow',material:['a','b','a','','  c  '],object:{bad:true},unknown:'x'},jrc_csp:{species:['horse','camelid']}}),
    {jrc:{action:['mow'],material:['a','b','c']},jrc_csp:{species:['horse','camelid']}});
  assert.deepEqual(M.normalizeClassificationHierarchy({jrc:'direct',capri:'direct'}),{jrc:'direct'});
  assert.deepEqual(M.normalizeClassificationHierarchy({jrc:'anything'}),{jrc:'descendants'});
});

test('JRC branches traverse verified parent edges and a direct switch never relabels the original assignment',()=>{
  const c=fixture([
    {id:'herbicides',codes:[['jrc','jrc:P211']]},{id:'all-pesticides',codes:[['jrc','jrc:P21X']]},
    {id:'minerals',codes:[['jrc','jrc:F112']]},{id:'all-fertilisers',codes:[['jrc','jrc:F11X']]},
    {id:'pond',codes:[['jrc','jrc:L132']]},{id:'flowers',codes:[['jrc','jrc:L211']]},
    {id:'unknown-prefix',codes:[['jrc','jrc:P211-fake']]},
  ]);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{jrc:'jrc:P21X'})),['all-pesticides','herbicides']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{jrc:'P21X',classHierarchy:{jrc:'direct'}})),['all-pesticides']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{jrc:'jrc:F11X'})),['all-fertilisers','minerals']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{jrc:'jrc:F11X',classHierarchy:{jrc:'direct'}})),['all-fertilisers']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{jrc:'jrc:L1X'})),['pond']);
  assert.deepEqual(c.byId.get('minerals').classifications[0].class_ids,['jrc:F112']);
  const toggle=M.classificationHierarchyOptions(c.measures,{jrc:'jrc:P21X'},'jrc');
  assert.equal(toggle.mode,'descendants');assert.deepEqual(toggle.options.map(o=>[o.value,o.count]),[['descendants',2],['direct',1]]);
  assert.equal(M.classificationHierarchyOptions(c.measures,{jrc:'jrc:P211'},'jrc'),null);
});

test('CAPRI aggregate codes are not inferred from specific codes',()=>{
  const c=fixture([{id:'specific',codes:[['capri','capri:regio_row:SHEP']]},{id:'aggregate',codes:[['capri','capri:regio_row:ANIT']]}]);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{capri:'capri:regio_row:ANIT'})),['aggregate']);
});

test('The JRC dropdown lists full published codes in hierarchy order',()=>{
  const defs=M.classificationDefinitionOptions(live,'jrc'),find=id=>defs.find(row=>row.id===id);
  assert.equal(defs.length,raw.vocabularies.jrc.length);
  assert.ok(defs.indexOf(find('jrc:P21X'))<defs.indexOf(find('jrc:P211')));
  assert.equal(find('jrc:P211').parent_id,'jrc:P21X');assert.equal(find('jrc:P211').depth,find('jrc:P21X').depth+1);
  assert.equal(find('jrc:G221').parent_id,'jrc:G22X');assert.equal(find('jrc:G221').official_parent_id,'jrc:G22X');
  assert.ok(find('jrc:G22X')); // V10.4 includes the complete published vocabulary.
});

test('All catalogue category policies exist, hierarchy edges are acyclic and tier-correct',()=>{
  const p=raw.classification_filter_policy;
  assert.equal(p.minimum_category_results,11);
  const definitions=M.CLASSIFICATION_SCHEMES.filter(s=>s.id!=='eurostat_animals').flatMap(s=>raw.vocabularies[s.id].map(d=>s.id+'|'+d.id));
  assert.deepEqual(p.categories.map(r=>r.scheme+'|'+r.class_id).sort(),definitions.sort());
  assert.equal(p.animal.policy,'statement_bound_facets');
  assert.deepEqual(p.animal.descendants_relation_types,['subclass_of']);
  assert.equal(p.animal.counts,'unique_measure_ids');
  const nodes=new Map(p.hierarchy.jrc.nodes.map(n=>[n.id,n]));
  for(const node of nodes.values()){
    const seen=new Set([node.id]);let parent=node.parent;
    if(parent)assert.equal(nodes.get(parent).tier,node.tier-1);
    while(parent){assert.ok(nodes.has(parent));assert.ok(!seen.has(parent));seen.add(parent);parent=nodes.get(parent).parent;}
  }
});

test('Reviewed equids and open fish or camelid candidates keep separate, statement-bound OANI filters',()=>{
  const base={jrc_csp:'jrc-csp:OANI'};
  const established=ids(M.filterMeasures(live,base));
  assert.ok(established.includes('by-2023-g31'),'The official CSP v3 equid examples now support the explicit horse/donkey alternative');
  assert.ok(!established.includes('by-2023-k76'),'The new fish-stock source does not settle the separate CSP fish boundary');
  const open=group(live,base,'jrc_csp','contextMapping');
  for(const value of ['qualified','open'])assert.ok(open?.options.some(option=>option.value===value&&option.count>0));
  const state={...base,classFacets:{jrc_csp:{contextMapping:['open']}}},groups=M.classificationFacetOptions(live,state,'jrc_csp');
  assert.deepEqual(groups.filter(g=>!M.CONTEXT_FACET_LABELS[g.key]).map(g=>g.key),['species','action']);
  const species=groups.find(g=>g.key==='species').options;
  const fish=species.find(o=>o.value==='species:fish'),camel=species.find(o=>o.value==='species:camelid');
  assert.ok(fish&&camel);
  assert.ok(!species.some(o=>['species:horse','species:donkey'].includes(o.value)),'Resolved equids cannot borrow the remaining open status of a sibling animal group');
  const query=values=>M.filterMeasures(live,{...state,classFacets:{jrc_csp:{contextMapping:['open'],species:values}}});
  assert.deepEqual(ids(query([fish.value,camel.value])),[...new Set([...ids(query(fish.value)),...ids(query(camel.value))])].sort());
  assert.deepEqual(ids(query(fish.value)),ids(query([fish.value])));
  assert.deepEqual(ids(query('species:horse')),[]);
  assert.deepEqual(ids(M.filterMeasures(live,{...base,classFacets:{jrc_csp:{contextMapping:['qualified'],species:['species:camelid']}}})),[],
    'A qualified equid statement on G31/D31/Q19 cannot qualify the separate camelid statement');
});

test('Checkboxes OR within a field but AND across fields require the same evidence bundle',()=>{
  const c=fixture(Array.from({length:11},(_,i)=>({id:'bundle-'+i,
    facts:[fact('horse-'+i),fact('camel-'+i)],assertions:[
      {scheme:'jrc_csp',class_id:'jrc-csp:OANI',fact_id:'horse-'+i,facet_terms:{species:[{id:'horse',label:'Pferde'}],action:[{id:'graze',label:'Beweiden'}]}},
      {scheme:'jrc_csp',class_id:'jrc-csp:OANI',fact_id:'camel-'+i,facet_terms:{species:[{id:'camel',label:'Kamelartige'}],action:[{id:'house',label:'Halten'}]}},
    ]})));
  const state={jrc_csp:'jrc-csp:OANI',classFacets:{jrc_csp:{species:['horse'],action:['house']}}};
  assert.equal(M.filterMeasures(c.measures,state).length,0);
  assert.equal(M.filterMeasures(c.measures,{...state,classFacets:{jrc_csp:{species:['horse','camel'],action:['house']}}}).length,11);
  const options=group(c.measures,{...state,classFacets:{jrc_csp:{species:['horse','camel']}}},'jrc_csp','species').options;
  assert.deepEqual(options.map(o=>[o.value,o.count]),[['camel',11],['horse',11]]);
});

test('At most ten category results suppress new subfilters but keep active saved selections removable',()=>{
  const c=fixture(Array.from({length:10},(_,i)=>({id:'small-'+i,facts:[fact('f-'+i)],assertions:[{scheme:'jrc_csp',class_id:'jrc-csp:OANI',fact_id:'f-'+i,facet_terms:{species:[{id:i%2?'horse':'camel',label:i%2?'Pferde':'Kamelartige'}]}}]})));
  assert.deepEqual(M.classificationFacetOptions(c.measures,{jrc_csp:'jrc-csp:OANI'},'jrc_csp'),[]);
  const saved=group(c.measures,{jrc_csp:'jrc-csp:OANI',classFacets:{jrc_csp:{species:['horse']}}},'jrc_csp','species');
  assert.equal(saved.retained,true);assert.deepEqual(saved.selected,['horse']);assert.equal(saved.options.length,1);
});

test('Own facets do not lower the threshold and disjunctive options stay selectable',()=>{
  const state={jrc_csp:'jrc-csp:OANI',classFacets:{jrc_csp:{contextMapping:['open']}}},initial=group(live,state,'jrc_csp','species'),camel=initial.options.find(o=>o.value==='species:camelid');
  assert.ok(camel,'Camelids remain the small source-backed open subgroup after the equid definition was resolved');
  const refined={...state,classFacets:{jrc_csp:{contextMapping:['open'],species:[camel.value]}}};
  assert.ok(M.filterMeasures(live,refined).length<=10);
  const after=group(live,refined,'jrc_csp','species');
  assert.equal(after.retained,false);assert.equal(after.baseCount,initial.baseCount);
  assert.deepEqual(after.options.map(o=>o.value),initial.options.map(o=>o.value));
});

test('Old irrelevant constraints are retained without reviving a generic facet menu',()=>{
  const groups=M.classificationFacetOptions(live,{jrc_csp:'jrc-csp:OANI',classFacets:{jrc_csp:{modality:'prohibition'}}},'jrc_csp');
  const saved=groups.find(g=>g.key==='modality');
  assert.ok(saved.retained);assert.deepEqual(saved.options.map(o=>o.value),['prohibition']);
  assert.ok(!groups.some(g=>['temporal','exception','logic'].includes(g.key)));
  const unavailable=group(live,{jrc_csp:'jrc-csp:OANI',region:'NW',classFacets:{jrc_csp:{species:['missing-species']}}},'jrc_csp','species');
  assert.equal(unavailable.options[0].count,0);assert.equal(unavailable.options[0].selected,true);assert.equal(unavailable.options[0].unavailable,true);
});

test('No documented exceptions requires reviewed_none and never means missing or contradictory data',()=>{
  const types=['documented','reviewed_none','unreviewed',undefined,'invalid_none'];
  const c=fixture(Array.from({length:15},(_,i)=>{
    const type=types[i%types.length],f=fact('fert-'+i,{subject:{id:'fertiliser_application',label:'Düngemittel ausbringen',items:[{id:'mineral',label:'Mineraldünger ausbringen'},{id:'organic',label:'Organischen Dünger ausbringen'}]},
      operator:'prohibited',modality:'prohibition',exception_status:type==='invalid_none'?'reviewed_none':type});
    if(type==='documented'||type==='invalid_none')f.exceptions=[{id:'solid_manure',label:'Festmist',qualifier:'von Huf- und Klauentieren',applies_to:['organic'],conditional:false,evidence:{source_refs:['qa-source']}}];
    return{id:type+'-'+i,facts:[f],assertions:[{class_id:'jrc:F112',fact_id:f.id}]};
  }));
  const state={jrc:'jrc:F112'},exception=group(c.measures,state,'jrc','exception');
  assert.ok(exception);assert.equal(exception.options.find(o=>o.value==='exception:reviewed_none').count,3);
  assert.equal(exception.options.find(o=>o.label==='Festmist von Huf- und Klauentieren').count,3);
  assert.equal(M.filterMeasures(c.measures,{...state,classFacets:{jrc:{exception:['exception:reviewed_none']}}}).length,3);
  assert.equal(group(c.measures,state,'jrc','material').options.length,2);
});

test('Compound subjects are separately searchable and conditional exceptions are not unconditional permissions',()=>{
  const f=fact('compound',{subject:{id:'fertiliser_application',label:'Düngemittel ausbringen',normalized:{topic:'fertilisation',action:'fertilise'},items:[
    {id:'mineral',label:'Mineraldünger ausbringen',normalized:{topic:'fertilisation',action:'fertilise'}},
    {id:'organic',label:'Organischen Dünger ausbringen',normalized:{topic:'fertilisation',action:'fertilise'}}]},operator:'prohibited',modality:'prohibition',exception_status:'documented',
    exceptions:[{id:'lime',label:'Kalkung',applies_to:['mineral','organic'],conditional:true,evidence:{source_refs:['qa-source']}}]});
  const c=fixture([{id:'compound-owner',facts:[f],assertions:[{class_id:'jrc:F112',fact_id:'compound'}]}]);
  for(const context of ['@exact:Mineraldünger ausbringen','@exact:Organischen Dünger ausbringen'])
    assert.equal(M.filterMeasures(c.measures,{rules:[{modality:'prohibition',context}]}).length,1);
  assert.equal(M.filterMeasures(c.measures,{rules:[{modality:'exception',context:'@exact:Kalkung'}]}).length,1);
  assert.equal(M.filterMeasures(c.measures,{rules:[{modality:'permission',context:'@exact:Kalkung'}]}).length,0);
});

test('Reviewed atomic fertiliser bundles share exceptions; unrelated siblings and dates cannot supply an exception',()=>{
  const material=(id,label,status,exceptions=[])=>fact(id,{subject:{id,label,normalized:{topic:'fertilisation',action:'fertilise'}},
    modality:'prohibition',operator:'prohibited',exception_status:status,exceptions});
  const mineral=material('mineral','Mineraldünger ausbringen','reviewed_none');
  const organic=material('organic','Organischen Dünger ausbringen','documented',[{id:'solid',label:'Festmist',conditional:false}]);
  const unrelated=material('unrelated','Andere Düngeauflage','documented',[{id:'lime',label:'Kalkung',conditional:true}]);
  const date=fact('date',{kind:'date',value:'06-01',exception_status:'unreviewed'});
  const c=fixture([{id:'atomic-bundle',facts:[mineral,organic,unrelated,date],assertions:[{class_id:'jrc:F112',fact_id:mineral.id,facet_fact_ids:[organic.id,date.id]}]}]);
  const query=value=>M.filterMeasures(c.measures,{jrc:'jrc:F112',classFacets:{jrc:{exception:[value]}}});
  assert.equal(query('exception:reviewed_none').length,0);
  assert.equal(query('exception:documented:solid').length,1);
  assert.equal(query('exception:documented:lime').length,0);
  assert.equal(M.filterMeasures(c.measures,{jrc:'jrc:F112',classFacets:{jrc:{material:['material:organic']}}}).length,1);
});

test('Preparing a second catalogue cannot change hierarchy or facet policy of existing measure objects',()=>{
  const before=plain(M.classificationFacetOptions(live,{jrc_csp:'jrc-csp:OANI'},'jrc_csp'));
  fixture([{id:'new-synthetic',codes:[['jrc','jrc:P211']]}]);
  assert.deepEqual(plain(M.classificationFacetOptions(live,{jrc_csp:'jrc-csp:OANI'},'jrc_csp')),before);
});

test('Actual P22 exposes both prohibited materials and its documented exceptions at F112',()=>{
  const owner=catalogue.byId.get('by-2023-p22');assert.ok(owner);
  const evidence=M.classificationEvidence(owner,'jrc','jrc:F112').find(e=>e.fact_id==='fact-379760478b782ec7');assert.ok(evidence);
  const material=evidence.facets.find(f=>f.key==='material').values;
  assert.deepEqual(material.map(v=>v.value).sort(),['material:mineral_fertiliser','material:organic_fertiliser']);
  for(const alias of ['material:mineral_fertilizer','material:organic_fertilizer'])assert.equal(M.filterMeasures([owner],{jrc:'jrc:F112',classFacets:{jrc:{material:[alias]}}}).length,1,'Legacy subject IDs remain statement-local aliases');
  const exceptions=evidence.facets.find(f=>f.key==='exception').values;
  assert.deepEqual(exceptions.map(v=>v.value).sort(),['exception:lime','exception:material:solid_manure']);
  assert.ok(evidence._origins.get('exception\0exception:material:solid_manure').some(origin=>origin.source_label==='Festmist von Huf- und Klauentieren'),'The shared material ID retains its narrower original wording');
  const sourceVariants=group([owner],{jrc:'jrc:F112',classFacets:{jrc:{exception:['exception:material:solid_manure']}}},'jrc','exception')?.options||[];
  assert.ok(sourceVariants.some(option=>option.value==='exception:material:solid_manure'&&option.details.includes('Festmist von Huf- und Klauentieren')));
  for(const value of exceptions.map(v=>v.value))assert.equal(M.filterMeasures([owner],{jrc:'jrc:F112',classFacets:{jrc:{exception:[value]}}}).length,1);
});

test('Actual old atomic Z12/Z22 bundles keep Festmist and are excluded from no-documented-exceptions',()=>{
  const state={jrc:'jrc:F112',classFacets:{jrc:{exception:['exception:reviewed_none']}}};
  // Compare these four original clauses. Later reviewed fertilizer bans may
  // correctly add other owners to the same facet elsewhere in the catalogue.
  const sourceCases=['by-2007-z10-2012-2016','by-2007-z20-2012-2016','by-2007-z12-2012','by-2007-z22-2012']
    .map(mid=>{const owner=catalogue.byId.get(mid);assert.ok(owner,mid);return owner;});
  assert.deepEqual(ids(M.filterMeasures(sourceCases,state)),['by-2007-z10-2012-2016','by-2007-z20-2012-2016']);
  for(const mid of ['by-2007-z12-2012','by-2007-z22-2012']){
    const owner=catalogue.byId.get(mid);assert.ok(owner);
    assert.equal(M.filterMeasures([owner],state).length,0);
    assert.equal(M.filterMeasures([owner],{jrc:'jrc:F112',classFacets:{jrc:{exception:['exception:documented:solid_manure']}}}).length,1);
  }
});

test('An existing-grassland renewal procedure no longer creates an arable-to-grassland assertion',()=>{
  const wrong=inputAssertions().filter(a=>a.fact_id==='fact-a408c57dde787dea'&&a.scheme==='jrc'&&a.class_id==='jrc:G27');
  assert.equal(wrong.length,0);
});
function inputAssertions(){return raw.classification_assertions.assertions||raw.classification_assertions;}
