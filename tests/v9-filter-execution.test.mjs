/** Original app event regressions; the DOM is explicitly a fixture, not a browser. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {filterMeasures, normalizeRule} from '../web/js/model.js';
import {createFilterHarness} from './helpers/filter-harness.mjs';

const input = JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json', import.meta.url), 'utf8'));
const h = await createFilterHarness({catalogue: input});
const live = h.catalogue.measures.filter(m => !['placeholder', 'external'].includes(m.status));
const ids = rows => rows.map(row => row.id).sort();

test('Original Tierart events normalize German and English names and OR combines full result lists', () => {
  h.setRoute('measures');h.reset();
  h.addAnimal('Ziege');
  const goats = h.ids();
  h.addAnimal('sheep', 'or');
  const actual = h.ids(), state = h.state();
  assert.equal(state.rules[0].animal, 'goat');
  assert.equal(state.rules[1].animal, 'sheep');
  assert.equal(state.rules[1].connector, 'or');
  assert.equal(state.rules[0].dimension, '');
  assert.equal(state.rules[1].dimension, '');
  h.reset();h.addAnimal('Schaf');
  const sheep = h.ids();
  assert.deepEqual(actual, [...new Set([...goats, ...sheep])].sort());
  assert.deepEqual(h.renderedIds(), sheep, 'Every rendered results page belongs to the same full query');
});

test('Reset between Tierart and JRC-CSP genuinely removes the old query, including URL state', () => {
  h.setRoute('measures');h.reset();h.addAnimal('goat');h.addAnimal('sheep', 'or');
  h.change('filter', 'jrc', 'jrc:G24');
  h.classificationFacet('jrc', 'modality', 'prohibition');
  h.change('filter', 'payMin', '999999999');
  assert.equal(h.ids().length, 0);
  h.reset();
  const state = h.state();
  assert.deepEqual(state.rules, []);
  assert.deepEqual(state.classFacets, {});
  assert.equal(state.payMin, '');
  for (const key of ['capri', 'jrc', 'jrc_csp', 'region', 'period']) assert.equal(state[key], '');
  assert.equal(h.hash(), '#measures');
  assert.deepEqual(h.ids(), ids(live));
  h.change('filter', 'jrc_csp', 'jrc-csp:SHGT');
  assert.deepEqual(h.ids(), ids(filterMeasures(live, {jrc_csp: 'jrc-csp:SHGT'})));
  assert.deepEqual(h.renderedIds(), h.ids());
  assert.deepEqual(h.state().rules, []);
  assert.ok(!new URLSearchParams(h.hash().split('?')[1]).has('rules'));
});

test('Fresh URL restoration and sequential reset/select operations produce the same CSP and CAPRI lists', () => {
  for (const [scheme, code] of [['jrc_csp', 'jrc-csp:SHGT'], ['jrc_csp', 'jrc-csp:OCAT'],
    ['capri', 'capri:regio_row:SHEP'], ['capri', 'capri:regio_row:GOAT'], ['capri', 'capri:regio_row:EUQI']]) {
    h.setRoute('measures');h.addAnimal('goat');h.reset();h.change('filter', scheme, code);
    const sequence = h.ids();
    h.setRoute('measures', new URLSearchParams({[scheme]: code}).toString());
    assert.deepEqual(h.ids(), sequence, code);
    assert.deepEqual(h.renderedIds(), sequence, code + ': all pages');
  }
});

test('Combination reset retains only its regional/period context and clears semantic/classification narrowing', () => {
  h.setRoute('combinations', new URLSearchParams({region: 'BY', period: 'p2023'}).toString());
  h.addAnimal('goat');h.addAnimal('sheep', 'or');
  h.change('filter', 'jrc_csp', 'jrc-csp:SHGT');
  h.classificationFacet('jrc_csp', 'species', 'species:goat');
  h.reset();
  const state = h.state(), params = new URLSearchParams(h.hash().split('?')[1]);
  assert.equal(state.region, 'BY');
  assert.equal(state.period, 'p2023');
  assert.deepEqual(state.rules, []);
  assert.deepEqual(state.classFacets, {});
  assert.equal(state.jrc_csp, '');
  assert.ok(!params.has('rules') && !params.has('classFacets') && !params.has('jrc_csp'));
  assert.deepEqual(h.comboIds(), ids(filterMeasures(live, {region: 'BY', period: 'p2023'})));
  h.change('filter', 'capri', 'capri:regio_row:GOAT');
  assert.deepEqual(h.comboIds(), ids(filterMeasures(live, {region: 'BY', period: 'p2023', capri: 'capri:regio_row:GOAT'})));
});

test('A source-level Tierart observation cannot satisfy an invented numeric minimum', () => {
  // This protects metadata-only source mentions while catalogue corrections remain data-driven.
  const synthetic = {...live[0], id: 'qa-animal-metadata-only', requirements: [],
    animal_types: ['sheep'], animal_source_refs: {sheep: ['qa-source']}};
  assert.equal(filterMeasures([synthetic], {rules: [normalizeRule({animal: 'Schaf'})]}).length, 1);
  assert.equal(filterMeasures([synthetic], {rules: [normalizeRule({animal: 'Schaf', dimension: 'animal_count', unit: 'head', value: '12'})]}).length, 0);
});
