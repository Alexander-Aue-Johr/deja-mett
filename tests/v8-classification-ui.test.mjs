import {hierarchyGlyph,TaxonomyDialogFixture} from './helpers/taxonomy-fixture.mjs';
/** Original app rendering/event handlers, with the V10 checkbox and hierarchy
 * contract. DOM fixture; this does not claim native visual browser coverage. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import * as model from '../web/js/model.js';
import * as locator from '../web/js/detail-locator.js';
import * as csv from '../web/js/csv-export.js';
import * as factSegments from '../web/js/fact-segments.js';
import * as taxonomyLabels from '../web/js/taxonomy-labels.js';
import * as animalControls from '../web/js/animal-controls.js';
import * as animalModel from '../web/js/animal-model.js';

const read = path => JSON.parse(fs.readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const input = read('web/data/catalog.json');
for (const field of ['requirements','vocabularies','classification_assertions','classification_filter_policy']) input[field] = read(`data/${field}.json`);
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
const context = vm.createContext({hierarchyGlyph,TaxonomyDialog:TaxonomyDialogFixture,
  ...model, ...locator, ...csv, ...factSegments, ...taxonomyLabels, ...animalModel, ...animalControls, h: model.escapeHTML, URLSearchParams, Blob, console,
  measuresToCSV(rows, catalogue) {csvCalls.push(rows.map(m => m.id)); return csv.measuresToCSV(rows, catalogue);},
  URL: {createObjectURL(blob) {blobs.push(blob); return 'blob:qa-' + blobs.length;}, revokeObjectURL() {}},
  setTimeout() {return 1;}, clearTimeout() {}, catalogInput: input,
  document: {getElementById: node, body: node('body'), createElement(tag) {return node('anchor-' + downloads.length);},
    querySelectorAll() {return [];},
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
function change(field, value, scheme = null, checked = true) {
  const dataset = scheme ? {classScheme: scheme, classFacet: field} : {filter: field};
  const attribute = scheme ? 'data-class-facet' : 'data-filter';
  const target = {dataset, value, tagName: scheme?'INPUT':'SELECT', type: scheme?'checkbox':'', checked, matches(selector) {return selector === '[' + attribute + ']';}, closest() {return null;}};
  ui.updateInput({target, type: 'change'});
}
function hierarchy(value){
  ui.updateInput({type:'change',target:{dataset:{classHierarchy:'jrc'},value,type:'radio',checked:true,
    matches(selector){return selector==='[data-class-hierarchy]';},closest(){return null;}}});
}
function clearFacet(scheme,field){
  const target={dataset:{classScheme:scheme,clearClassFacet:field},closest(selector){return selector==='[data-clear-class-facet]'?this:null;}};
  listeners.get('click')({target,preventDefault(){}});
}

test('Both views keep every previous filter and expose all four classification systems', () => {
  const fields = ['edition','capri','jrc','jrc_csp','eurostat_animals','classStatus','payKind','payBasis','payUnit','payPeriod','payMin','payMax','reviewStatus'];
  for (const route of ['measures','combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023'});
    const html = ui.panel();
    for (const field of fields) assert.ok(html.includes(`data-filter="${field}"`), route + ':' + field);
    for (const label of ['CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien','Eurostat – Tierkategorien']) assert.ok(html.includes(label), label);
    assert.match(html, /data-action="add-rule"/);
    for(const scheme of ['capri','jrc','jrc_csp'])assert.match(html,new RegExp('data-class-facets="'+scheme+'"'),'shared context filters can be selected before a code');
    assert.match(html, /data-animal-view="all"/, 'Animal role views can search mentions without selecting an individual class');
  }
});

test('Selecting G24 retains the 19 actual bans without generating a useless subfilter', () => {
  for (const route of ['measures','combinations']) {
    ui.set(route, {region: 'NW', period: 'p2023'});
    change('jrc', 'jrc:G24');
    const html = ui.facets('jrc');
    assert.doesNotMatch(html, /data-class-facet=/);
    assert.equal(html,'','All 19 sources concern the same ban; no source-backed procedure subdivision exists');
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
    assert.deepEqual(restored.classFacets.jrc.modality, ['prohibition']);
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
  assert.deepEqual(current.classFacets.jrc_csp.object, ['grassland']);
  assert.equal(current.rules[0].animal, 'goat');
});

test('Code-less context searches remain visible and malformed JSON does not break filtering', () => {
  const hidden = new URLSearchParams({classFacets: JSON.stringify({jrc: {modality: 'prohibition'}}), region: 'NW'});
  const parsed = plain(ui.readFilters(hidden));
  assert.deepEqual(parsed.classFacets.jrc,{modality:['prohibition']});
  const malformed = plain(ui.readFilters(new URLSearchParams({jrc: 'jrc:G24', classFacets: '{bad json', rules: '[invalid'})));
  assert.deepEqual(malformed.classFacets, {});
  assert.deepEqual(malformed.rules, []);
  assert.equal(malformed.jrc, 'jrc:G24');
});

test('A saved unavailable facet stays visible and removable rather than silently becoming another meaning', () => {
  ui.set('measures', {region: 'NW', jrc: 'jrc:G24', classFacets: {jrc: {modality: 'permission'}}});
  const html = ui.facets('jrc');
  assert.match(html, /type="checkbox"[^>]*value="permission" checked/);
  assert.doesNotMatch(html.match(/<input[^>]*value="permission"[^>]*>/)?.[0]||'',/disabled/);
  assert.match(html,/Gespeicherte Einschränkung/);
  assert.match(html, /aktuell keine Treffer/);
  assert.equal(ui.ids().length, 0);
  change('modality', 'permission', 'jrc', false);
  assert.equal(ui.ids().length, 19);
});

test('Resolved equids and open OANI candidates retain distinct checkbox filters and their URL state',()=>{
  ui.set('measures');change('jrc_csp','jrc-csp:OANI');
  const established=ids(ui.ids());
  assert.ok(established.includes('by-2023-g31'),'Official CSP v3 examples support the explicit equid alternative');
  assert.ok(!established.includes('by-2023-r05'),'An explicit fish prohibition still does not settle the OANI boundary');
  change('contextMapping','open','jrc_csp');
  const allOpen=ids(ui.ids());assert.ok(allOpen.length>0);
  const html=ui.facets('jrc_csp');
  assert.match(html,/type="checkbox"[^>]*data-class-facet="species"[^>]*value="species:fish"/);
  assert.doesNotMatch(html,/type="checkbox"[^>]*data-class-facet="species"[^>]*value="species:horse"/,
    'Resolved equids are not still offered as open animal mappings');
  assert.doesNotMatch(html,/data-class-facet="(?:modality|temporal|exception|logic)"/);
  change('species','species:fish','jrc_csp');const fish=ids(ui.ids());
  change('species','species:camelid','jrc_csp');const combined=ids(ui.ids());
  const expected=model.filterMeasures(model.prepareCatalogue(input).measures,{jrc_csp:'jrc-csp:OANI',classFacets:{jrc_csp:{contextMapping:['open'],species:['species:fish','species:camelid']}}}).map(m=>m.id).sort();
  assert.deepEqual(combined,expected);assert.ok(combined.length>fish.length,'The separate camelid source statements extend the fish selection');
  const checked=ui.facets('jrc_csp');
  assert.match(checked,/value="species:fish" checked/);assert.match(checked,/value="species:camelid" checked/);
  ui.write();const restored=plain(ui.readFilters(new URLSearchParams(browserLocation.hash.split('?')[1])));
  assert.deepEqual(restored.classFacets.jrc_csp.species,['species:fish','species:camelid']);
  assert.deepEqual(restored.classFacets.jrc_csp.contextMapping,['open']);
  clearFacet('jrc_csp','species');assert.deepEqual(ids(ui.ids()),allOpen,'clearing species restores every currently open candidate');
  clearFacet('jrc_csp','contextMapping');assert.deepEqual(ids(ui.ids()),established,'Clearing the explicit open selection restores only established mappings');
});

test('F112 offers reviewed material exceptions and checkbox OR narrows the actual measures',()=>{
  ui.set('measures');change('jrc','jrc:F112');const allF112=ids(ui.ids());
  assert.ok(['by-2023-p12','by-2023-p22'].every(mid=>allF112.includes(mid)));
  const html=ui.facets('jrc');
  assert.match(html,/Festmist von Huf- und Klauentieren/);assert.match(html,/Keine dokumentierten Ausnahmen/);
  assert.doesNotMatch(html,/data-class-facet="(?:modality|temporal|logic)"/);
  change('exception','exception:documented:solid_manure_hoof_cloven_dcecbe32','jrc');
  const solidManure=ids(ui.ids());assert.deepEqual(solidManure,['by-2023-p12','by-2023-p22']);
  change('exception','exception:reviewed_none','jrc');
  const combined=ids(ui.ids());
  change('exception','exception:documented:solid_manure_hoof_cloven_dcecbe32','jrc',false);
  const reviewedNone=ids(ui.ids());
  assert.ok(['by-2007-z10-2012-2016','by-2007-z20-2012-2016'].every(mid=>reviewedNone.includes(mid)));
  assert.ok(['by-2007-z12-2012','by-2007-z22-2012'].every(mid=>!reviewedNone.includes(mid)));
  assert.deepEqual(combined,[...new Set([...solidManure,...reviewedNone])].sort(),'checkboxes form the union of their source-bound exception groups');
  clearFacet('jrc','exception');assert.deepEqual(ids(ui.ids()),allF112);
});

test('The first JRC subcontrol includes descendants by default and direct mode round-trips',()=>{
  ui.set('measures');change('jrc','jrc:P21X');
  const descendants=ids(ui.ids());assert.ok(descendants.length>1);
  const html=ui.facets('jrc');assert.match(html,/data-class-hierarchy="jrc" value="descendants" checked/);
  assert.match(html,/Mit Unterkategorien/);assert.match(html,/Nur direkte Zuordnung/);
  const originalDirect=model.prepareCatalogue(input).measures
    .filter(m=>!['placeholder','external'].includes(m.status)&&model.classificationCodes(m,'jrc').includes('P21X')).map(m=>m.id).sort();
  hierarchy('direct');assert.deepEqual(ids(ui.ids()),originalDirect);assert.ok(originalDirect.length>0&&originalDirect.length<descendants.length);
  assert.ok(ui.ids().every(id=>descendants.includes(id)));
  ui.write();const restored=plain(ui.readFilters(new URLSearchParams(browserLocation.hash.split('?')[1])));
  assert.equal(restored.classHierarchy.jrc,'direct');
  hierarchy('descendants');assert.deepEqual(ids(ui.ids()),descendants);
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

test('The CSV button exports every unfiltered measure even while a later results page is shown', async () => {
  ui.set('measures'); ui.setPage(2); ui.renderResults();
  const expected=input.measures.filter(m=>!['placeholder','external'].includes(m.status)).map(m=>m.id).sort();
  assert.match(node('catalogue-results').innerHTML, /data-action="export-csv"/);
  assert.ok((node('catalogue-results').innerHTML.match(/class="measure-title"/g) || []).length < expected.length);
  click('export-csv');
  assert.deepEqual([...csvCalls.at(-1)].sort(),expected);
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
