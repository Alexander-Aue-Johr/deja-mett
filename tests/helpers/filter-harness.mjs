/** Execute the original app boot and events with an explicit minimal DOM fixture.
 * This exercises application logic and HTML generation, not native browser layout.
 */
import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
import * as model from '../../web/js/model.js';
import * as locator from '../../web/js/detail-locator.js';
import * as csv from '../../web/js/csv-export.js';

export async function createFilterHarness({baseURL = null, catalogue = null} = {}) {
  const localSource = fs.readFileSync(new URL('../../web/js/app.js', import.meta.url), 'utf8');
  const delivered = [];
  async function get(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}: ${url}`);
    const bytes = Buffer.from(await response.arrayBuffer());
    delivered.push({url: String(url), status: response.status, bytes: bytes.length,
      sha256: crypto.createHash('sha256').update(bytes).digest('hex')});
    return bytes;
  }
  const source = baseURL ? (await get(new URL('js/app.js', baseURL))).toString('utf8') : localSource;
  if (baseURL && source !== localSource) throw new Error('HTTP app.js and imported project dependencies belong to different builds.');
  if (baseURL) {
    for (const module of ['model.js', 'filter-model.js', 'classification-model.js']) {
      const bytes = await get(new URL('js/' + module, baseURL));
      if (!bytes.equals(fs.readFileSync(new URL('../../web/js/' + module, import.meta.url)))) {
        throw new Error(`HTTP module differs from the imported original: ${module}`);
      }
    }
    await get(new URL('data/canonical/requirements.json', baseURL));
  }
  const listeners = new Map(), nodes = new Map(), historyURLs = [];
  function node(name) {
    if (!nodes.has(name)) {
      const classes = new Set();
      nodes.set(name, {
        innerHTML: '', textContent: '', disabled: false, style: {},
        addEventListener(type, callback) { if (name === 'app') listeners.set(type, callback); },
        classList: {
          add(...names) {names.forEach(x => classes.add(x));},
          remove(...names) {names.forEach(x => classes.delete(x));},
          contains(x) {return classes.has(x);},
          toggle(x) {if (classes.has(x)) {classes.delete(x); return false;} classes.add(x); return true;},
        },
        querySelector() {return null;}, querySelectorAll() {return [];},
        focus() {}, scrollIntoView() {}, scrollTo() {}, setAttribute() {},
        remove() {}, appendChild() {}, click() {},
      });
    }
    return nodes.get(name);
  }
  const browserLocation = {hash: '#measures'};
  let actualInput;
  const context = vm.createContext({
    ...model, ...locator, ...csv, h: model.escapeHTML, URL, URLSearchParams, Blob, console,
    setTimeout() {return 1;}, clearTimeout() {}, requestAnimationFrame() {},
    matchMedia() {return {matches: true};},
    SourceWorkspace: class {opened = false;},
    async fetch(url) {
      actualInput = baseURL ? JSON.parse((await get(url)).toString('utf8')) : structuredClone(catalogue);
      return {ok: true, status: 200, async json() {return actualInput;}};
    },
    document: {
      baseURI: baseURL || 'http://qa.invalid/', title: '', getElementById: node,
      body: node('body'), createElement(tag) {return node('created-' + tag);},
      querySelector(selector) {return ['.combo-filters', '.filter-panel', '[data-filter="edition"]'].includes(selector) ? node(selector) : null;},
    },
    window: {addEventListener() {}, scrollTo() {}}, location: browserLocation,
    history: {replaceState(_a, _b, hash) {browserLocation.hash = hash; historyURLs.push(hash);}},
  });
  const sourceWithoutImports = source.replace(/^import .*;\s*$/gm, '').replace(/^boot\(\);\s*$/gm, '');
  vm.runInContext(sourceWithoutImports + `
globalThis.qa = {
  boot,
  setRoute(name, params='') { location.hash='#'+name+(params?'?'+params:''); render(); },
  state() {return activeFilters();},
  catalogue() {return data;},
  resultIds() {return filterMeasures(allLive(),activeFilters()).map(m=>m.id).sort();},
  comboIds() {return comboMeasures().map(m=>m.id).sort();},
  panel() {return filtersHTML(route.name);},
  ruleHTML(index) {return ruleHTML(activeFilters().rules[index],index);},
  readFilters,
};`, context);
  await context.qa.boot();
  if (!context.qa.catalogue()) throw new Error('The original app boot failed.');
  const plain = value => JSON.parse(JSON.stringify(value));
  function click(attribute, value) {
    const datasetKey = {action: 'action', connector: 'ruleConnector', page: 'page', remove: 'removeRule'}[attribute];
    const selector = {action: '[data-action]', connector: '[data-rule-connector]', page: '[data-page]', remove: '[data-remove-rule]'}[attribute];
    const target = {dataset: {[datasetKey]: String(value)}, disabled: false,
      closest(query) {return query === selector || query === 'button' ? this : null;}};
    listeners.get('click')({target, preventDefault() {}});
  }
  function change(attribute, field, value, index = 0) {
    const target = {
      dataset: {[attribute]: field}, value, tagName: 'SELECT', type: '',
      matches(selector) {return selector === `[data-${attribute}]`;},
      closest(selector) {return selector === '[data-rule-index]' ? {dataset: {ruleIndex: String(index)}} : null;},
    };
    listeners.get('change')({target, type: 'change'});
  }
  function classificationFacet(scheme, field, value) {
    const target = {
      dataset: {classScheme: scheme, classFacet: field}, value, tagName: 'SELECT', type: '',
      matches(selector) {return selector === '[data-class-facet]';}, closest() {return null;},
    };
    listeners.get('change')({target, type: 'change'});
  }
  function availableValues(index, field) {
    const html = context.qa.ruleHTML(index);
    const select = html.match(new RegExp('<select\\b[^>]*data-rule="' + field + '"[^>]*>([\\s\\S]*?)<\\/select>'))?.[1] || '';
    return [...select.matchAll(/<option value="([^"]*)"[^>]*>/g)].map(match => match[1]);
  }
  function renderedIds() {
    const all = new Set();
    click('page', 1);
    const pages = Number(node('catalogue-results').innerHTML.match(/Seite \d+ \/ (\d+)/)?.[1] || 1);
    for (let page = 1; page <= pages; page++) {
      if (page > 1) click('page', page);
      const html = node('catalogue-results').innerHTML;
      for (const match of html.matchAll(/<a class="measure-title" href="#measure\?id=([^"&]+)"/g)) {
        all.add(decodeURIComponent(match[1]));
      }
    }
    return [...all].sort();
  }
  return {
    catalogue: context.qa.catalogue(), input: actualInput, delivered, historyURLs,
    state: () => plain(context.qa.state()),
    hash: () => browserLocation.hash,
    setRoute: (name, params = '') => context.qa.setRoute(name, params),
    readFilters: params => plain(context.qa.readFilters(new URLSearchParams(params))),
    ids: () => [...context.qa.resultIds()].sort(),
    comboIds: () => [...context.qa.comboIds()].sort(),
    panel: () => context.qa.panel(),
    renderedIds, click, change, classificationFacet,
    reset: () => click('action', 'reset-filters'),
    availableAnimals() {
      click('action', 'add-rule');
      const index = context.qa.state().rules.length - 1;
      const values = availableValues(index, 'animal').filter(Boolean);
      click('remove', index);
      return values;
    },
    addRule(input, {skipUnavailable = false} = {}) {
      const rule = model.normalizeRule(input), index = context.qa.state().rules.length;
      if (index >= 20) throw new Error('The application accepts at most 20 rules per query.');
      click('action', 'add-rule');
      const trace = [];
      for (const field of ['modality','dimension','animal','unit','topic','action','object','context']) {
        if (!rule[field]) continue;
        if (!availableValues(index, field).includes(model.escapeHTML(rule[field]))) {
          if (skipUnavailable) {
            click('remove', index);
            return {empty: true, field, value: rule[field], offered: false,
              reason: 'The original categorical conjunction has no offered continuation; partial condition removed.'};
          }
          throw new Error(`Rule ${index + 1}: ${field}=${rule[field]} is not an offered dropdown value.`);
        }
        change('rule', field, rule[field], index);
        if (context.qa.state().rules[index][field] !== rule[field]) throw new Error('A selected rule value was unexpectedly sanitized.');
        trace.push({field, value: rule[field], offered: true});
      }
      if (rule.value) throw new Error('This inventory runner expects categorical conditions only.');
      if (index > 0 && rule.connector === 'or') click('connector', index);
      return {index, selections: trace, connector: context.qa.state().rules[index].connector};
    },
    addAnimal(animal, connector = 'and') {
      click('action', 'add-rule');
      const index = context.qa.state().rules.length - 1;
      const canonical = model.normalizeRule({animal}).animal;
      const html = context.qa.panel();
      const choices = [...html.matchAll(/<select\b[^>]*data-rule="animal"[^>]*>([\s\S]*?)<\/select>/g)]
        .flatMap(match => [...match[1].matchAll(/<option value="([^"]*)"[^>]*>/g)].map(option => option[1]));
      const available = choices.includes(canonical);
      change('rule', 'animal', animal, index);
      if (index > 0 && connector === 'or') click('connector', index);
      return {input: animal, canonical, offered_in_dropdown: available,
        execution: available ? 'existing_dropdown_value_and_original_handler' : 'saved_unavailable_value_normalization_probe'};
    },
  };
}
