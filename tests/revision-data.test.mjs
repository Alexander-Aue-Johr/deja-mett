import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {convertUnit, valueSatisfies, matchingRequirements} from '../web/js/model.js';
import {readCatalogue} from './helpers/catalogue.mjs';

const dataUrl = new URL('../data/', import.meta.url);
const readJson = name => JSON.parse(fs.readFileSync(new URL(name, dataUrl), 'utf8'));
const requirements = readJson('requirements.json');
const annotations = readCatalogue().annotations;
const documents = new Map(readJson('documents.json').map(d => [d.id, d]));
const byRequirement = new Map(requirements.map(r => [r.id, r]));
const byAnnotation = new Map(annotations.map(a => [a.id, a]));
const measureFiles = fs.readdirSync(new URL('measures/', dataUrl)).filter(name => name.endsWith('.json'));

function quantityRequirement({id = 'fixture', modality = 'obligation', applies_to,
                              dimension = 'animal_count', unit = 'head', value = 10,
                              operator = 'gte', animal_types = ['goat']} = {}) {
  const fact = {id: `${id}-fact`, kind: 'quantity', dimension, unit, value, operator,
                animal_types, modality, applies_to, subject: {label: 'Test-Tierzahl'}};
  return {
    id, text: 'Synthetic scope fixture; no actual funding rule is implied.',
    structured: {facts: [fact]},
    // The projection intentionally has no duplicated modality/applies_to values:
    // matching must follow its fact_id back to the authoritative structured fact.
    constraints: [{fact_id: fact.id, dimension, unit, value, operator, animal_types}],
  };
}

const fixtureMeasure = (code, requirement) => ({id: 'fixture-measure', code,
  title: 'Scope fixture', requirements: [requirement]});

test('The EA source stays complete across the former word/paragraph cut', () => {
  const r = byRequirement.get('req-ae19716b07b1d99e');
  assert.ok(r, 'The retained EA requirement ID must stay stable.');
  assert.match(r.text, /Altgrasstreifen\/-flächen/);
  assert.doesNotMatch(r.text, /Altgrasstrei-\s+fen/);
  assert.match(r.text, /in mind\. 2 der 5 Verpflichtungsjahre erfolgen\./);
  assert.match(r.text, /20 % der Gesamtfläche des Feldstücks überschreiten/);
  assert.match(r.text, /wird die Zuwendung im jeweiligen Jahr nicht ausgezahlt\.$/);
  assert.ok(r.source_refs.includes('a-0d3488d574304666'));
  assert.ok(r.source_refs.includes('a-68679166eb75fc99'));
  const twentyPercent = r.text.indexOf('20 %');
  assert.ok(r.source_segments.some(s => s.start <= twentyPercent && twentyPercent < s.end
    && s.source_refs.includes('a-68679166eb75fc99')), 'The final clause keeps its own source segment.');
});

test('The superseded EA fragment is no longer a live requirement or measure assignment', () => {
  const removed = 'req-d480bf062d9d1ec9';
  assert.equal(byRequirement.has(removed), false);
  for (const file of measureFiles) {
    const measure = readJson(`measures/${file}`);
    assert.ok(!measure.requirement_ids.includes(removed), measure.id);
  }
  for (const annotation of annotations) {
    assert.ok(!annotation.owners.some(owner => owner.kind === 'requirement' && owner.field_id === removed), annotation.id);
  }
});

test('EA and B51 highlights exclude the unrelated preceding source line', () => {
  const ea = byAnnotation.get('a-0d3488d574304666');
  const b51 = byAnnotation.get('a-ca834eee019d3ab6');
  for (const a of [ea, b51]) {
    assert.ok(a.text_runs?.length > 1, a.id);
    assert.ok(a.boxes?.length, `${a.id}: current geometry is retained`);
  }
  assert.match(ea.text_runs[0].text, /Erschwernisausgleich \(EA\)/);
  assert.doesNotMatch(ea.text_runs.map(r => r.text).join(' '), /Fläche ist beim ersten Schnitt nicht zulässig/);
  assert.match(b51.text_runs[0].text, /Eine Beweidung des letzten Aufwuchses/);
  assert.match(b51.text_runs.map(r => r.text).join(' '), /Nachweide ist zulässig, soweit keine Erosionsgefahr besteht/);
  assert.doesNotMatch(b51.text_runs.map(r => r.text).join(' '), /angestrebte Schutz vor Erosion/);
});

test('All source boxes and exact text segments remain within their physical PDF page', () => {
  for (const a of annotations) {
    const doc = documents.get(a.doc);
    assert.ok(doc, `${a.id}: source document exists`);
    const page = doc.pages.find(p => p.number === a.page);
    assert.ok(page, `${a.id}: source page exists`);
    for (const box of [...a.boxes, ...(a.text_runs || []).map(run => run.box)]) {
      assert.equal(box.length, 4, a.id);
      assert.ok(box.every(Number.isFinite), a.id);
      const [x0, y0, x1, y1] = box;
      assert.ok(x0 >= -.01 && y0 >= -.01 && x1 <= page.width + .01 && y1 <= page.height + .01, `${a.id}: ${box}`);
      assert.ok(x0 < x1 && y0 < y1, `${a.id}: positive rectangle area`);
    }
    for (const run of a.text_runs || []) {
      assert.ok(run.text.trim(), `${a.id}: selectable source text is not empty`);
      // A PDF line highlight may contain several independently extracted text spans.
      assert.ok(a.boxes.some(box => run.box[0] >= box[0] - .002 && run.box[1] >= box[1] - .002
        && run.box[2] <= box[2] + .002 && run.box[3] <= box[3] + .002),
        `${a.id}: text run is contained in a highlight box`);
    }
  }
});

test('Prohibited date windows invert satisfaction, including both inclusive bounds', () => {
  const window = {dimension: 'date', unit: 'date', operator: 'between', value: '06-15',
                  max_value: '08-31', predicate_role: 'prohibited_window'};
  for (const input of ['2026-06-15', '2026-07-20', '2026-08-31']) {
    assert.equal(valueSatisfies(window, input, 'date', 'satisfies'), false, input);
  }
  for (const input of ['2026-06-14', '2026-09-01']) {
    assert.equal(valueSatisfies(window, input, 'date', 'satisfies'), true, input);
  }
  const permitted = {...window};
  delete permitted.predicate_role;
  assert.equal(valueSatisfies(permitted, '2026-07-20'), true, 'An ordinary positive window keeps its original meaning.');
});

test('Prohibited windows do not invert searches for the stated threshold', () => {
  const window = {dimension: 'date', unit: 'date', operator: 'between', value: '06-15',
                  max_value: '08-31', predicate_role: 'prohibited_window'};
  assert.equal(valueSatisfies(window, '2026-06-15', 'date', 'threshold_eq'), true);
  assert.equal(valueSatisfies(window, '2026-06-14', 'date', 'threshold_eq'), false);
  assert.equal(valueSatisfies(window, '2026-06-01', 'date', 'threshold_gte'), true);
  assert.equal(valueSatisfies(window, '2026-07-01', 'date', 'threshold_gte'), false);
  assert.equal(valueSatisfies(window, '2026-07-01', 'date', 'threshold_lte'), true);
  assert.equal(valueSatisfies(window, '2026-06-01', 'date', 'threshold_lte'), false);
});

test('A prohibited annual window spanning New Year treats January as inside the prohibition', () => {
  const winter = {dimension: 'date', unit: 'date', operator: 'between', value: '11-01',
                  max_value: '02-15', predicate_role: 'prohibited_window'};
  assert.equal(valueSatisfies(winter, '2027-01-10'), false);
  assert.equal(valueSatisfies(winter, '2027-02-15'), false);
  assert.equal(valueSatisfies(winter, '2027-02-16'), true);
  assert.equal(valueSatisfies(winter, '2026-11-01', 'date', 'threshold_eq'), true);
});

test('Metric lengths and exact time units convert in both directions', () => {
  assert.equal(convertUnit(150, 'cm', 'm'), 1.5);
  assert.equal(convertUnit(1.5, 'm', 'cm'), 150);
  assert.equal(convertUnit(2, 'week', 'day'), 14);
  assert.equal(convertUnit(14, 'day', 'week'), 2);
  assert.equal(convertUnit(2, 'day', 'hour'), 48);
  assert.equal(valueSatisfies({dimension: 'length', operator: 'gte', value: 1.5, unit: 'm'}, 150, 'cm'), true);
  assert.equal(valueSatisfies({dimension: 'duration', operator: 'gte', value: 14, unit: 'day'}, 1, 'week'), false);
  assert.equal(valueSatisfies({dimension: 'duration', operator: 'gte', value: 14, unit: 'day'}, 2, 'week'), true);
});

test('Biological equivalents, calendar periods and unrelated dimensions never receive guessed conversions', () => {
  for (const [from, to] of [['gv', 'rgv'], ['rgv', 'gv'], ['gv/ha', 'rgv/ha'],
                          ['gv', 'head'], ['rgv', 'head'], ['head/ha', 'head'],
                          ['month', 'day'], ['year', 'week'], ['cm', 'm2']]) {
    assert.equal(convertUnit(12, from, to), null, `${from} -> ${to}`);
  }
});

test('Numeric matching follows fact.applies_to for included and excluded measure codes', () => {
  const included = quantityRequirement({applies_to: {measure_codes: ['F22', 'F23']}});
  const rule = {dimension: 'animal_count', unit: 'head', animal: 'goat', value: 12};
  assert.equal(matchingRequirements(fixtureMeasure('F22', included), rule).length, 1);
  assert.equal(matchingRequirements(fixtureMeasure('F26', included), rule).length, 0);
  const excluded = quantityRequirement({applies_to: {measure_codes: ['F22', 'F26'], excluded_measure_codes: ['F26']}});
  assert.equal(matchingRequirements(fixtureMeasure('F26', excluded), rule).length, 0);
  assert.equal(matchingRequirements(fixtureMeasure('F22', excluded), rule).length, 1);
});

test('A combined displayed measure code does not override exclusions applying to every represented code', () => {
  const r = quantityRequirement({applies_to: {excluded_measure_codes: ['H24', 'F24']}});
  const rule = {dimension: 'animal_count', unit: 'head', animal: 'goat', value: 12};
  assert.equal(matchingRequirements(fixtureMeasure('H24/F24', r), rule).length, 0);
  const oneAllowed = quantityRequirement({applies_to: {measure_codes: ['F24'], excluded_measure_codes: ['H24']}});
  assert.equal(matchingRequirements(fixtureMeasure('H24/F24', oneAllowed), rule).length, 1);
});

test('Numeric filters distinguish permission and prohibition through their authoritative fact', () => {
  const r = quantityRequirement({modality: 'permission'});
  const m = fixtureMeasure('F22', r);
  const rule = {dimension: 'animal_count', unit: 'head', animal: 'goat', value: 12};
  assert.equal(matchingRequirements(m, {...rule, modality: 'permission'}).length, 1);
  assert.equal(matchingRequirements(m, {...rule, modality: 'prohibition'}).length, 0);
});

test('Animal-only filters still honour the requested modality', () => {
  const m = fixtureMeasure('F22', quantityRequirement({modality: 'permission'}));
  const rule = {animal: 'goat', value: ''};
  assert.equal(matchingRequirements(m, {...rule, modality: 'permission'}).length, 1);
  assert.equal(matchingRequirements(m, {...rule, modality: 'prohibition'}).length, 0);
});

test('Animal-only filters with modality do not leak a fact scoped to another measure', () => {
  const m = fixtureMeasure('F26', quantityRequirement({modality: 'obligation', applies_to: {measure_codes: ['F22']}}));
  assert.equal(matchingRequirements(m, {animal: 'goat', value: '', modality: 'obligation'}).length, 0);
});
