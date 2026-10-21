/** Independent acceptance cases for the V7 filter contract, including real-source regressions. */
import test, {beforeEach} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {
  prepareCatalogue, filterMeasures, matchingRequirements, createRule, normalizeRule,
  ruleOptions, sanitizeRule, ruleIsActive,
} from '../web/js/model.js';

const input = JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json', import.meta.url), 'utf8'));
input.vocabularies = JSON.parse(fs.readFileSync(new URL('../data/vocabularies.json', import.meta.url), 'utf8'));
input.requirements = JSON.parse(fs.readFileSync(new URL('../data/requirements.json', import.meta.url), 'utf8'));
const catalogue = prepareCatalogue(input);
// Reset the selected catalogue's semantic lookup without rebuilding every
// classification projection between these independent query cases.
beforeEach(()=>ruleOptions([],{},catalogue));
const live = catalogue.measures.filter(m => !['placeholder', 'external'].includes(m.status));
const reqById = new Map(catalogue.requirements.map(r => [r.id, r]));
const getMeasure = id => {
  const found = catalogue.byId.get(id);
  assert.ok(found, `Real measure fixture ${id}`);
  return found;
};
const ids = rows => rows.map(m => m.id).sort();
const filteredIds = (rows, rules, other = {}) => ids(filterMeasures(rows, {...other, rules}));
const onlyRequirement = (mid, rid) => ({...getMeasure(mid), requirements: [reqById.get(rid)]});
const prefixFields = ['modality', 'dimension', 'animal', 'unit', 'topic', 'action', 'object', 'context'];
const optionFields = ['modalities', 'dimensions', 'animals', 'units', 'topics', 'actions', 'objects', 'contexts'];

function syntheticMeasure(id, labels, region = 'BY') {
  // Standalone V7 fixtures have no generated quality index. Do not reuse the
  // current catalogue's index for unrelated synthetic requirement/fact IDs.
  ruleOptions([],{}, {...catalogue,fact_search_index:undefined});
  return {
    id, title: id, code: id, region, _search: id.toLowerCase(), payments: [], classifications: [],
    requirements: labels.length ? [{
      id: `req-${id}`, text: 'Separate source facts', source_refs: [], constraints: [],
      structured: {facts: labels.map(label => ({
        id: `fact-${id}-${label}`, kind: 'action', subject: {id: label, label},
        modality: 'obligation', operator: 'required',
      }))},
    }] : [],
  };
}

test('New condition means all features; comparator alone is not an active filter, zero is', () => {
  const blank = createRule();
  for (const field of ['dimension', 'animal', 'unit', 'modality', 'context']) assert.equal(blank[field] || '', '', field);
  assert.equal(ruleIsActive(blank), false);
  assert.equal(ruleIsActive({mode: 'satisfies', connector: 'or'}), false);
  assert.equal(ruleIsActive({...blank, value: 0}), true);
  const noFacts = syntheticMeasure('empty-measure', []);
  assert.deepEqual(filteredIds([noFacts], [blank]), ['empty-measure']);
});

test('Connectors join active rows and UND binds more tightly than ODER', () => {
  const rows = [
    syntheticMeasure('abc', ['Alpha', 'Beta', 'Gamma']),
    syntheticMeasure('ab', ['Alpha', 'Beta']),
    syntheticMeasure('ac', ['Alpha', 'Gamma']),
    syntheticMeasure('bc', ['Beta', 'Gamma']),
    syntheticMeasure('a', ['Alpha']), syntheticMeasure('b', ['Beta']),
    syntheticMeasure('c', ['Gamma']), syntheticMeasure('none', []),
  ];
  const a = {context: '@exact:Alpha'};
  const b = {context: '@exact:Beta'};
  const c = {context: '@exact:Gamma'};
  assert.deepEqual(filteredIds(rows, [a, {...b, connector: 'or'}, {...c, connector: 'and'}]), ['a', 'ab', 'abc', 'ac', 'bc']);
  assert.deepEqual(filteredIds(rows, [a, {...b, connector: 'and'}, {...c, connector: 'or'}]), ['ab', 'abc', 'ac', 'bc', 'c']);
  assert.deepEqual(filteredIds(rows, [a, b, c]), ['abc'], 'Legacy URLs without connectors retain UND');
  assert.deepEqual(filteredIds(rows, [a, {connector: 'or'}, {...b, connector: 'and'}]), ['ab', 'abc'], 'Empty ODER row does not become true');
  assert.deepEqual(filteredIds(rows, [a, {}, {...b, connector: 'or'}]), ['a', 'ab', 'abc', 'ac', 'b', 'bc']);
  assert.deepEqual(filteredIds(rows, [{connector: 'or'}, {}]), ids(rows));
});

test('Nonsemantic filters remain outside the ODER expression', () => {
  const rows = [syntheticMeasure('by-a', ['Alpha'], 'BY'), syntheticMeasure('nw-b', ['Beta'], 'NW')];
  assert.deepEqual(filteredIds(rows, [{context: '@exact:Alpha'}, {context: '@exact:Beta', connector: 'or'}], {region: 'BY'}), ['by-a']);
});

test('Canonical animal aliases yield one Wasserbüffel option and the same source-backed measures', () => {
  // MV 6.3.10 explicitly permits cattle including water buffalo; 6.6.1
  // inherits this permission only when the 6.3 management branch is chosen.
  const expected = ['by-2014-f31-2015', 'by-2014-h31-2015', 'by-2023-d31', 'by-2023-g31',
    'mv-2023-dgl-6-3-2026', 'mv-2023-dgl-6-6-2026'];
  for (const animal of ['buffalo', 'water_buffalo', 'Wasserbüffel']) {
    assert.deepEqual(filteredIds(live, [{animal}]), expected, animal);
  }
  const opts = ruleOptions(live, {}, catalogue).animals;
  assert.equal(opts.filter(o => o.label === 'Wasserbüffel').length, 1);
  assert.equal(new Set(opts.map(o => o.label.normalize('NFKC').toLocaleLowerCase('de-DE'))).size, opts.length);
  assert.ok(opts.every(o => !/\b(?:sheep|goat|cattle|buffalo|camel|horse)\b|_/.test(o.label)), 'Animal labels are German presentation labels');
});

test('Mutterschaf is a subtype, not an alias that broadens every Schaf fact', () => {
  const a27 = getMeasure('by-2007-a27-2012');
  assert.equal(filterMeasures([a27], {rules: [{animal: 'Mutterschaf', dimension: 'animal_count', unit: 'head', value: 12}]}).length, 1);
  const generic = syntheticMeasure('generic-sheep', []);
  generic.requirements = [{id: 'req-generic-sheep', constraints: [{dimension: 'animal_count', animal_types: ['sheep'], animal_labels: ['Schaf'], unit: 'head', value: 10, operator: 'gte'}]}];
  assert.equal(filterMeasures([generic], {rules: [{animal: 'Mutterschaf', unit: 'head', value: 12}]}).length, 0);
  assert.equal(filterMeasures([generic], {rules: [{animal: 'sheep', unit: 'head', value: 12}]}).length, 1);
});

test('Species, modality, unit and value must belong to the same eligible fact', () => {
  const m = syntheticMeasure('same-atom', []);
  const facts = [
    {id: 'goats', kind: 'quantity', dimension: 'animal_count', subject: {id: 'goats', label: 'Ziegenbestand'}, modality: 'obligation', animal_types: ['goat'], unit: 'head', value: 20, operator: 'gte'},
    {id: 'cattle', kind: 'quantity', dimension: 'animal_count', subject: {id: 'cattle', label: 'Rinderbestand'}, modality: 'condition', animal_types: ['cattle'], unit: 'head', value: 10, operator: 'gte'},
    {id: 'gv', kind: 'quantity', dimension: 'livestock_units', subject: {id: 'gv', label: 'Großvieheinheiten'}, modality: 'condition', animal_types: ['goat'], unit: 'gv', value: 1, operator: 'gte'},
  ];
  m.requirements = [{id: 'req-same-atom', structured: {facts}, constraints: facts.map(f => ({...f, fact_id: f.id, subject: f.subject.label}))}];
  for (const rule of [
    {animal: 'goat', modality: 'condition', unit: 'head', value: 12},
    {animal: 'goat', modality: 'obligation', unit: 'head', value: 12},
    {animal: 'cattle', modality: 'obligation', unit: 'head', value: 22},
    {animal: 'goat', modality: 'obligation', unit: 'gv', value: 22},
  ]) assert.equal(filterMeasures([m], {rules: [rule]}).length, 0, JSON.stringify(rule));
  assert.equal(filterMeasures([m], {rules: [{animal: 'goat', modality: 'obligation', unit: 'head', value: 22}]}).length, 1);
});

test('Animal source mentions do not invent a quantity or an obligation', () => {
  const goat = getMeasure('nw-2023-vns-5500');
  assert.equal(filterMeasures([goat], {rules: [{animal: 'goat'}]}).length, 1);
  assert.equal(filterMeasures([goat], {rules: [{animal: 'goat', unit: 'head', value: 12}]}).length, 0);
  const mentionOnly = syntheticMeasure('mention-only', []);
  mentionOnly.animal_types = ['goat'];
  mentionOnly.animal_labels = ['Ziege'];
  assert.equal(filterMeasures([mentionOnly], {rules: [{animal: 'goat'}]}).length, 1);
  assert.equal(filterMeasures([mentionOnly], {rules: [{animal: 'goat', modality: 'prohibition'}]}).length, 0);
});

test('Shared source requirement keeps G24/G25 cutting-date applicability per variant', () => {
  const rid = 'req-480f444f4a1b1c2d';
  const rows = ['by-2023-d21', 'by-2023-g24', 'by-2023-g25'].map(mid => onlyRequirement(mid, rid));
  const august = {dimension: 'date', context: '@exact:Schnittzeitpunkt', unit: 'date', mode: 'threshold_eq', value: '08-01'};
  const september = {...august, value: '09-01'};
  assert.deepEqual(filteredIds(rows, [august]), ['by-2023-g24']);
  assert.deepEqual(filteredIds(rows, [september]), ['by-2023-g25']);
  const opts = ruleOptions([rows[0]], {dimension: 'date'}, catalogue);
  assert.equal(opts.contexts.length, 0, 'D21 cannot borrow the other variants’ date contexts');
});

test('Both exact subject and legacy context remain reachable for the special mowing technique', () => {
  const m = getMeasure('by-2023-q13');
  const rid = 'req-65adc7d07620a03c';
  const subject = 'Spezielle Mähtechnik auch beim Zusatzschnitt verwenden';
  const context = 'Bei Kombination der Grundleistung mit Q08–Q11';
  for (const label of [subject, context, '@exact:' + subject, '@exact:' + context]) {
    assert.ok(matchingRequirements(m, {dimension: 'action', modality: 'obligation', context: label}).some(r => r.id === rid), label);
  }
  const rule = normalizeRule({context, dimension: 'action'});
  assert.equal(rule.context, context, 'Old shared URL remains a substring context search');
});

test('Exact source subjects keep 3–10 m and 10–20 m bands separate', () => {
  const rid = 'req-v4-byh-2015-steep-slope-phosphate';
  const m = onlyRequirement('by-2014-b10-2015', rid);
  const rules = [
    {dimension: 'length', unit: 'm', context: '@exact:Abstandszone 3 bis 10 m', value: 5},
    {dimension: 'length', unit: 'm', context: '@exact:Abstandszone 10 bis 20 m', value: 5},
  ];
  assert.equal(filterMeasures([m], {rules: [rules[0]]}).length, 1);
  assert.equal(filterMeasures([m], {rules: [rules[1]]}).length, 0);
});

test('Slope assessment distance is not silently substituted for its percent value', () => {
  const r = reqById.get('req-v4-byh-2015-steep-slope-phosphate');
  const fact = r.structured.facts.find(f => f.id === 'fact-v4-byh-8e49078c67c8a995');
  const m = {...getMeasure('by-2014-b10-2015'), requirements: [{...r, structured: {...r.structured, facts: [fact]}, constraints: r.constraints.filter(c => c.fact_id === fact.id)}]};
  assert.equal(fact.value, 10);
  assert.equal(fact.unit, 'percent');
  assert.equal(fact.scope.assessment_distance_m, 20);
  assert.equal(filterMeasures([m], {rules: [{dimension: 'slope', unit: 'percent', value: 11}]}).length, 1);
  assert.equal(filterMeasures([m], {rules: [{unit: 'm', value: 20}]}).length, 0);
});

test('Facet labels are unique and expose a readable German legal-penalty dimension', () => {
  const opts = ruleOptions(live, {}, catalogue);
  for (const field of ['dimensions', 'animals']) {
    assert.equal(new Set(opts[field].map(o => o.label.normalize('NFKC').toLocaleLowerCase('de-DE'))).size, opts[field].length, field);
    assert.ok(opts[field].every(o => !o.label.includes('_')), field + ' has no raw snake-case labels');
  }
  const fine = ruleOptions([onlyRequirement('by-2023-g24', 'req-v4f-7fccf6c8611fe83e')], {}, catalogue).dimensions;
  assert.ok(fine.some(o => /Geldbuße|Geldstrafe|Geldb[uü]ß|Bußgeld/i.test(o.label)), 'Legal-penalty amount has a German label distinct from a premium');
});

test('Sequential dependent facets produce an actual same-fact match for every offered lower option', () => {
  const rid = 'req-v4-byh-2015-steep-slope-phosphate';
  const rows = [onlyRequirement('by-2014-b10-2015', rid)];
  for (const selected of [{modality: 'prohibition'}, {modality: 'condition', dimension: 'length'}, {modality: 'condition', dimension: 'slope', unit: 'percent'}]) {
    const opts = ruleOptions(rows, selected, catalogue);
    for (let i = 0; i < prefixFields.length; i++) {
      const field = prefixFields[i];
      if (!['topic', 'action', 'object', 'context'].includes(field)) continue;
      const prefix = Object.fromEntries(Object.entries(selected).filter(([key]) => prefixFields.indexOf(key) < i));
      for (const option of opts[optionFields[i]]) {
        const query = {...prefix, [field]: option.value};
        assert.ok(filterMeasures(rows, {rules: [query]}).length > 0, `${field}: ${JSON.stringify(query)}`);
      }
    }
  }
});

test('Sanitization returns a copy and clears a context made impossible by selecting Verbot', () => {
  const rows = [onlyRequirement('by-2023-q13', 'req-65adc7d07620a03c')];
  const original = {dimension: 'action', modality: 'prohibition', context: '@exact:Spezielle Mähtechnik auch beim Zusatzschnitt verwenden'};
  const before = JSON.stringify(original);
  const result = sanitizeRule(original, rows, 'modality', catalogue);
  assert.notEqual(result, original);
  assert.equal(JSON.stringify(original), before);
  assert.equal(result.context || '', '', 'There is no matching prohibition of the selected action');
});

test('Typed action/object filtering preserves Kalkung as an exception to the fertilisation prohibition', () => {
  const rid = 'req-a864bb926562abef';
  const owner = live.find(m => m.requirements.some(r => r.id === rid));
  assert.ok(owner);
  const m = {...owner, requirements: [reqById.get(rid)]};
  const rule = {dimension: 'action', modality: 'prohibition', topic: 'fertilisation', action: 'fertilise', object: 'grass_strip'};
  assert.equal(filterMeasures([m], {rules: [rule]}).length, 1);
  assert.equal(filterMeasures([m], {rules: [{...rule, action: 'lime'}]}).length, 0, 'An excepted activity is not another prohibited activity');
  assert.equal(filterMeasures([m], {rules: [{...rule, action: 'grass_strip', object: 'fertilise'}]}).length, 0, 'Action and object roles cannot be swapped');
});

test('The Datum display alias preserves an authored technical subject without requiring archived catalogue rows', () => {
  const fact={id:'fixture-date',kind:'date',dimension:'date',subject:{id:'date',label:'date',normalized:{version:'1',status:'grouped',topic:'management_timing',property:'date',display_label:'Datum'}},operator:'gte',value:'03-01',unit:'date',modality:'obligation'};
  const r={id:'fixture-date-requirement',text:'Ab 01.03.',source_refs:[],constraints:[],structured:{facts:[fact]}};
  const m={id:'fixture-date-measure',code:'FIXTURE',title:'Fixture',requirements:[r],payments:[],classifications:[]};
  const opts = ruleOptions([m], {}, {...catalogue,fact_search_index:undefined}).contexts;
  assert.equal(opts.filter(o => o.label === 'date').length, 0);
  assert.equal(opts.filter(o => o.label === 'Datum').length, 1);
  for (const context of ['date', '@exact:date', '@exact:Datum']) {
    assert.ok(matchingRequirements(m, {context}).some(x => x.id === r.id), context);
  }
});
