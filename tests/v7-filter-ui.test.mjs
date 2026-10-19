import {hierarchyGlyph,TaxonomyDialogFixture} from './helpers/taxonomy-fixture.mjs';
/** Actual app producers/handlers with a tiny DOM fixture; no browser layout simulation. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import * as model from '../web/js/model.js';
import * as locator from '../web/js/detail-locator.js';
import * as classificationConfig from '../web/js/classification-model.js';
import * as factSegments from '../web/js/fact-segments.js';
import * as taxonomyLabels from '../web/js/taxonomy-labels.js';
import * as animalControls from '../web/js/animal-controls.js';
import * as animalModel from '../web/js/animal-model.js';

const input = JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json', import.meta.url), 'utf8'));
input.vocabularies = JSON.parse(fs.readFileSync(new URL('../data/vocabularies.json', import.meta.url), 'utf8'));
input.requirements = JSON.parse(fs.readFileSync(new URL('../data/requirements.json', import.meta.url), 'utf8'));
const source = fs.readFileSync(new URL('../web/js/app.js', import.meta.url), 'utf8')
  .replace(/^import .*;\s*$/gm, '').replace(/^boot\(\);\s*$/gm, '');
const listeners = new Map(), nodes = new Map();
function node(name) {
  if (!nodes.has(name)) {
    const classes = new Set();
    nodes.set(name, {
      innerHTML: '', textContent: '', disabled: false,
      addEventListener(type, callback) { if (name === 'app') listeners.set(type, callback); },
      classList: {add(...x) {x.forEach(v => classes.add(v));}, remove(...x) {x.forEach(v => classes.delete(v));}, contains(x) {return classes.has(x);}},
      querySelector() {return null;}, querySelectorAll() {return [];}, focus() {}, scrollIntoView() {}, scrollTo() {}, setAttribute() {},
    });
  }
  return nodes.get(name);
}
const browserLocation = {hash: '#measures'};
const historyURLs = [];
const context = vm.createContext({hierarchyGlyph,TaxonomyDialog:TaxonomyDialogFixture,
  ...model, ...locator, ...classificationConfig, ...factSegments, ...taxonomyLabels, ...animalModel, ...animalControls, h: model.escapeHTML, URLSearchParams, console,
  setTimeout() {return 1;}, clearTimeout() {}, catalogInput: input,
  document: {getElementById: node, querySelectorAll() {return [];}, querySelector(selector) {
    return ['.combo-filters', '.filter-panel', '[data-filter="edition"]'].includes(selector) ? node(selector) : null;
  }},
  window: {addEventListener() {}, scrollTo() {}}, location: browserLocation,
  history: {replaceState(_state, _title, url) {browserLocation.hash = url; historyURLs.push(url);}},
});
vm.runInContext(source + `\n
data=prepareCatalogue(catalogInput); detailIndex=createDetailIndex(data);
globalThis.ui={
  set(name,state={}){
    route={name,params:filterParams({...defaults(),...state})};
    if(name==='combinations')combo={...defaults(),region:'BY',period:'p2023',view:'matrix',measure:'',...state};
    else filters={...defaults(),...state};
    comboSelection=null;
  },
  get(){return activeFilters();},
  route(){return {name:route.name,params:route.params.toString()};},
  panel(){return filtersHTML(route.name);},
  rulesHTML(){return semanticRulesHTML();},
  scopeIds(){return ruleScopeMeasures().map(m=>m.id).sort();},
  comboIds(){return comboMeasures().map(m=>m.id).sort();},
  resultsIds(){return filterMeasures(allLive(),activeFilters()).map(m=>m.id).sort();},
  renderComboBody, updateInput, readFilters,
  comboSelect(pair,focus){comboSelection=pair;combo.measure=focus;},
  selectedPair(){return comboSelection;},
  write(){route.name==='combinations'?writeCombo():writeFilters();},
  rebuild(){route.name==='combinations'?renderCombinations():renderMeasures();},
};`, context);
const ui = context.ui;
const plain = value => JSON.parse(JSON.stringify(value));
const selectedIds = value => [...value].sort();
const select = (html, attr, field) => html.match(new RegExp(`<select\\b[^>]*${attr}="${field}"[^>]*>[\\s\\S]*?<\\/select>`))?.[0] || '';
const values = html => [...html.matchAll(/<option value="([^"]*)"[^>]*>/g)].map(m => m[1]);

function click(kind, value) {
  const dataKey = {action: 'action', connector: 'ruleConnector', remove: 'removeRule'}[kind];
  const selector = {action: '[data-action]', connector: '[data-rule-connector]', remove: '[data-remove-rule]'}[kind];
  const target = {dataset: {[dataKey]: String(value)}, closest(query) {return query === selector || query === 'button' ? this : null;}};
  listeners.get('click')({target, preventDefault() {}});
}
function change(attribute, field, value, index = 0) {
  const target = {
    dataset: {[attribute]: field}, value, tagName: 'SELECT', type: '',
    matches(selector) {return selector === `[data-${attribute}]`;},
    closest(selector) {return selector === '[data-rule-index]' ? {dataset: {ruleIndex: String(index)}} : null;},
  };
  ui.updateInput({target, type: 'change'});
}

test('Both routes expose the same classification, premium and review filters', () => {
  const fields = ['edition', 'capri', 'jrc', 'classStatus', 'payKind', 'payBasis', 'payUnit', 'payPeriod', 'payMin', 'payMax', 'reviewStatus'];
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'BY', period: 'p2023'});
    const html = ui.panel();
    for (const field of fields) assert.ok(html.includes(`data-filter="${field}"`), `${route}: ${field}`);
    assert.match(html, /data-action="add-rule"/);
  }
});

test('Add condition handler creates a blank, neutral rule on both routes', () => {
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023'});
    const before = selectedIds(ui.resultsIds());
    click('action', 'add-rule');
    const state = plain(ui.get());
    assert.equal(state.rules.length, 1, route);
    assert.equal(state.rules[0].dimension, '');
    assert.equal(state.rules[0].unit, '');
    assert.equal(state.rules[0].animal, '');
    assert.deepEqual(selectedIds(ui.resultsIds()), before);
    const html = node('semantic-rules').innerHTML;
    assert.match(select(html, 'data-rule', 'dimension'), /<option value="">Alle Merkmale<\/option>/);
    assert.ok(html.indexOf('data-rule="modality"') < html.indexOf('data-rule="dimension"'));
    assert.ok(browserLocation.hash.startsWith('#' + route));
  }
});

test('Connector click, source-specific context and advanced filters round-trip through each URL', () => {
  const first = {dimension: 'action', context: '@exact:Spezielle Mähtechnik auch beim Zusatzschnitt verwenden'};
  const second = {animal: 'goat', connector: 'and'};
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'BY', period: 'p2023', payUnit: 'ha', capri: '', rules: [first, second]});
    click('connector', 1);
    assert.equal(ui.get().rules[1].connector, 'or');
    const params = new URLSearchParams(browserLocation.hash.split('?')[1]);
    const parsed = plain(ui.readFilters(params));
    assert.equal(parsed.rules[0].context, first.context);
    assert.equal(parsed.rules[1].connector, 'or');
    assert.equal(parsed.payUnit, 'ha');
    assert.equal(params.get('region'), 'BY');
    assert.ok(node('semantic-rules').innerHTML.includes('data-rule-connector="1"'));
    click('connector', 1);
    assert.equal(ui.get().rules[1].connector, 'and');
  }
});

test('An empty OR row cannot introduce a displayed alternative that the query ignores', () => {
  ui.set('measures', {rules: [{context: 'Schnittzeitpunkt'}, {connector: 'or'}, {animal: 'goat', connector: 'and'}]});
  const html = ui.rulesHTML();
  assert.match(html, /1 UND 3/);
  assert.doesNotMatch(html, /aria-label="Alternative 2"/);
  assert.doesNotMatch(html, /data-rule-connector="1"/);
  assert.match(html, /data-rule-connector="2"/);
});

test('Combination matrix and rule list use exactly the advanced-filtered measure set', () => {
  ui.set('combinations', {region: 'BY', period: 'p2023', program: 'VNP', payUnit: 'ha', rules: [{dimension: 'date'}]});
  const expected = selectedIds(ui.resultsIds());
  assert.ok(expected.length > 1 && expected.length < input.measures.length);
  assert.deepEqual(selectedIds(ui.comboIds()), expected);
  ui.renderComboBody();
  const html = node('combo-body').innerHTML;
  const columns = [...html.matchAll(/<th scope="col">[\s\S]*?href="#measure\?id=([^"&]+)"/g)].map(m => decodeURIComponent(m[1])).sort();
  const rows = [...html.matchAll(/<th scope="row">[\s\S]*?href="#measure\?id=([^"&]+)"/g)].map(m => decodeURIComponent(m[1])).sort();
  assert.deepEqual(columns, expected);
  assert.deepEqual(rows, expected);
  ui.get().view = 'list';
  ui.renderComboBody();
  const list = node('combo-body').innerHTML;
  const pairs = [...list.matchAll(/data-pair="([^,"]+),([^"]+)"/g)].map(m => m.slice(1));
  assert.ok(pairs.length > 0);
  for (const pair of pairs) assert.ok(pair.every(id => expected.includes(id)), pair.join(' / '));
});

test('Advanced filtering clears a hidden combination focus and hidden inspector pair', () => {
  ui.set('combinations', {region: 'BY', period: 'p2023'});
  ui.comboSelect(['by-2023-d19', 'by-2023-d21'], 'by-2023-d19');
  change('filter', 'payMin', '999999');
  assert.equal(ui.comboIds().length, 0);
  assert.equal(ui.get().measure, '');
  assert.equal(ui.selectedPair(), null);
  const params = new URLSearchParams(browserLocation.hash.split('?')[1]);
  assert.equal(params.has('measure'), false);
  assert.equal(params.has('pair'), false);
});

test('Bedeutung is rendered before Bezug and changing it removes stale exact context', () => {
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'BY', period: 'p2023', rules: [{dimension: 'action', modality: 'obligation', context: '@exact:Spezielle Mähtechnik auch beim Zusatzschnitt verwenden'}]});
    const before = ui.rulesHTML();
    assert.ok(before.indexOf('data-rule="modality"') < before.indexOf('data-rule="topic"'));
    change('rule', 'modality', 'prohibition');
    assert.equal(ui.get().rules[0].context, '');
    assert.equal(ui.get().rules[0].modality, 'prohibition');
    assert.doesNotMatch(node('semantic-rules').innerHTML, /selected disabled>Spezielle Mähtechnik auch beim Zusatzschnitt verwenden/);
  }
});

test('A second OR branch can expand beyond the measures already matching the first row', () => {
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'BY', period: 'p2023', rules: [{animal: 'goat'}]});
    const filtered = selectedIds(ui.resultsIds());
    const base = selectedIds(ui.scopeIds());
    assert.ok(base.length > filtered.length);
    assert.ok(base.includes('by-2023-g41'), 'Pond evidence remains available to a possible alternative');
    ui.get().rules.push({...model.createRule(), animal: 'fish', connector: 'or'});
    assert.ok(ui.resultsIds().includes('by-2023-g41'));
  }
});

test('Removing first condition leaves the remaining expression and URL coherent', () => {
  ui.set('combinations', {region: 'BY', period: 'p2023', rules: [{animal: 'goat'}, {animal: 'fish', connector: 'or'}]});
  click('remove', 0);
  assert.equal(ui.get().rules.length, 1);
  assert.equal(ui.get().rules[0].animal, 'fish');
  assert.equal(ui.get().rules[0].connector, 'and');
  assert.doesNotMatch(node('semantic-rules').innerHTML, /data-rule-connector/);
  assert.equal(JSON.parse(new URLSearchParams(browserLocation.hash.split('?')[1]).get('rules')).length, 1);
});

test('Example/reset handlers retain their just-written state when the route is rebuilt', () => {
  for (const route of ['measures', 'combinations']) {
    ui.set(route, {region: 'BY', period: 'p2023', rules: [{animal: 'goat'}]});
    click('action', 'example');
    assert.equal(ui.get().rules[0].value, '12');
    assert.equal(ui.get().rules[0].dimension, 'animal_count');
    ui.rebuild();
    assert.equal(ui.get().rules[0].value, '12');
    assert.equal(ui.get().rules[0].dimension, 'animal_count');
    click('action', 'reset-filters');
    assert.equal(ui.get().rules.length, 0);
    assert.equal(new URLSearchParams(browserLocation.hash.split('?')[1]).has('rules'), false);
    assert.ok(browserLocation.hash.startsWith('#' + route));
  }
});

test('Recurring and invalid stored dates remain visible instead of becoming an empty native date field', () => {
  for (const route of ['measures', 'combinations']) {
    for (const [rule, type] of [
      [{dimension: 'date', value: '08-01'}, 'text'],
      [{dimension: 'date', value: '2026-02-30'}, 'text'],
      [{dimension: 'date', value: '2026-08-01'}, 'date'],
      [{dimension: '', unit: 'date', value: '08-01'}, 'text'],
    ]) {
      ui.set(route, {region: 'BY', period: 'p2023', rules: [rule]});
      const html = ui.rulesHTML();
      const valueInput = html.match(/<input\b[^>]*data-rule="value"[^>]*>/)?.[0] || '';
      assert.match(valueInput, new RegExp(`type="${type}"`), `${route}: ${rule.value}`);
      assert.ok(valueInput.includes(`value="${rule.value}"`));
      assert.equal(ui.get().rules[0].value, rule.value, 'Rendering does not rewrite the query with an invented year');
      if (type === 'text') assert.match(valueInput, /inputmode="text"/);
    }
  }
});

test('An unavailable saved dimension is disclosed using its German name rather than raw snake case', () => {
  ui.set('measures', {region: 'SH', rules: [{dimension: 'legal_penalty_amount'}]});
  const html = ui.rulesHTML();
  const dropdown = select(html, 'data-rule', 'dimension');
  const staleLabel = dropdown.match(/<option value="[^"]+" selected disabled>([^<]+)<\/option>/)?.[1] || '';
  assert.match(staleLabel, /aktuell keine Treffer/);
  assert.match(staleLabel, /Geldbuße|Geldstrafe|Bußgeld/i);
  assert.doesNotMatch(staleLabel, /legal_penalty_amount|_/);
});
