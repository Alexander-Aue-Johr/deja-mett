/** V8 actual app rendering/event handlers in a DOM fixture; no native browser claim. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import * as model from '../web/js/model.js';
import * as locator from '../web/js/detail-locator.js';
import * as csv from '../web/js/csv-export.js';

const read = path => JSON.parse(fs.readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const input = read('web/data/catalog.json');
for (const field of ['requirements','vocabularies','classification_assertions']) input[field] = read(`data/${field}.json`);
input.measures = fs.readdirSync(new URL('../data/measures/', import.meta.url)).filter(name => name.endsWith('.json')).sort().map(name => read('data/measures/' + name));
const source = fs.readFileSync(new URL('../web/js/app.js', import.meta.url), 'utf8').replace(/^import .*;\s*$/gm, '').replace(/^boot\(\);\s*$/gm, '');
const listeners = new Map(), nodes = new Map(), downloads = [], csvCalls = [], blobs = [];
function node(name) {
  if (!nodes.has(name)) {
    const classes = new Set();
    nodes.set(name, {
      innerHTML: '', textContent: '', disabled: false, style: {},
      addEventListener(type, callback) {if (name === 'app') listeners.set(type, callback);},
      classList: {add(...names) {names.forEach(x => classes.add(x));}, remove(...names) {names.forEach(x => classes.delete(x));}, contains(x) {return classes.has(x);}},
      querySelector() {return null;}, querySelectorAll() {return [];},
      focus() {}, scrollIntoView() {}, scrollTo() {}, setAttribute() {}, remove() {}, appendChild() {},
      click() {if (name.startsWith('anchor')) downloads.push({href: this.href, download: this.download});},
    });
  }
  return nodes.get(name);
}
const browserLocation = {hash: '#measures'};
const context = vm.createContext({
  ...model, ...locator, ...csv, h: model.escapeHTML, URLSearchParams, Blob, console,
  measuresToCSV(rows, catalogue) {csvCalls.push(rows.map(m => m.id)); return csv.measuresToCSV(rows, catalogue);},
  URL: {createObjectURL(blob) {blobs.push(blob); return 'blob:qa-' + blobs.length;}, revokeObjectURL() {}},
  setTimeout() {return 1;}, clearTimeout() {}, catalogInput: input,
  document: {getElementById: node, body: node('body'), createElement(tag) {return node('anchor-' + downloads.length);},
    querySelector(selector) {return ['.combo-filters','.filter-panel','[data-filter="edition"]'].includes(selector) ? node(selector) : null;}},
  window: {addEventListener() {}, scrollTo() {}}, location: browserLocation,
  history: {replaceState(_a, _b, hash) {browserLocation.hash = hash;}},
});
vm.runInContext(source + `\n
data=prepareCatalogue(catalogInput); detailIndex=createDetailIndex(data);
globalThis.ui={
 set(name,state={}){
  route={name,params:filterParams({...defaults(),...state})};
  if(name==='combinations')combo={...defaults(),region:'BY',period:'p2023',view:'matrix',measure:'',...state};
  else filters={...defaults(),...state};
  comboSelection=null;page=1;
 },
 get(){return activeFilters();},
 panel(){return filtersHTML(route.name);},
 facets(scheme){return classificationFacetsHTML(scheme);},
 ids(){return filterMeasures(allLive(),activeFilters()).map(m=>m.id).sort();},
 comboIds(){return comboMeasures().map(m=>m.id).sort();},
 setPage(value){page=value;},
 focus(id){combo.measure=id;},
 setPair(ids){comboSelection=ids;},
 pair(){return comboSelection;},
 renderResults,renderComboBody,updateInput,readFilters,
 write(){route.name==='combinations'?writeCombo():writeFilters();},
 details(id){return classificationsHTML(data.byId.get(id));},
 locate(mid,field){return detailIndex.get(mid,field);},
};`, context);
const ui = context.ui;
const plain = value => JSON.parse(JSON.stringify(value));
const ids = value => [...value].sort();
const select = (html, attr, key) => html.match(new RegExp(`<select\\b[^>]*${attr}="${key}"[^>]*>[\\s\\S]*?<\\/select>`))?.[0] || '';
const values = html => [...html.matchAll(/<option value="([^"]*)"[^>]*>/g)].map(match => match[1]);

function click(action) {
  const target = {dataset: {action}, closest(selector) {return ['[data-action]','button'].includes(selector) ? this : null;}};
  listeners.get('click')({target, preventDefault() {}});
}
function change(field, value, scheme = null) {
  const dataset = scheme ? {classScheme: scheme, classFacet: field} : {filter: field};
  const attribute = scheme ? 'data-class-facet' : 'data-filter';
  const target = {dataset, value, tagName: 'SELECT', type: '', matches(selector) {return selector === '[' + attribute + ']';}, closest() {return null;}};
  ui.updateInput({target, type: 'change'});
}

test('Both views keep every previous filter and expose the three requested system names', () => {
  const fields = ['edition','capri','jrc','jrc_csp','classStatus','payKind','payBasis','payUnit','payPeriod','payMin','payMax','reviewStatus'];
  for (const route of ['measures','combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023'});
    const html = ui.panel();
    for (const field of fields) assert.ok(html.includes(`data-filter="${field}"`), route + ':' + field);
    for (const label of ['CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien']) assert.ok(html.includes(label), label);
    assert.match(html, /data-action="add-rule"/);
    assert.doesNotMatch(html, /data-class-facets=/, 'Additional controls appear after choosing a code');
  }
});

test('Selecting G24 opens evidence-backed facets and selecting Verbot reaches the 19 actual measures', () => {
  for (const route of ['measures','combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023'});
    change('jrc', 'jrc:G24');
    const html = ui.facets('jrc');
    assert.match(html, /data-class-facets="jrc"/);
    assert.ok(values(select(html, 'data-class-facet', 'modality')).includes('prohibition'));
    assert.ok(!values(select(html, 'data-class-facet', 'modality')).includes('obligation'));
    assert.ok(!select(html, 'data-class-facet', 'method'), 'No reseeding method is invented where none is recorded');
    change('modality', 'prohibition', 'jrc');
    assert.equal(ui.ids().length, 19);
    if (route === 'combinations') assert.deepEqual(ids(ui.comboIds()), ids(ui.ids()));
  }
});

test('Classification facet state and old condition connectors round-trip together on both routes', () => {
  for (const route of ['measures','combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023', jrc: 'jrc:G24', jrc_csp: 'jrc-csp:GRAS', payUnit: 'ha',
      classFacets: {jrc: {modality: 'prohibition'}}, rules: [{animal: 'goat'}, {dimension: 'date', connector: 'or'}]});
    ui.write();
    const params = new URLSearchParams(browserLocation.hash.split('?')[1]);
    const restored = plain(ui.readFilters(params));
    assert.equal(restored.jrc, 'jrc:G24');
    assert.equal(restored.jrc_csp, 'jrc-csp:GRAS');
    assert.equal(restored.classFacets.jrc.modality, 'prohibition');
    assert.equal(restored.rules[1].connector, 'or');
    assert.equal(restored.payUnit, 'ha');
    assert.ok(browserLocation.hash.startsWith('#' + route));
  }
});

test('Changing a classification code clears only that system’s old facets', () => {
  ui.set('measures', {jrc: 'jrc:G24', jrc_csp: 'jrc-csp:GRAS', classFacets: {jrc: {modality: 'prohibition'}, jrc_csp: {object: 'grassland'}}, rules: [{animal: 'goat'}]});
  change('jrc', 'jrc:G11');
  const current = plain(ui.get());
  assert.ok(!Object.values(current.classFacets.jrc || {}).some(Boolean));
  assert.equal(current.classFacets.jrc_csp.object, 'grassland');
  assert.equal(current.rules[0].animal, 'goat');
});

test('Legacy URLs without a selected code cannot activate hidden facets and malformed JSON does not break filtering', () => {
  const hidden = new URLSearchParams({classFacets: JSON.stringify({jrc: {modality: 'prohibition'}}), region: 'NW'});
  const parsed = plain(ui.readFilters(hidden));
  assert.ok(!parsed.classFacets.jrc);
  const malformed = plain(ui.readFilters(new URLSearchParams({jrc: 'jrc:G24', classFacets: '{bad json', rules: '[invalid'})));
  assert.deepEqual(malformed.classFacets, {});
  assert.deepEqual(malformed.rules, []);
  assert.equal(malformed.jrc, 'jrc:G24');
});

test('A saved unavailable facet stays visible and removable rather than silently becoming another meaning', () => {
  ui.set('measures', {jrc: 'jrc:G24', classFacets: {jrc: {modality: 'permission'}}});
  const html = ui.facets('jrc');
  assert.match(html, /value="permission" selected disabled/);
  assert.match(html, /aktuell keine Treffer/);
  assert.equal(ui.ids().length, 0);
  change('modality', '', 'jrc');
  assert.equal(ui.ids().length, 19);
});

test('New facets filter both matrix axes and clear a hidden focus/pair', () => {
  ui.set('combinations', {region: 'NW', period: 'p2023'});
  ui.focus('nw-2023-aum-a'); ui.setPair(['nw-2023-aum-a','nw-2023-aum-b']);
  change('jrc', 'jrc:G24'); change('modality', 'prohibition', 'jrc');
  assert.equal(ui.get().measure, '');
  assert.equal(ui.pair(), null);
  ui.renderComboBody();
  const html = node('combo-body').innerHTML;
  const rows = [...html.matchAll(/<th scope="row">[\s\S]*?href="#measure\?id=([^"&]+)"/g)].map(m => decodeURIComponent(m[1])).sort();
  const columns = [...html.matchAll(/<th scope="col">[\s\S]*?href="#measure\?id=([^"&]+)"/g)].map(m => decodeURIComponent(m[1])).sort();
  assert.deepEqual(rows, ids(ui.ids()));
  assert.deepEqual(columns, ids(ui.ids()));
});

test('The CSV button exports all 453 unfiltered measures even while a later results page is shown', async () => {
  ui.set('measures'); ui.setPage(2); ui.renderResults();
  assert.match(node('catalogue-results').innerHTML, /data-action="export-csv"/);
  assert.ok((node('catalogue-results').innerHTML.match(/class="measure-title"/g) || []).length < 453);
  click('export-csv');
  assert.equal(csvCalls.at(-1).length, 453);
  assert.deepEqual([...csvCalls.at(-1)].sort(), ids(ui.ids()));
  assert.ok(downloads.at(-1).download.endsWith('.csv'));
  assert.equal(Buffer.from(await blobs.at(-1).arrayBuffer()).subarray(0, 3).toString('hex'), 'efbbbf', 'Check encoded bytes: Blob.text() intentionally removes the BOM');
});

test('Combination CSV exports the complete filtered set even when the matrix shows one focus row', () => {
  ui.set('combinations', {region: 'NW', period: 'p2023', jrc: 'jrc:G24', classFacets: {jrc: {modality: 'prohibition'}}});
  ui.focus('nw-2023-vns-5121'); ui.renderComboBody();
  assert.match(node('combo-body').innerHTML, /data-action="export-csv"/);
  click('export-csv');
  assert.equal(csvCalls.at(-1).length, 19);
  assert.deepEqual([...csvCalls.at(-1)].sort(), ids(ui.comboIds()));
});

test('Classification detail cards distinguish the systems and keep source/JSON navigation on new G24 evidence', () => {
  const html = ui.details('nw-2023-vns-5121');
  for (const name of ['CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien']) assert.ok(html.includes(name), name);
  assert.match(html, /G24/);
  assert.match(html, /Verbot/);
  const anchors = [...html.matchAll(/data-detail-anchor="([^"]+)"/g)].map(m => m[1]);
  assert.equal(new Set(anchors).size, anchors.length, 'No CAPRI/JRC-CSP or evidence anchor collisions');
  const newAnchors = anchors.filter(anchor => ui.locate('nw-2023-vns-5121', anchor)?.file === 'data/classification_assertions.json');
  assert.ok(newAnchors.length > 0, 'Evidence points into the new canonical assertion file');
  for (const anchor of newAnchors) {
    const descriptor = ui.locate('nw-2023-vns-5121', anchor);
    assert.ok(descriptor.refs.length > 0);
    assert.ok(html.includes(`data-json-field="${anchor}"`) || html.includes(`data-field="${anchor}"`), anchor);
  }
});
