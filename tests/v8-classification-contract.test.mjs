/** Independent V8 acceptance: actual source cases plus explicitly synthetic bundles. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import * as model from '../web/js/model.js';

const read = path => JSON.parse(fs.readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const input = read('web/data/catalog.json');
for (const field of ['requirements', 'vocabularies', 'classification_assertions']) input[field] = read(`data/${field}.json`);
input.measures = fs.readdirSync(new URL('../data/measures/', import.meta.url)).filter(name => name.endsWith('.json')).sort().map(name => read('data/measures/' + name));
const catalogue = model.prepareCatalogue(input);
const live = catalogue.measures.filter(m => !['placeholder', 'external'].includes(m.status));
const reviewedBYNW = live.filter(m => ['BY', 'NW'].includes(m.region));
const ids = rows => rows.map(m => m.id).sort();
const get = id => {const m = catalogue.byId.get(id); assert.ok(m, id); return m;};
const byRule = (rows, code, facets = {}, other = {}) => model.filterMeasures(rows, {...other, jrc: code, classFacets: {jrc: facets}});
const option = (rows, state, scheme, key) => model.classificationFacetOptions(rows, state, scheme).find(f => f.key === key)?.options || [];

function fact(id, label, modality = 'obligation', extra = {}) {
  return {id, kind: 'action', subject: {id, label}, operator: {obligation: 'required', prohibition: 'prohibited', permission: 'permitted'}[modality] || 'required', modality,
    evidence: {source_refs: ['qa-source'], quote: label}, ...extra};
}
function assertion(id, mid, fid, extra = {}) {
  return {id, scheme: 'jrc', class_id: 'jrc:G2X', relation: 'practice_reference', measure_ids: [mid], requirement_id: 'qa-req', fact_id: fid,
    facet_fact_ids: [], source_refs: ['qa-source'], status: 'proposed', rule_context: [], ...extra};
}
function synthetic({facts = [], assertions = [], measures = [], rules = []} = {}) {
  const req = {id: 'qa-req', text: 'Synthetic acceptance evidence, not a catalogue addition.', source_refs: ['qa-source'], constraints: [], structured: {facts, rules}};
  return model.prepareCatalogue({
    ...input, measures: measures.map(m => ({title: m.id, code: m.id, region: 'BY', period_id: 'p2023', program: 'QA', status: 'extracted', payments: [], classifications: [], requirement_ids: ['qa-req'], ...m})),
    // These one-measure fixtures exercise the original evidence contract.
    // V10's category-size/policy UI contract is tested separately in V10 tests.
    requirements: [req], requirement_applicability: undefined,classification_filter_policy:undefined,fact_search_index:undefined,
    classification_assertions: {schema_version: '1.0.0', assertions},
    documents: [{id: 'qa-doc', title: 'Synthetic source'}], annotations: [{id: 'qa-source', doc: 'qa-doc', page: 1, boxes: [[0,0,1,1]]}], relations: [],
  });
}

test('The imported JRC-CSP source remains exact and all 14 original codes form a separate system', () => {
  const sourceFile = fs.readFileSync(new URL('../docs/sources/jrc_csp.json', import.meta.url));
  assert.equal(crypto.createHash('sha256').update(sourceFile).digest('hex'), '46833123716992863f5a11f2f256a40f396c1d2b63c4ce2c45c6e1c92758fb63');
  const source = JSON.parse(sourceFile);
  const expected = Object.values(source.capri_codes).flatMap(group => Object.keys(group)).sort();
  const actual = catalogue.vocabularies.jrc_csp;
  assert.equal(actual.length, 14);
  assert.deepEqual(actual.map(row => row.code).sort(), expected);
  assert.equal(new Set(actual.map(row => row.id)).size, 14);
  assert.ok(actual.every(row => row.id === 'jrc-csp:' + row.code));
  for (const row of actual) {
    const raw = source.capri_codes[row.group][row.code];
    assert.equal(row.label, raw.dt);
    assert.equal(row.original_label, raw.en);
  }
  assert.deepEqual(catalogue.vocabularies.jrc_csp_metadata.sources, source._metadata.sources);
});


test('The real NW Nachsäen prohibition is found by G24 without becoming mandatory reseeding', () => {
  const m = get('nw-2023-vns-5121');
  assert.ok(model.classificationCodes(m, 'jrc').includes('G24'));
  assert.deepEqual(ids(byRule([m], 'jrc:G24', {modality: 'prohibition'})), [m.id]);
  assert.equal(byRule([m], 'jrc:G24', {modality: 'obligation'}).length, 0);
  assert.equal(byRule([m], 'G24', {modality: 'prohibition'}).length, 1, 'Short source code is normalized within the selected system');
  assert.equal(byRule([get('by-2023-g24')], 'jrc:G24').length, 0, 'The unrelated Bavarian measure code G24 is not the JRC practice G24');
  assert.ok(model.classificationEvidence(m,'jrc','jrc:G24').every(entry=>entry.context.meaning==='prohibition'));
  assert.equal(Object.hasOwn(input.measures.find(row=>row.id===m.id),'classifications'),false,'the old blanket main-assignment model has been migrated to source-bound assertions');
});

test('G24 in BY/NW includes exactly the owners of the three reviewed grassland reseeding prohibitions', () => {
  const reviewed = new Set(['req-73059b7e71ea2cd7', 'req-6528d7b9e3b3d06a', 'req-ccbcd867b2759a02']);
  const expected = reviewedBYNW.filter(m => m.requirements.some(r => reviewed.has(r.id)));
  assert.equal(expected.length, 19);
  assert.deepEqual(ids(byRule(reviewedBYNW, 'jrc:G24', {modality: 'prohibition'})), ids(expected));
  assert.equal(byRule(reviewedBYNW, 'jrc:G24', {modality: 'obligation'}).length, 0);
});

test('Exceptions, fallow management and conditional sanction mentions do not invent grassland reseeding bans', () => {
  for (const mid of ['nw-2014-aum-c', 'nw-2023-aum-c', 'nw-2023-aum-d', 'nw-2023-aum-e', 'nw-2023-aum-f']) {
    assert.equal(byRule([get(mid)], 'jrc:G24').length, 0, mid);
  }
  const sanction = live.filter(m => m.requirement_ids.includes('req-6814adf396811d60') && !m.requirement_ids.some(id => ['req-73059b7e71ea2cd7','req-6528d7b9e3b3d06a','req-ccbcd867b2759a02'].includes(id)));
  assert.ok(sanction.length > 10);
  assert.equal(byRule(sanction, 'jrc:G24').length, 0);
});

test('Poultry manure and generic livestock units do not create an OPOU animal holding', () => {
  const manureOwners = live.filter(m => m.requirement_ids.some(id => ['req-63e05cb1340486eb', 'req-f11b7c067deadd15'].includes(id)));
  assert.ok(manureOwners.length > 0);
  assert.equal(model.filterMeasures(manureOwners, {jrc_csp: 'jrc-csp:OPOU'}).length, 0);
  assert.equal(model.filterMeasures(reviewedBYNW, {jrc_csp: 'jrc-csp:OPOU'}).length, 0,
    'The reviewed BY/NW editions do not establish poultry holdings; BW has separate own evidence.');
  const noSpecies = model.classificationFacetOptions(reviewedBYNW, {jrc_csp: 'jrc-csp:OPOU'}, 'jrc_csp');
  assert.equal(noSpecies.find(f => f.key === 'species')?.options.length || 0, 0);
});

test('Class facets require one evidence bundle, never a cross-product of different activities', () => {
  const cat = synthetic({
    measures: [{id: 'M01'}],
    facts: [fact('ban-roll', 'Walzen', 'prohibition'), fact('permit-drag', 'Schleppen', 'permission')],
    assertions: [
      assertion('a-ban', 'M01', 'ban-roll', {facet_terms: {action: [{id: 'roll', label: 'Walzen'}], method: [{id: 'roller', label: 'Walze'}]}}),
      assertion('a-permit', 'M01', 'permit-drag', {facet_terms: {action: [{id: 'drag', label: 'Schleppen'}], method: [{id: 'chain_harrow', label: 'Schleppe'}]}}),
    ],
  });
  assert.equal(byRule(cat.measures, 'jrc:G2X', {modality: 'prohibition', action: 'roll'}).length, 1);
  assert.equal(byRule(cat.measures, 'jrc:G2X', {modality: 'prohibition', action: 'drag'}).length, 0);
  assert.equal(byRule(cat.measures, 'jrc:G2X', {modality: 'prohibition', method: 'chain_harrow'}).length, 0);
  const state = {jrc: 'jrc:G2X', classFacets: {jrc: {modality: 'prohibition'}}};
  assert.deepEqual(option(cat.measures, state, 'jrc', 'action').map(o => o.value), ['roll']);
  assert.deepEqual(option(cat.measures, state, 'jrc', 'method').map(o => o.value), ['roller']);
});

test('Poultry species remain within their selected JRC-CSP category and never become CAPRI codes', () => {
  const cat = synthetic({
    measures: [{id: 'M02'}],
    facts: [fact('turkeys', 'Puten halten'), fact('hens', 'Legehennen halten')],
    assertions: [
      assertion('other-poultry', 'M02', 'turkeys', {scheme: 'jrc_csp', class_id: 'jrc-csp:OPOU', relation: 'category_assignment', facet_terms: {species: [{id: 'turkey', label: 'Pute'}]}}),
      assertion('laying-hens', 'M02', 'hens', {scheme: 'jrc_csp', class_id: 'jrc-csp:HENS', relation: 'category_assignment', facet_terms: {species: [{id: 'laying_hen', label: 'Legehenne'}]}}),
    ],
  });
  const state = {jrc_csp: 'jrc-csp:OPOU', classFacets: {jrc_csp: {species: 'turkey'}}};
  assert.equal(model.filterMeasures(cat.measures, state).length, 1);
  assert.equal(model.filterMeasures(cat.measures, {...state, classFacets: {jrc_csp: {species: 'laying_hen'}}}).length, 0);
  assert.deepEqual(option(cat.measures, state, 'jrc_csp', 'species').map(o => o.value), ['turkey']);
  assert.deepEqual(model.classificationCodes(cat.measures[0], 'capri'), []);
  assert.deepEqual(model.classificationCodes(cat.measures[0], 'jrc_csp').sort(), ['HENS', 'OPOU']);
});

test('Legacy class-only imports do not invent a modality, including in a code-less context query', () => {
  const cat = synthetic({measures: [{id: 'M03', classifications: [{scheme: 'jrc', class_ids: ['jrc:G24'], status: 'proposed', source_refs: ['qa-source']}]}]});
  assert.equal(byRule(cat.measures, 'jrc:G24').length, 1);
  for (const modality of ['obligation', 'prohibition', 'permission']) assert.equal(byRule(cat.measures, 'jrc:G24', {modality}).length, 0, modality);
  assert.deepEqual(ids(model.filterMeasures(cat.measures, {classFacets: {jrc: {modality: 'prohibition'}}})), []);
});

test('A shared fact restricted to one measure code cannot lend another variant its classification facet', () => {
  const cat = synthetic({
    measures: [{id: 'M04', code: 'A04'}, {id: 'M05', code: 'A05'}],
    facts: [fact('exclusive-ban', 'Walzen', 'prohibition', {applies_to: {measure_codes: ['A04']}})],
    assertions: [assertion('shared-wrong-owner', 'M04', 'exclusive-ban', {measure_ids: ['M04', 'M05'], facet_terms: {action: [{id: 'roll', label: 'Walzen'}]}})],
  });
  assert.deepEqual(ids(byRule(cat.measures, 'jrc:G2X', {modality: 'prohibition', action: 'roll'})), ['M04']);
});

test('A timing requirement remains distinguishable from an unconditional obligation to carry out the activity', () => {
  const cat = synthetic({
    measures: [{id: 'M06'}],
    facts: [fact('date', 'Walzen frühestens ab 15. Juni', 'obligation', {kind: 'date', dimension: 'date', operator: 'gte', value: '06-15', unit: 'date'})],
    assertions: [assertion('timing', 'M06', 'date', {facet_terms: {action: [{id: 'roll', label: 'Walzen'}]}})],
  });
  assert.equal(byRule(cat.measures, 'jrc:G2X', {modality: 'timing_requirement'}).length, 1);
  assert.equal(byRule(cat.measures, 'jrc:G2X', {modality: 'obligation'}).length, 0);
  assert.equal(cat.requirements[0].structured.facts[0].modality, 'obligation', 'The presentation interpretation must not rewrite the source fact');
});

test('Every offered facet value has a same-bundle match under the remaining active filters', () => {
  const state = {region: 'NW', period: 'p2023', jrc: 'jrc:G24', classFacets: {jrc: {modality: 'prohibition'}}};
  const groups = model.classificationFacetOptions(live, state, 'jrc');
  assert.ok(groups.length > 0);
  for (const field of groups) {
    assert.ok(field.label && field.options.length > 0, field.key);
    assert.equal(new Set(field.options.map(o => o.value)).size, field.options.length, field.key);
    for (const value of field.options) {
      assert.ok(value.label && value.count > 0, JSON.stringify(value));
      assert.ok(model.filterMeasures(live, {...state, classFacets: {jrc: {...state.classFacets.jrc, [field.key]: value.value}}}).length > 0, field.key + ':' + value.value);
    }
  }
});

test('Classification facets compose with the unchanged premium, region and AND/OR condition filters', () => {
  const state = {region: 'NW', period: 'p2023', jrc: 'jrc:G24', classFacets: {jrc: {modality: 'prohibition'}}, rules: [{animal: 'goat'}, {dimension: 'date', connector: 'or'}]};
  const base = model.filterMeasures(live, {region: 'NW', period: 'p2023', rules: state.rules});
  assert.deepEqual(ids(model.filterMeasures(live, state)), ids(byRule(base, 'jrc:G24', {modality: 'prohibition'})));
  assert.equal(model.filterMeasures(live, {...state, payMin: '999999999'}).length, 0);
});

test('Known systems preserve legacy scalar selections as checkbox arrays without mutating input', () => {
  const original = {jrc: {modality: 'prohibition', action: 'roll', unknown: 'x', object: {bad:true}}, jrc_csp: {species: 'turkey'}, bogus: {action: 'roll'}};
  const before = JSON.stringify(original);
  const normalized = model.normalizeClassificationFacets(original);
  assert.equal(JSON.stringify(original), before);
  assert.deepEqual(normalized.jrc.modality, ['prohibition']);
  assert.deepEqual(normalized.jrc.action, ['roll']);
  assert.deepEqual(normalized.jrc_csp.species, ['turkey']);
  assert.equal(normalized.jrc.unknown, undefined);
  assert.ok(!normalized.jrc.object);
  assert.equal(normalized.bogus, undefined);
});

test('Schnitt in a context cannot turn mulching, problem-plant control or tree pruning into mowing', () => {
  const cases = [
    {mid: 'by-2023-e19', fid: 'fact-d913cfc8891b2549', action: 'Mulchen'},
    {mid: 'by-2023-g24', fid: 'fact-69cf14d2e53a60ea', action: 'Mulchen'},
    {mid: 'by-2023-i82', fid: 'fact-83db802c01bc0c0f', action: 'Bäume schneiden'},
    {mid: 'by-2023-e19', fid: 'fact-20f10b3a30e6f37e'},
    {mid: 'by-2023-g24', fid: 'fact-v4-00a1d00d2af79b88'},
  ];
  for (const {mid, fid, action} of cases) {
    const owner=get(mid),sourceFact=owner.requirements.flatMap(r=>r.structured?.facts||[]).find(f=>f.id===fid);
    assert.ok(sourceFact,mid+': original source fact '+fid+' remains available');
    const evidence = model.classificationEvidence(get(mid)).filter(e => e.fact_id === fid);
    if(action)assert.ok(evidence.length, mid + ': ' + fid);
    else {
      // A permission to control problem plants before a mowing date is not an
      // independent mowing commitment. Preserve the fact, not an unsupported
      // classification that the original-source review removed.
      assert.equal(sourceFact.modality,'permission');
      assert.equal(sourceFact.operator,'permitted');
      assert.ok(!evidence.some(entry=>entry.class_id==='jrc:G21'));
    }
    for (const entry of evidence) {
      const actions = entry.facets.find(field => field.key === 'action')?.values || [];
      assert.ok(!actions.some(value => value.label === 'Mähen'), fid + ' is not a mowing action');
      if (action) assert.ok(actions.some(value => value.label === action), fid + ' should retain its concrete action');
    }
  }
});

test('Known old extraction mismatches do not become new classification assertions', () => {
  const blocked = new Set(['fact-1ab87783f381613c', 'fact-e581647f7d494dd6']);
  const raw = input.classification_assertions.assertions;
  assert.equal(raw.filter(row => blocked.has(row.fact_id)).length, 0,
    'Permission to close slurry-injection slots and FNN coding of pre-existing bans are not independent application permissions/bans');
  for (const fid of blocked) assert.ok(input.requirements.some(r => r.structured?.facts?.some(f => f.id === fid)), 'The original source record remains available: ' + fid);
});

test('The same Kalken exception is offered once and never turns into a fertilisation prohibition of Kalken itself', () => {
  // The original section now establishes the arable-strip context. Its
  // qualified mapping retains the strip's own exception without asserting a
  // fertilizer ban across the entire arable area.
  const legacy=model.prepareCatalogue({...input,classification_filter_policy:undefined});
  const legacyLive=legacy.measures.filter(m=>!['placeholder','external'].includes(m.status));
  for (const [scheme, code] of [['capri','capri:regio_row:ARAB'], ['jrc_csp','jrc-csp:ARAB']]) {
    assert.equal(option(live, {[scheme]: code}, scheme, 'exception').length,0,'V10 does not offer an irrelevant exception facet');
    const state={[scheme]:code,classFacets:{[scheme]:{contextMapping:['qualified']}}};
    const values = option(legacyLive, state, scheme, 'exception').filter(row => row.label === 'Kalken');
    assert.equal(values.length, 1, scheme + ':' + code);
    const owner=get('by-2014-b34-2015');
    const selected={...state,classFacets:{[scheme]:{contextMapping:['qualified'],exception:values[0].value}}};
    assert.deepEqual(ids(model.filterMeasures([owner],selected)),[owner.id]);
    const evidence=model.matchingClassificationEvidence(owner,selected,scheme);
    assert.ok(evidence.some(entry=>entry.fact_id==='fact-2b2776feab673e59'&&entry.context.scope==='plot'));
    assert.equal(model.filterMeasures([owner],{...selected,classFacets:{[scheme]:{contextMapping:['open'],exception:values[0].value}}}).length,0);
  }
  const sourceCases=[
    ['jrc:L222','by-2014-b34-2015','fact-2b2776feab673e59','doc-04',30],
    ['jrc:L2X','by-2023-k51','fact-a9ec311d40e371f2','doc-01',70],
    ['jrc:F14','by-2023-k51','fact-a9ec311d40e371f2','doc-01',70],
  ];
  for(const [code,mid,fid,doc,page] of sourceCases){
    const values=option(legacyLive,{jrc:code},'jrc','exception').filter(row=>row.label==='Kalken');
    assert.equal(values.length,1,'A source-backed JRC exception remains one selectable value');
    const state={jrc:code,classFacets:{jrc:{exception:[values[0].value]}}};
    const matches=model.filterMeasures(legacyLive,state);
    assert.equal(matches.length,values[0].count);
    const own=model.matchingClassificationEvidence(get(mid),state,'jrc');
    assert.ok(own.some(record=>record.fact_id===fid&&record.context.origin==='measure'&&record.context.scope==='plot'),
      mid+': the exception binds to its own limited-strip fertilisation statement');
    assert.ok(own.some(record=>record.fact_id===fid&&record.source_refs.some(ref=>
      input.annotations.some(annotation=>annotation.id===ref&&annotation.doc===doc&&annotation.page===page))));
    for(const measure of matches)for(const record of model.matchingClassificationEvidence(measure,state,'jrc')){
      assert.equal(record.context.meaning,'prohibition');
      assert.ok(!(record.facets.find(field=>field.key==='action')?.values||[]).some(value=>/Kalk/.test(value.label)));
    }
  }
  // K51, doc-01 physical p.70: keeping OR deliberately sowing the strip is
  // one rule; the fertilisation ban except liming is a separate statement.
  // L21X needs deliberately sown vegetation. Its sowing branch cannot borrow
  // an exception from the general strip ban or prove the origin of an old strip.
  const k51=get('by-2023-k51');
  const seeded=model.classificationEvidence(k51).filter(record=>record.class_id==='jrc:L21X');
  assert.ok(seeded.length);
  for(const record of seeded){
    assert.equal(record.requirement_id,'req-ee947114734fa76f');
    assert.equal(record.fact_id,'fact-d26712d5dea8eaa6');
    assert.equal(record.context.meaning,'obligation');
    assert.equal(record.context.position,'alternative');
    assert.equal(record.context.applicability,'conditional');
    assert.ok(!(record.facets.find(field=>field.key==='exception')?.values||[]).some(value=>/Kalk/.test(value.label)));
  }
  assert.ok(model.classificationEvidence(k51).some(record=>record.class_id==='jrc:L2X'&&
    record.fact_id==='fact-7f5f78b053aff3ee'&&record.context.position==='alternative'));
  const mixed={jrc:'jrc:L21X',classFacets:{jrc:{exception:['exception:lime']}}};
  assert.equal(model.matchingClassificationEvidence(k51,mixed,'jrc').length,0,
    'No single sowing statement also contains the separate liming exception');
  assert.equal(model.filterMeasures([k51],mixed).length,0,
    'Combined facets must not join different statements within K51');
  const owner = live.find(m => m.requirement_ids.includes('req-a864bb926562abef'));
  const rows = model.classificationEvidence(owner).filter(entry => entry.fact_id === 'fact-2b2776feab673e59');
  assert.ok(rows.length);
  assert.ok(rows.every(entry => !(entry.facets.find(f => f.key === 'action')?.values || []).some(v => /Kalk/.test(v.label))));
});

test('A source-list reference is not exposed as an agronomic method', () => {
  const refs = new Set(['Anlage 1','Anlage 2','Artenliste der Anlage 2']);
  for (const mid of ['nw-2023-aum-d','nw-2023-aum-e','nw-2023-aum-f']) {
    const rows = model.classificationEvidence(get(mid));
    for (const entry of rows) {
      const methods = entry.facets.find(field => field.key === 'method')?.values || [];
      assert.ok(methods.every(value => !refs.has(value.label)), mid + ': ' + entry.fact_id);
    }
  }
});
