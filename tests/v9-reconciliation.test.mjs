/** Independent acceptance of the reviewed V9 source/filter reconciliation. */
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
const requirement = id => {const r = catalogue.requirements.find(r => r.id === id); assert.ok(r, id); return r;};
const measure = id => {const m = catalogue.byId.get(id); assert.ok(m, id); return m;};
const fact = (rid, fid) => {const f = requirement(rid).structured.facts.find(f => f.id === fid); assert.ok(f, fid); return f;};
const ids = rows => rows.map(m => m.id).sort();
const sorted = values => [...values].sort();
const animalRows = animals => model.filterMeasures(live, {
  rules: animals.map((animal, index) => ({animal, connector: index ? 'or' : 'and'})),
});
const classRows = (scheme, code, facets = {}) => model.filterMeasures(live, {
  [scheme]: code, classFacets: {[scheme]: facets},
});
const difference = (left, right) => {
  const other = new Set(ids(right));
  return ids(left).filter(id => !other.has(id));
};

const expectedSheepGoats = sorted([
  'by-2007-a24-2012', 'by-2007-a27-2012', 'by-2007-a32-2012',
  'by-2007-g31-2012', 'by-2007-g31-2012-2016', 'by-2014-b30-2015',
  'by-2014-f31-2015', 'by-2014-f33-2015', 'by-2014-h31-2015', 'by-2014-h33-2015',
  'by-2014-w18-2015', 'by-2023-d31', 'by-2023-d33', 'by-2023-g31', 'by-2023-g33',
  'by-2023-k10', 'by-2023-k18', 'by-2023-q18', 'nw-2023-vns-5500',
]);

test('Species search retains nineteen; approved mandatory-parent SHGT references add W19 and Q19', () => {
  // The historical version guard is exact; all filter assertions below still
  // exercise the current data and current model rather than a V9 snapshot.
  assert.deepEqual(ids(animalRows(['goat', 'sheep'])), expectedSheepGoats);
  assert.deepEqual(ids(classRows('jrc_csp', 'SHGT')), sorted([...expectedSheepGoats,'by-2014-w19-2015','by-2023-q19']));
  assert.deepEqual(ids(animalRows(['Ziege', 'sheep'])), expectedSheepGoats,
    'German displayed species and the canonical English ID are equivalent.');
});

test('Specific sheep, goat and equid categories agree with their actual species selections', () => {
  for (const [code, animals, count] of [
    ['SHEP', ['sheep'], 12], ['GOAT', ['goat'], 10], ['EUQI', ['horse', 'donkey'], 6],
  ]) {
    const selected = animalRows(animals);
    assert.equal(selected.length, count, code);
    assert.deepEqual(ids(classRows('capri', code)), ids(selected), code);
  }
});

test('BUFF remains specific; the approved open cattle category includes both DCOW and OCAT', () => {
  const expected = sorted(['by-2014-h31-2015', 'by-2014-f31-2015', 'by-2023-g31', 'by-2023-d31']);
  assert.deepEqual(ids(animalRows(['water_buffalo'])), expected);
  assert.deepEqual(ids(classRows('capri', 'BUFF')), expected);
  assert.deepEqual(ids(classRows('jrc_csp', 'OCAT')), sorted([...expected,'by-2007-g31-2012','by-2007-g32-2012','by-2014-b60-2022','by-2014-f32-2015','by-2014-h32-2015','by-2014-w19-2015','by-2023-d32','by-2023-g32','by-2023-q19','by-2023-t10']));
  for (const mid of ['by-2014-h31-2015', 'by-2014-f31-2015']) {
    const m = measure(mid);
    for (const animal of ['water_buffalo', 'donkey']) {
      assert.deepEqual(m.animal_source_refs[animal], ['a-e9aa59f145e813fc'], mid + ':' + animal);
    }
    const capri = m.classifications.find(c => c.scheme === 'capri');
    const source = capri.evidence_by_class.find(c => c.class_id === 'capri:regio_row:BUFF');
    assert.ok(source.source_refs.includes('a-e9aa59f145e813fc'));
    assert.ok(model.classificationCodes(m, 'jrc_csp').includes('DCOW'));
    assert.ok(!m.requirements.some(r=>r.structured?.facts.some(f=>f.animal_types?.includes('dairy_cow'))),'Open cattle scope must not fabricate a dairy-cow fact.');
  }
});

test('The three cattle bans remain correct species hits without becoming a positive cattle category', () => {
  const animals = animalRows(['cattle']);
  const categories = classRows('capri', 'CATT');
  assert.equal(animals.length, 18);
  assert.equal(categories.length, 15);
  assert.deepEqual(difference(animals, categories), sorted([
    'by-2007-a24-2012', 'by-2014-b30-2015', 'by-2023-k18',
  ]));
  assert.deepEqual(difference(categories, animals), []);
  for (const mid of difference(animals, categories)) {
    assert.equal(model.filterMeasures([measure(mid)], {rules: [{animal: 'cattle', modality: 'prohibition'}]}).length, 1, mid);
  }
});

test('Approved OANI includes fish prohibitions and mandatory parents, but not bees as a conservation beneficiary', () => {
  const references = animalRows(['horse', 'donkey', 'camel', 'fish', 'bee']);
  const categories = classRows('jrc_csp', 'OANI');
  assert.equal(references.length, 28);
  assert.equal(categories.length, 37);
  assert.deepEqual(difference(references, categories), sorted([
    'by-2023-k56',
  ]));
  assert.deepEqual(difference(categories, references), sorted(['by-2007-a48-2012','by-2007-z45-2012','by-2014-w19-2015','by-2014-w20-2015','by-2014-w21-2015','by-2023-k76','by-2023-k77','by-2023-q19','by-2023-q20','by-2023-q21']));
  for (const mid of ['by-2023-r04', 'by-2023-r06']) {
    assert.ok(model.classificationCodes(measure(mid), 'jrc_csp').includes('OANI'), mid);
    assert.equal(model.filterMeasures([measure(mid)], {rules: [{animal: 'fish'}]}).length, 1);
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
  assert.ok(model.classificationCodes(m, 'jrc_csp').includes('OANI'),'Approved in-content fish reference; the explicit prohibition stays unchanged.');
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
  assert.ok(model.classificationCodes(m, 'jrc_csp').includes('OANI'),'Approved in-content fish reference; the explicit prohibition stays unchanged.');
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
    assert.ok(model.classificationCodes(m, 'jrc_csp').includes('OANI'), mid);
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

test('Camelids and donkeys stay searchable as the same source-grounded OANI species', () => {
  const camelIds = sorted(['by-2023-g31', 'by-2023-d31']);
  assert.deepEqual(ids(animalRows(['camel'])), camelIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {species: 'species:camelid'})), camelIds);
  const donkeyIds = sorted(['by-2023-g31', 'by-2023-d31', 'by-2014-h31-2015', 'by-2014-f31-2015']);
  assert.deepEqual(ids(animalRows(['donkey'])), donkeyIds);
  assert.deepEqual(ids(classRows('jrc_csp', 'OANI', {species: 'species:donkey'})), donkeyIds);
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

test('Milk without a named species and empty poultry/pig categories are not filled speculatively', () => {
  assert.deepEqual(ids(classRows('capri', 'ANIT')), sorted(['by-2014-b50-2015', 'by-2023-k12']));
  for (const code of ['PIGS', 'HENS', 'OPOU']) {
    assert.deepEqual(ids(classRows('jrc_csp', code)), [], code);
  }
  assert.equal(classRows('jrc_csp','DCOW').length,14,'Approved open cattle categories, not inferred milk species.');
  for(const mid of ['by-2014-b50-2015','by-2023-k12'])assert.ok(!model.classificationCodes(measure(mid),'jrc_csp').includes('DCOW'));
  assert.deepEqual(ids(animalRows(['dairy_cow', 'pig', 'laying_hen', 'broiler', 'turkey', 'goose', 'duck', 'ostrich'])), []);
  assert.ok(!model.classificationCodes(measure('by-2014-b60-2018'), 'capri').includes('CATT'),
    'The 2018 overview must not borrow unspecified cattle from a different edition.');
});
