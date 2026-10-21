/** Original source/fact regressions under the current statement-bound model. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import * as model from '../web/js/model.js';

const read = name => JSON.parse(fs.readFileSync(new URL('../' + name, import.meta.url), 'utf8'));
const input = read('web/data/catalog.json');
for (const field of ['requirements', 'vocabularies', 'classification_assertions', 'requirement_applicability']) {
  input[field] = read('data/' + field + '.json');
}
input.measures = fs.readdirSync(new URL('../data/measures/', import.meta.url))
  .filter(name => name.endsWith('.json')).sort().map(name => read('data/measures/' + name));
const catalogue = model.prepareCatalogue(input);
const live = catalogue.measures.filter(m => !['placeholder', 'external'].includes(m.status));
const reviewedBYNW = live.filter(m => ['BY', 'NW'].includes(m.region));
const annotations = new Map(input.annotations.map(a => [a.id, a]));
const sources = evidence => evidence.source_refs.map(id => annotations.get(id));
const sourceText = annotation => annotation.quote.replace(/\u00ad/g,'').replace(/-\s*\n\s*/g,'').replace(/\s+/g,' ');
const requirement = id => {const r = catalogue.requirements.find(r => r.id === id); assert.ok(r, id); return r;};
const measure = id => {const m = catalogue.byId.get(id); assert.ok(m, id); return m;};
const fact = (rid, fid) => {const f = requirement(rid).structured.facts.find(f => f.id === fid); assert.ok(f, fid); return f;};
const ids = rows => rows.map(m => m.id).sort();
const sorted = values => [...values].sort();
const animalRows = (animals, rows = live) => model.filterMeasures(rows, {
  rules: animals.map((animal, index) => ({animal, connector: index ? 'or' : 'and'})),
});
const classRows = (scheme, code, facets = {}, rows = live) => model.filterMeasures(rows, {
  [scheme]: code, classFacets: {[scheme]: facets},
});
const difference = (left, right) => {
  const other = new Set(ids(right));
  return ids(left).filter(id => !other.has(id));
};

function assertNonHoldingDetails(mid,scheme,code,{exception=false}={}) {
  const evidence=model.matchingClassificationEvidence(measure(mid),{[scheme]:code},scheme);
  assert.ok(evidence.length,mid+': source-bound detail is accessible');
  for(const entry of evidence){
    const codeOption=entry.context.role==='eligible_land_use'&&entry.context.meaning==='eligibility';
    assert.ok(entry.context.role==='calculation'||exception&&entry.context.meaning==='exception'||codeOption,mid+': '+entry.contextText);
    if(codeOption){
      assert.equal(entry.context.scope,'land_use');
      assert.ok(entry.context.land_use_codes.length,mid+': the option retains its concrete source code');
    }
    assert.equal(entry.context.default_visible,false,mid+': a conversion, exception or code option is not a positive standard holding label');
    assert.ok(entry.source_refs.length,mid+': the detail retains its original source');
  }
}

test('Reviewed BY/NW species facts, SHGT code options, conversion details and conditional linked bases remain distinguishable', () => {
  // This equality concerns the completed BY/NW reconciliation, not new partial imports.
  const facts=animalRows(['goat','sheep'],reviewedBYNW),categories=classRows('jrc_csp','SHGT',{},reviewedBYNW);
  for(const mid of ['by-2007-a24-2012','by-2007-a27-2012','by-2007-a32-2012','by-2014-f31-2015','by-2014-h33-2015','by-2023-k10','nw-2023-vns-5500'])
    assert.ok(ids(facts).includes(mid),mid+': the actual sheep/goat source remains searchable');
  assert.deepEqual(difference(facts,categories),[],'Reviewed species facts retain their broad SHGT classification');
  assert.deepEqual(ids(animalRows(['Ziege', 'sheep'],reviewedBYNW)), ids(facts),
    'German displayed species and the canonical English ID are equivalent.');
  // Both originals name eligible grazing bases but do not select one. Their
  // own combination clause establishes conditional applicability; it cannot
  // establish a particular parent or actual livestock on an individual farm.
  const linked=new Map([
    ['by-2014-w19-2015','req-5f982b3569307b41'], // doc-04, physical p.40
    ['by-2023-q19','req-dd30b7ec88ff72ea'], // doc-01, physical p.83
  ]);
  for(const [mid,rid] of linked){
    const state={jrc_csp:'SHGT',classFacets:{jrc_csp:{contextApplicability:['conditional'],contextOrigin:['linked_source']}}};
    assert.deepEqual(ids(model.filterMeasures([measure(mid)],state)),[mid]);
    const evidence=model.matchingClassificationEvidence(measure(mid),state,'jrc_csp');
    assert.ok(evidence.length);
    for(const entry of evidence){
      assert.equal(entry.requirement_id,rid,'The conditional reference is bound to the own combination clause');
      assert.equal(entry.context.origin,'linked_source','A choice among eligible base measures is not an established direct parent');
      assert.equal(entry.context.applicability,'conditional');
      assert.equal(entry.context.conditional,true);
      assert.equal(entry.context.role,'payment_variant');
      assert.equal(entry.context.meaning,'condition');
      assert.equal(entry.context.default_visible,false);
      assert.ok(entry.context.qualification&&entry.source_refs.length);
    }
    for(const origin of ['direct_parent','ancestor'])assert.equal(model.filterMeasures([measure(mid)],{
      jrc_csp:'SHGT',classFacets:{jrc_csp:{contextOrigin:[origin]}},
    }).length,0,'No eligible base is silently selected as a parent');
  }
  const codeOptions=new Map([['by-2014-b20-2018',5],['by-2014-b21-2018',5],['by-2014-b40-2018',8]]);
  for(const [mid,page] of codeOptions){
    assert.ok(ids(categories).includes(mid),mid+': the 2018 original explicitly includes the sheep pasture code');
    const evidence=model.matchingClassificationEvidence(measure(mid),{jrc_csp:'SHGT'},'jrc_csp');
    assert.ok(evidence.length);
    for(const entry of evidence){
      assert.equal(entry.context.role,'eligible_land_use');
      assert.equal(entry.context.scope,'land_use');
      assert.equal(entry.context.meaning,'eligibility');
      assert.equal(entry.context.position,'alternative');
      assert.equal(entry.context.default_visible,false,'One eligible land-use code is not mandatory sheep keeping');
      assert.deepEqual(entry.context.land_use_codes,['460']);
      assert.ok(sources(entry).some(a=>a.doc==='doc-supp-by-aum-2018-2022'&&a.page===page&&sourceText(a).includes('Sommerweiden für Wanderschafe')));
      assert.ok(sources(entry).some(a=>a.doc==='doc-supp-by-fnn-2018'&&a.page===15&&/460/.test(a.quote)),
        'The exact 2018 code definition is retained alongside the own measure clause');
    }
    assert.equal(model.filterMeasures([measure(mid)],{jrc_csp:'SHGT',classFacets:{jrc_csp:{contextRole:['stocking_requirement']}}}).length,0,
      'The broad ruminant requirement cannot borrow the sheep identity of a separate code option');
  }
  for(const mid of difference(categories,facts))if(!linked.has(mid)&&!codeOptions.has(mid))assertNonHoldingDetails(mid,'jrc_csp','SHGT',{exception:true});
});

test('Reviewed BY/NW animal source facts retain their categories without turning calculation and exception details into holding labels', () => {
  for (const [code, animals] of [
    ['SHEP', ['sheep']], ['GOAT', ['goat']], ['EUQI', ['horse', 'donkey']],
  ]) {
    const selected=animalRows(animals,reviewedBYNW),categories=classRows('capri',code,{},reviewedBYNW);
    assert.ok(selected.length,code);
    assert.deepEqual(difference(selected,categories),[],code+': no reviewed species fact loses its corresponding category');
    for(const mid of difference(categories,selected))assertNonHoldingDetails(mid,'capri',code,{exception:true});
  }
});

test('The newly sourced B30-2018 sheep alternative has its own CAPRI evidence and keeps the OR rule', () => {
  const owner=measure('by-2014-b30-2018');
  const capri=model.classificationEvidence(owner,'capri','capri:regio_row:SHEP')
    .find(entry=>entry.id==='cla-supp-byh-2018-b30-sheep-capri');
  const csp=model.classificationEvidence(owner,'jrc_csp','jrc-csp:SHGT')
    .find(entry=>entry.id==='cla-supp-byh-2018-b30-sheep-alternative');
  assert.ok(capri&&csp,'Both systems use their own defined class for the same explicit 2018 sheep alternative');
  assert.equal(capri.requirement_id,csp.requirement_id);
  assert.equal(capri.fact_id,csp.fact_id);
  assert.equal(capri.context.role,'management');
  assert.equal(capri.context.position,'alternative');
  assert.ok(capri._assertion.rule_context.some(branch=>branch.alternative&&!branch.negated));
  assert.ok(sources(capri).some(a=>a.doc==='doc-supp-by-aum-2018-2022'&&a.page===6&&/Hüteschafhaltung/.test(a.quote)));
  assert.ok(sources(capri).every(a=>a.doc==='doc-supp-by-aum-2018-2022'),'No 2015 wording is borrowed for the 2018 measure');
  assert.ok(!model.classificationCodes(owner,'capri').includes('GOAT'),'SHEP is not a sheep-and-goat aggregate');
});

test('BUFF remains specific; generic cattle do not imply dairy cows or the CSP other-cattle remainder', () => {
  const expected = sorted(['by-2014-h31-2015', 'by-2014-f31-2015', 'by-2023-g31', 'by-2023-d31']);
  // MV 6.3.10 explicitly names water buffalo, with conditional inheritance
  // through 6.6.1. These source mentions are searchable independently of the
  // narrower set of explicitly proposed CAPRI BUFF classifications.
  const expectedMentions = sorted([...expected, 'mv-2023-dgl-6-3-2026', 'mv-2023-dgl-6-6-2026']);
  assert.deepEqual(ids(animalRows(['water_buffalo'])), expectedMentions);
  assert.deepEqual(ids(classRows('capri', 'BUFF')), expected);
  for(const mid of ['by-2007-g31-2012','by-2007-g32-2012','by-2014-b60-2018']){
    assert.ok(!model.classificationCodes(measure(mid),'jrc_csp').includes('OCAT'),mid+' does not specify the non-dairy remainder');
    assert.ok(!model.classificationCodes(measure(mid),'jrc_csp').includes('DCOW'),mid+' does not specify dairy cows');
  }
  // The exact B60-2022/T10-2023 originals now specify optional groups B/C/D.
  // Their generic cattle statements remain unmapped; only these separate
  // female-before-calving/male/calf clauses support OCAT.
  for(const [mid,aid,doc,genericId] of [
    ['by-2014-b60-2022','cla-supp-byh-2022-b60-ocat-groups','doc-supp-by-b60-2022','cla-context-96a5e314290760f6'],
    ['by-2023-t10','cla-supp-by-t10-2023-ocat','doc-supp-by-t10-2023','cla-context-80963b69efc9fb0d'],
  ]){
    const owner=measure(mid),evidence=model.classificationEvidence(owner,'jrc_csp','jrc-csp:OCAT');
    assert.deepEqual(evidence.map(entry=>entry.id),[aid],mid+': no additional OCAT claim from generic cattle');
    const entry=evidence[0];
    assert.equal(entry.context.mapping_status,'qualified');
    assert.equal(entry.context.role,'payment_variant');
    assert.equal(entry.context.scope,'variant');
    assert.equal(entry.context.meaning,'eligibility');
    assert.equal(entry.context.position,'alternative');
    assert.equal(entry.context.default_visible,false);
    assert.match(entry.context.qualification,/Gruppe A/,'The unspecialized cow group is explicitly separated');
    assert.ok(sources(entry).some(a=>a.doc===doc&&a.page===1&&/weibliche Rinder[\s\S]*ohne Kalbung/.test(a.quote)&&/männliche Rinder/.test(a.quote)&&/Kälber/.test(a.quote)));
    const generic=input.classification_assertions.assertions.find(a=>a.id===genericId);
    assert.equal(generic.class_id,null);
    assert.equal(generic.context.mapping_status,'unmapped');
    assert.ok(!model.classificationCodes(owner,'jrc_csp').includes('DCOW'));
  }
  for (const mid of ['by-2014-h31-2015', 'by-2014-f31-2015']) {
    const m = measure(mid);
    for (const animal of ['water_buffalo', 'donkey']) {
      assert.deepEqual(m.animal_source_refs[animal], ['a-e9aa59f145e813fc'], mid + ':' + animal);
    }
    const sources=model.classificationEvidence(m,'capri','capri:regio_row:BUFF');
    assert.ok(sources.some(source=>source.source_refs.includes('a-e9aa59f145e813fc')));
    assert.ok(!model.classificationCodes(m, 'jrc_csp').includes('DCOW'));
    assert.ok(!m.requirements.some(r=>r.structured?.facts.some(f=>f.animal_types?.includes('dairy_cow'))),'An unspecified cattle scope must not fabricate a dairy-cow fact or class.');
  }
});

test('The three BY/NW cattle bans remain correct species hits without becoming a positive cattle category', () => {
  const animals = animalRows(['cattle'], reviewedBYNW);
  const categories = classRows('capri', 'CATT', {}, reviewedBYNW);
  assert.deepEqual(difference(animals, categories), sorted([
    'by-2007-a24-2012', 'by-2014-b30-2015', 'by-2023-k18',
  ]));
  for(const mid of difference(categories,animals))assertNonHoldingDetails(mid,'capri','CATT');
  for (const mid of difference(animals, categories)) {
    assert.equal(model.filterMeasures([measure(mid)], {rules: [{animal: 'cattle', modality: 'prohibition'}]}).length, 1, mid);
  }
});

test('OANI resolves explicit equids while fish and camelid boundaries remain independently open', () => {
  const references = animalRows(['horse', 'donkey', 'camel', 'fish', 'bee']);
  const categories = classRows('jrc_csp', 'OANI');
  for(const mid of ['by-2023-g31','by-2023-d31','by-2014-h31-2015'])assert.ok(ids(categories).includes(mid),'CSP v3 equid examples support '+mid);
  assert.deepEqual(ids(classRows('jrc_csp','OANI',{species:['species:fish']})),[]);
  assert.deepEqual(ids(classRows('jrc_csp','OANI',{species:['species:camelid']})),[]);
  for(const owner of categories)for(const entry of model.matchingClassificationEvidence(owner,{jrc_csp:'OANI'},'jrc_csp')){
    assert.equal(entry.context.mapping_status,'qualified');
    assert.equal(entry.context.evidence_kind,'justified_inference');
    assert.equal(entry.context.review.human,'not_reviewed');
  }
  const openState={jrc_csp:'OANI',classFacets:{jrc_csp:{contextMapping:['open']}}};
  const candidates=model.filterMeasures(live,openState);
  assert.ok(candidates.length>0);
  assert.ok(!ids(candidates).includes('by-2023-k56'),'A conservation beneficiary does not become an animal-holding category');
  for(const m of candidates)for(const entry of model.matchingClassificationEvidence(m,openState,'jrc_csp')){
    assert.equal(entry.context.mapping_status,'open');
    assert.ok(entry.context.qualification&&entry.source_refs.length,'The candidate retains the reason and exact source');
  }
  for (const mid of ['by-2023-r04', 'by-2023-r06']) {
    assert.ok(!model.classificationCodes(measure(mid), 'jrc_csp').includes('OANI'), mid);
    assert.ok(ids(candidates).includes(mid),'Open source context remains accessible: '+mid);
    assert.equal(model.filterMeasures([measure(mid)], {rules: [{animal: 'fish'}]}).length, 1);
  }
  for(const [mid,origin] of [['by-2023-k76','measure'],['by-2023-k77','direct_parent']]){
    assert.ok(ids(references).includes(mid),'The matching December 2022 original now supplies the fish-stock fact');
    assert.ok(!ids(categories).includes(mid),'The newly read measure source does not decide CSP fish semantics');
    const entry=model.matchingClassificationEvidence(measure(mid),openState,'jrc_csp')
      .find(e=>e.id==='cla-v10-3-69864a0cf683f08b');
    assert.ok(entry);
    assert.equal(entry.context.origin,origin);
    assert.equal(entry.context.meaning,'obligation');
    assert.equal(entry.context.default_visible,false);
    assert.ok(sources(entry).some(a=>a.doc==='doc-supp-by-k76-k77-2023'&&a.page===51&&/gezieltem Besatz/.test(a.quote)));
  }
});

test('R05 exposes its explicit angling ban to fish plus prohibition without becoming animal production', () => {
  const m = measure('by-2023-r05');
  const rid = 'req-6378859adbf4bb80';
  const f = fact(rid, 'fact-9a7e68d2f6a73df8');
  assert.ok(f.animal_types.includes('fish'));
  assert.equal(f.modality, 'prohibition');
  assert.equal(f.operator, 'prohibited');
  assert.ok(f.evidence.source_refs.includes('fact-a-8032708cd47aadbd'));
  assert.ok(requirement(rid).source_refs.includes('a-31b2af08d95eeecd'));
  const query = {animal: 'fish', modality: 'prohibition'};
  assert.deepEqual(ids(model.filterMeasures([m], {rules: [query]})), [m.id]);
  assert.ok(model.matchingRequirements(m, query).some(r => r.id === rid),
    'The combined match must come from the source-grounded fact, not measure metadata.');
  assert.ok(!model.classificationCodes(m, 'jrc_csp').includes('OANI'),'The explicit angling prohibition does not settle the OANI class definition.');
  assert.ok(model.classificationEvidence(m,'jrc_csp','jrc-csp:OANI').some(entry=>entry.context.mapping_status==='open'));
  assert.ok(!model.classificationCodes(m, 'capri').includes('ANIT'));
});

test('H45 exposes the existing pond feeding ban at its exact subject as well as the general fish filter', () => {
  const m = measure('by-2014-h45-2015');
  const rid = 'req-f83b951b081c079f';
  const f = fact(rid, 'fact-40cdb0d3e82625f5');
  assert.equal(requirement(rid).text,
    'Düngung, Einbringung von Stroh oder Heu und Fütterung ist nicht erlaubt.');
  assert.equal(f.subject.label, 'Fische füttern');
  assert.ok(f.animal_types.includes('fish'));
  assert.equal(f.modality, 'prohibition');
  assert.equal(f.operator, 'prohibited');
  assert.ok(f.evidence.source_refs.includes('fact-a-52790661bb3c63c9'));
  assert.deepEqual(f.evidence.context_source_refs, ['a-0720255c983fb14b'],
    'Fish are identified by the same H45 pond context, not by adding words to the prohibition quote.');
  assert.ok(requirement(rid).source_refs.includes('a-0647139cfa0f1af4'));
  const query = {animal: 'fish', modality: 'prohibition', context: '@exact:Fische füttern'};
  assert.deepEqual(ids(model.filterMeasures([m], {rules: [query]})), [m.id]);
  assert.deepEqual(model.matchingRequirements(m, query).map(r => r.id), [rid],
    'The existing stocking ban must not stand in for the distinct feeding ban.');
  assert.ok(!model.classificationCodes(m, 'jrc_csp').includes('OANI'),'The fish feeding prohibition remains distinct from the open CSP class mapping.');
  assert.ok(model.classificationEvidence(m,'jrc_csp','jrc-csp:OANI').some(entry=>entry.context.mapping_status==='open'));
});

test('Historical pond facts are directly searchable as fish, preserving their conditional permissions', () => {
  const historical = [
    'by-2007-g41-2012', 'by-2007-g42-2012', 'by-2007-g43-2012',
    'by-2007-g41-2012-2016', 'by-2007-g42-2012-2016', 'by-2007-g43-2012-2016',
    'by-2014-h41-2015', 'by-2014-h42-2015', 'by-2014-h43-2015', 'by-2014-h44-2015',
  ];
  for (const mid of historical) {
    const m = measure(mid);
    const matches = model.matchingRequirements(m, {animal: 'fish'});
    assert.ok(matches.some(r => r.structured?.facts.some(f => f.animal_types?.includes('fish'))), mid);
    assert.equal(model.filterMeasures([m], {rules: [{animal: 'fish'}]}).length, 1, mid);
    assert.ok(!model.classificationCodes(m, 'jrc_csp').includes('OANI'), mid);
    assert.ok(model.classificationEvidence(m,'jrc_csp','jrc-csp:OANI').some(entry=>entry.context.mapping_status==='open'),mid);
  }
  assert.equal(fact('req-ee9ebd1a477851d8', 'fact-1cc7836648084322').modality, 'permission');
  assert.equal(fact('req-dfa8fdb2b20254dd', 'fact-40b3a39e12183c8d').modality, 'permission');
  assert.equal(fact('req-dfa8fdb2b20254dd', 'fact-0bcaaa658bc0880c').modality, 'condition');
});

test('A24 and B30 encode mowing OR herded sheep grazing with their common frequency and deadline', () => {
  for (const [rid, grazing, mowing, frequency, deadline] of [
    ['req-1db006e0bc072b43', 'fact-3fa1d9e8f401e698', 'fact-e75a6bd25e0a6b93', 'fact-3ec6ae59a3632691', 'fact-23e028f51d45af3a'],
    ['req-096719a670b79a0b', 'fact-bdc0497bff25a8d6', 'fact-f03141af117d9513', 'fact-00a488478fa7e380', 'fact-9621fceef2028b7b'],
  ]) {
    const req = requirement(rid);
    const rule = req.structured.rules.find(r => [grazing, mowing, frequency, deadline]
      .every(id => model.ruleFactIds(r).includes(id)));
    assert.ok(rule, rid + ': explicit complete use rule');
    assert.equal(fact(rid, grazing).modality, 'condition');
    assert.equal(fact(rid, mowing).modality, 'condition');
    const valid = {[frequency]: true, [deadline]: true};
    assert.equal(model.evaluateAst(rule.body, {...valid, [grazing]: true, [mowing]: false}), true, 'Grazing alone can satisfy use.');
    assert.equal(model.evaluateAst(rule.body, {...valid, [grazing]: false, [mowing]: true}), true, 'Mowing alone can satisfy use.');
    assert.equal(model.evaluateAst(rule.body, {...valid, [grazing]: false, [mowing]: false}), false, 'No use fails.');
    assert.equal(model.evaluateAst(rule.body, {...valid, [grazing]: true, [mowing]: false, [frequency]: false}), false, 'Frequency still matters.');
    assert.equal(model.evaluateAst(rule.body, {...valid, [grazing]: false, [mowing]: true, [deadline]: false}), false, 'Deadline still matters.');
    for (const id of [frequency, deadline]) {
      assert.deepEqual(sorted(fact(rid, id).temporal.related_action_ids), sorted([grazing, mowing]));
    }
    assert.equal(fact(rid, frequency).value, 1);
    assert.equal(fact(rid, frequency).unit, 'count');
    assert.equal(fact(rid, deadline).value, '11-15');
    assert.equal(model.valueSatisfies(fact(rid, deadline), '11-15'), true);
    assert.equal(model.valueSatisfies(fact(rid, deadline), '11-16'), false);
    for (const id of [frequency, deadline]) {
      const linked = req.constraints.filter(c => c.fact_id === id);
      assert.ok(linked.length);
      for (const constraint of linked) {
        assert.equal(constraint.subject, fact(rid, id).subject.label);
        assert.deepEqual(constraint.temporal.related_action_ids, fact(rid, id).temporal.related_action_ids);
      }
    }
  }
});

test('Classification evidence preserves the grazing alternative and links only its actual shared bounds', () => {
  for (const [rid, grazing, frequency, deadline] of [
    ['req-1db006e0bc072b43', 'fact-3fa1d9e8f401e698', 'fact-3ec6ae59a3632691', 'fact-23e028f51d45af3a'],
    ['req-096719a670b79a0b', 'fact-bdc0497bff25a8d6', 'fact-00a488478fa7e380', 'fact-9621fceef2028b7b'],
  ]) {
    const evidence = input.classification_assertions.assertions.filter(a => a.requirement_id === rid && a.fact_id === grazing && a.class_id === 'jrc-csp:SHGT');
    assert.ok(evidence.length, rid);
    for (const assertion of evidence) {
      assert.ok(assertion.rule_context.some(c => c.branch === 'body' && c.alternative === true && c.negated === false));
      assert.deepEqual(sorted(assertion.facet_fact_ids), sorted([frequency, deadline]));
    }
  }
});

test('K10 points sheep retrieval to the actual summer sheep pasture source', () => {
  const m = measure('by-2023-k10');
  assert.deepEqual(m.animal_source_refs.sheep, ['a-559a53d678dc6248']);
  const f = fact('req-59033e966b6ee27f', 'fact-c97118682d4a6971');
  assert.deepEqual(f.animal_types, ['sheep']);
  assert.equal(f.modality, 'condition');
  assert.ok(f.evidence.source_refs.includes('fact-a-8060d5f32ff8a65a'));
  const refs = model.matchingRequirements(m, {animal: 'sheep'}).flatMap(r => r.source_refs);
  assert.ok(refs.includes('a-559a53d678dc6248'));
  assert.ok(!refs.includes('a-359a1bc5576ffc0b'));
});

test('Camelids stay open while donkeys are qualified, and Q19 only exposes a conditional linked option', () => {
  const camelIds = sorted(['by-2023-g31', 'by-2023-d31']);
  assert.deepEqual(ids(animalRows(['camel'])), camelIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {contextMapping:['open'],contextOrigin:['measure'],species: 'species:camelid'})), camelIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {contextMapping:['open'],species: 'species:camelid'})),sorted([...camelIds,'by-2023-q19']));
  const donkeyIds = sorted(['by-2023-g31', 'by-2023-d31', 'by-2014-h31-2015', 'by-2014-f31-2015']);
  assert.deepEqual(ids(animalRows(['donkey'])), donkeyIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {contextMapping:['qualified'],contextOrigin:['measure'],species: 'species:donkey'})), donkeyIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {contextMapping:['open'],species: 'species:donkey'})),[]);
  for(const [mapping,species] of [['open','species:camelid'],['qualified','species:donkey']]){
    const state={jrc_csp:'OANI',classFacets:{jrc_csp:{contextMapping:[mapping],species:[species],contextOrigin:['linked_source']}}};
    assert.deepEqual(ids(model.filterMeasures([measure('by-2023-q19')],state)),['by-2023-q19']);
    for(const entry of model.matchingClassificationEvidence(measure('by-2023-q19'),state,'jrc_csp')){
      assert.equal(entry.requirement_id,'req-dd30b7ec88ff72ea');
      assert.equal(entry.context.role,'payment_variant');
      assert.equal(entry.context.applicability,'conditional');
      assert.equal(entry.context.default_visible,false);
    }
  }
  assert.equal(model.filterMeasures([measure('by-2023-q19')],{rules:[{animal:'donkey'}]}).length,0,'A linked base option is not a direct Q19 animal fact');
  for (const f of requirement('req-6e8370d7831b5eb9').structured.facts) {
    assert.deepEqual(sorted(f.animal_types), sorted(['sheep', 'cattle', 'water_buffalo', 'horse', 'donkey', 'camel']));
    assert.ok(f.evidence.source_refs.length);
  }
});

test('The tree sanction conversion is restricted to B57/H28/W07 and cannot bind ten unrelated 2022 measures', () => {
  const rid = 'req-v5-byh-2022-deviations';
  const fid = 'fact-v5-byh-bab1164fb51101cf';
  const f = fact(rid, fid);
  assert.equal(f.modality, 'definition');
  assert.deepEqual(f.applies_to, {measure_codes: ['B57', 'H28', 'W07']});
  assert.equal(f.operator, 'eq');
  assert.equal(f.value, 0.01);
  assert.equal(f.unit, 'ha');
  const rule = {context: '@exact:' + f.subject.label, dimension: 'area', unit: 'ha', value: '0.01', mode: 'threshold_eq'};
  const unrelated = [
    'by-2014-b62-2022-reference', 'by-2014-b43-2022-reference', 'by-2014-vnp-teiche-2022-group',
    'by-2014-b60-2022', 'by-2014-b63-2022-reference', 'by-2014-b19-2022-reference',
    'by-2014-b59-investiv-2022', 'by-2014-b58-2022-reference', 'by-2014-b49-2022', 'by-2014-b56-2022',
  ];
  for (const mid of unrelated) {
    assert.equal(model.filterMeasures([measure(mid)], {rules: [rule]}).length, 0, mid);
    assert.ok(!model.matchingRequirements(measure(mid), rule).some(r => r.id === rid), mid);
    assert.ok(!input.classification_assertions.assertions.some(a => a.fact_id === fid && a.measure_ids.includes(mid)), mid);
  }
  for (const code of ['B57', 'H28', 'W07']) {
    const scopedFixture = {...measure(unrelated[0]), id: 'qa-source-scope-' + code, code,
      requirements: [requirement(rid)], animal_types: [], classifications: []};
    assert.equal(model.filterMeasures([scopedFixture], {rules: [rule]}).length, 1, code);
  }
  for (const c of requirement(rid).constraints.filter(c => c.fact_id === fid)) {
    assert.equal(c.modality, 'definition');
    assert.deepEqual(c.applies_to, f.applies_to);
  }
});

test('BY/NW milk without a named species and empty poultry/pig categories are not filled speculatively', () => {
  assert.deepEqual(ids(classRows('capri', 'ANIT')), sorted(['by-2014-b50-2015', 'by-2023-k12']));
  for (const code of ['PIGS', 'HENS', 'OPOU']) {
    assert.deepEqual(ids(classRows('jrc_csp', code, {}, reviewedBYNW)), [], code);
  }
  assert.equal(classRows('jrc_csp','DCOW',{},reviewedBYNW).length,0,'Generic cattle and milk without a species do not establish dairy cows.');
  for(const mid of ['by-2014-b50-2015','by-2023-k12'])assert.ok(!model.classificationCodes(measure(mid),'jrc_csp').includes('DCOW'));
  assert.deepEqual(ids(animalRows(['dairy_cow', 'pig', 'laying_hen', 'broiler', 'turkey', 'goose', 'duck', 'ostrich'], reviewedBYNW)), []);
  assert.ok(!model.classificationCodes(measure('by-2014-b60-2018'), 'capri').includes('CATT'),
    'The 2018 overview must not borrow unspecified cattle from a different edition.');
});

test('BW livestock classes are positively searchable only with their own explicit holding sources', () => {
  for (const [mid, code, animal, page] of [
    ['bw-2023-fakt-g3-1-2026', 'OPOU', 'chicken', 72],
    ['bw-2023-fakt-g4-2-2026', 'HENS', 'chicken', 75],
    ['bw-2023-fakt-g5-2026', 'PIGS', 'pig', 76],
    ['bw-2023-fakt-c3-1-1-2026', 'DCOW', 'cattle', 56],
  ]) {
    assert.ok(ids(classRows('jrc_csp', code)).includes(mid), mid);
    assert.ok(ids(animalRows([animal])).includes(mid), mid);
    const evidence = model.matchingClassificationEvidence(measure(mid), {jrc_csp: code}, 'jrc_csp');
    assert.ok(evidence.length, mid);
    for (const entry of evidence) {
      assert.equal(entry.context.origin, 'measure');
      assert.equal(entry.context.role, 'funding_object');
      assert.equal(entry.context.default_visible, true);
      assert.ok(sources(entry).some(a => a.doc === 'doc-supp-bw-ga-2026' && a.page === page));
    }
  }
  assert.ok(!ids(classRows('jrc_csp', 'DCOW')).includes('bw-2023-fakt-a2-2026'),
    'The Heumilk product requirement does not supply a cow species.');
});
