import {commitChangelogHTML} from '../../web/js/changelog.js';
import {hierarchyGlyph,TaxonomyDialogFixture} from './taxonomy-fixture.mjs';
/** Execute the original app boot and events with an explicit minimal DOM fixture.
 * This exercises application logic and HTML generation, not native browser layout.
 */
import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
import * as model from '../../web/js/model.js';
import * as locator from '../../web/js/detail-locator.js';
import * as classificationConfig from '../../web/js/classification-model.js';
import * as factSegments from '../../web/js/fact-segments.js';
import * as csv from '../../web/js/csv-export.js';
import * as taxonomyLabels from '../../web/js/taxonomy-labels.js';
import * as animalControls from '../../web/js/animal-controls.js';
import * as animalModel from '../../web/js/animal-model.js';

export async function createFilterHarness({baseURL = null, catalogue = null, storage = new Map(), initialHash = '#measures'} = {}) {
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
    for (const module of ['model.js', 'filter-model.js', 'fact-search.js', 'developer-filters.js', 'classification-model.js', 'animal-model.js', 'animal-controls.js', 'fact-segments.js',
      'changelog.js', 'json-viewer.js', 'source-workspace.js', 'detail-locator.js', 'semantics.js', 'csv-export.js']) {
      const bytes = await get(new URL('js/' + module, baseURL));
      if (!bytes.equals(fs.readFileSync(new URL('../../web/js/' + module, import.meta.url)))) {
        throw new Error(`HTTP module differs from the imported original: ${module}`);
      }
    }
    await get(new URL('data/canonical/requirements.json', baseURL));
  }
  const listeners = new Map(), nodes = new Map(), historyURLs = [], sourceCalls = [], downloads = new Map();
  class FixtureURL extends URL {
    static createObjectURL(blob) {const url='blob:qa-download/'+(downloads.size+1);downloads.set(url,{blob,clicked:false});return url;}
    static revokeObjectURL(url) {if(downloads.has(url))downloads.get(url).revoked=true;}
  }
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
        contains(other) {return other?.qaHost===name;},
        remove() {}, appendChild() {}, click() {if(name==='created-a'&&downloads.has(this.href))Object.assign(downloads.get(this.href),{clicked:true,filename:this.download});},
      });
    }
    return nodes.get(name);
  }
  const browserLocation = {hash: initialHash};
  let actualInput;
  const context = vm.createContext({commitChangelogHTML,hierarchyGlyph,TaxonomyDialog:TaxonomyDialogFixture,
    ...model, ...locator, ...classificationConfig, ...factSegments, ...csv, ...taxonomyLabels, ...animalModel, ...animalControls, h: model.escapeHTML, URL:FixtureURL, URLSearchParams, Blob, console,
    localStorage: {getItem(key) {return storage.get(key) ?? null;},setItem(key,value) {storage.set(key,String(value));}},
    setTimeout() {return 1;}, clearTimeout() {}, requestAnimationFrame() {},
    matchMedia() {return {matches: true};},
    SourceWorkspace: class {
      opened=false;jsonVisible=false;
      openJson(descriptor) {this.opened=true;this.jsonVisible=true;this.measureId=descriptor.measureId;this.descriptor=descriptor;sourceCalls.push({kind:'open-json',descriptor});return Promise.resolve(true);}
      open(args) {this.opened=true;this.measureId=args.measureId;sourceCalls.push({kind:'open-pdf',args});return Promise.resolve(true);}
      focusJsonField(descriptor) {sourceCalls.push({kind:'preview-json-field',descriptor});return false; /* Routing fixture only. Real viewer state is tested separately. */}
      setMeasureContext(id) {this.measureId=id;}
    },
    async fetch(url) {
      actualInput = baseURL ? JSON.parse((await get(url)).toString('utf8')) : structuredClone(catalogue);
      return {ok: true, status: 200, async json() {return actualInput;}};
    },
    document: {
      baseURI: baseURL || 'http://qa.invalid/', title: '', getElementById: node, querySelectorAll() {return [];},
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
  developerMode() {return developerMode;},
  labelPreferences() {return classificationLabelPreferences;},
  labelTags(id) {return measureClassificationTags(data.byId.get(id));},
  classificationDetails(id) {return classificationsHTML(data.byId.get(id));},
  taxonomyCalls() {return taxonomyDialog.calls.map(({trigger,...args})=>args);},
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
  function labelSetting(group,value,checked=true){
    const target={dataset:{classLabelSetting:group},value,checked,tagName:'INPUT',type:'checkbox',
      matches(selector){return selector==='[data-class-label-setting]';},closest(){return null;}};
    listeners.get('change')({target,type:'change'});
  }
  function labelPreset(value='characteristic'){
    const target={dataset:{classLabelPreset:value},closest(selector){return selector==='[data-class-label-preset]'?this:null;}};
    listeners.get('click')({target,preventDefault(){}});
  }
  function classificationAction(action,scheme,id,mid,field){
    const target={dataset:{classAction:action,classScheme:scheme,classId:id,measure:mid,classField:field},disabled:false,
      closest(selector){return selector==='[data-class-action]'?this:null;}};
    listeners.get('click')({target,preventDefault(){},stopPropagation(){}});
  }
  const decodeHTML=value=>String(value).replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
  function attributes(markup) {
    const result={};for(const match of markup.matchAll(/([\w:-]+)(?:="([^"]*)")?/g))result[match[1]]=decodeHTML(match[2]??'');return result;
  }
  function controlTarget(attrs) {
    const dataset={};for(const [key,value] of Object.entries(attrs))if(key.startsWith('data-'))dataset[key.slice(5).replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]=value;
    return {attrs,dataset,qaHost:'app',value:attrs.value||'',type:attrs.type||'',tagName:Object.hasOwn(attrs,'input')?'INPUT':'BUTTON',checked:Object.hasOwn(attrs,'checked'),disabled:Object.hasOwn(attrs,'disabled'),
      matches(selector){return [...selector.matchAll(/\[([^\]=]+)(?:="([^"]*)")?\]/g)].every(([,key,value])=>Object.hasOwn(attrs,key)&&(value===undefined||attrs[key]===value));},
      closest(selector){return selector==='button'&&this.tagName==='BUTTON'||selector.startsWith('[')&&this.matches(selector)?this:null;},
      contains(other){return other===this;},
    };
  }
  function classificationControls(scheme,field=null) {
    return [...context.qa.panel().matchAll(/<input\b[^>]*>/g)].map(match=>attributes(match[0]))
      .filter(attrs=>field?attrs['data-class-scheme']===scheme&&attrs['data-class-facet']===field:attrs['data-class-hierarchy']===scheme);
  }
  function classificationCheckbox(scheme,field,value,checked=true) {
    const attrs=classificationControls(scheme,field).find(attrs=>attrs.value===value);
    if(!attrs)throw new Error(`The rendered checkbox ${scheme}/${field}/${value} is not offered.`);
    if(checked&&Object.hasOwn(attrs,'disabled'))throw new Error(`The rendered checkbox ${scheme}/${field}/${value} is disabled.`);
    const target=controlTarget(attrs);target.checked=checked;listeners.get('change')({target,type:'change'});
  }
  function classificationHierarchy(scheme,value) {
    const attrs=classificationControls(scheme).find(attrs=>attrs.value===value);
    if(!attrs)throw new Error(`The rendered hierarchy mode ${scheme}/${value} is not offered.`);
    const target=controlTarget(attrs);target.checked=true;listeners.get('change')({target,type:'change'});
  }
  function developerCoverage(value) {
    const attrs=[...context.qa.panel().matchAll(/<input\b[^>]*>/g)].map(match=>attributes(match[0]))
      .find(attrs=>attrs['data-filter']==='devCoverageNote'&&attrs.value===value);
    if(!attrs)throw new Error('The requested coverage note is not offered by the original UI.');
    const target=controlTarget(attrs);target.checked=true;listeners.get('change')({target,type:'change'});
  }
  function searchDeveloperSubject(value) {
    context.qa.panel(); // Populate the same cached facet choices used by the rendered picker.
    const select={innerHTML:''};
    const picker={querySelector(selector){return selector==='[data-filter="devSubject"]'?select:null;}};
    const target={dataset:{developerSearch:'devSubject'},value,tagName:'INPUT',type:'search',
      matches(selector){return selector==='[data-developer-search]';},closest(selector){return selector==='[data-developer-picker]'?picker:null;}};
    listeners.get('input')({target,type:'input'});
    return select.innerHTML;
  }
  function searchConcept(value,index=0){
    const target={dataset:{conceptQuery:String(index)},value,tagName:'INPUT',type:'search',
      matches(selector){return selector==='[data-concept-query]';},closest(){return null;}};
    listeners.get('input')({target,type:'input'});
    return node('concept-suggestions-'+index).innerHTML;
  }
  function chooseConcept(field,id,index=0){
    const target={dataset:{ruleConcept:field,conceptId:id,conceptRule:String(index)},
      closest(selector){return selector==='[data-rule-concept]'?this:null;}};
    listeners.get('click')({target,preventDefault(){}});
  }
  function factButtons(fieldId) {
    return [...node('app').innerHTML.matchAll(/<button\b[^>]*data-fact-json-field="[^"]*"[^>]*>/g)]
      .map(match=>attributes(match[0])).filter(attrs=>!fieldId||attrs['data-fact-json-field']===fieldId);
  }
  function factSegment(fieldId,pointer,event='click') {
    const attrs=factButtons(fieldId).find(attrs=>attrs['data-fact-focus']===pointer);
    if(!attrs)throw new Error(`The rendered fact segment ${fieldId} #${pointer} is not present.`);
    const target=controlTarget(attrs);listeners.get(event)?.({target,preventDefault(){}});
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
    developerMode: () => context.qa.developerMode(),
    labelPreferences: () => plain(context.qa.labelPreferences()),
    labelTags: id => context.qa.labelTags(id),
    classificationDetails: id => context.qa.classificationDetails(id),
    taxonomyCalls: () => plain(context.qa.taxonomyCalls()),
    labelSetting,labelPreset,classificationAction,
    storage,
    hash: () => browserLocation.hash,
    setRoute: (name, params = '') => context.qa.setRoute(name, params),
    readFilters: params => plain(context.qa.readFilters(new URLSearchParams(params))),
    ids: () => [...context.qa.resultIds()].sort(),
    comboIds: () => [...context.qa.comboIds()].sort(),
    panel: () => context.qa.panel(),
    renderedIds, click, change, classificationFacet, classificationCheckbox, classificationHierarchy,
    classificationControls, factButtons, factSegment, developerCoverage, searchDeveloperSubject,searchConcept,chooseConcept,
    html:name=>node(name||'app').innerHTML,
    sourceCalls:()=>plain(sourceCalls),
    async downloads(){return Promise.all([...downloads.entries()].map(async([url,item])=>({url,clicked:item.clicked,filename:item.filename,bytes:Buffer.from(await item.blob.arrayBuffer())})));},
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
