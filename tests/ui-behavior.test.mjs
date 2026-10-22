import {hierarchyGlyph,TaxonomyDialogFixture} from './helpers/taxonomy-fixture.mjs';
/** Regression tests for the actual UI state and HTML producers.
 * The small document stub does not simulate browser layout; visual QA remains separate.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import * as model from '../web/js/model.js';
import * as locator from '../web/js/detail-locator.js';
import * as classificationConfig from '../web/js/classification-model.js';
import * as factSegments from '../web/js/fact-segments.js';
import * as taxonomyLabels from '../web/js/taxonomy-labels.js';
import * as animalControls from '../web/js/animal-controls.js';
import * as animalModel from '../web/js/animal-model.js';

const appSource=readFileSync(new URL('../web/js/app.js',import.meta.url),'utf8')
 .replace(/^import .*;\s*$/gm,'')
 .replace(/^boot\(\);\s*$/gm,'');
const catalog=JSON.parse(readFileSync(new URL('../web/data/catalog.json',import.meta.url),'utf8'));
const liveRegions=new Set(catalog.measures.filter(m=>!['placeholder','external'].includes(m.status)).flatMap(model.measureRegionIds));
const expectedRegionIds=catalog.regions.filter(r=>liveRegions.has(r.id)).map(r=>r.id);
const context=vm.createContext({hierarchyGlyph,TaxonomyDialog:TaxonomyDialogFixture,
 ...model,...locator,...classificationConfig,...factSegments,...taxonomyLabels,...animalModel, ...animalControls,h:model.escapeHTML,URLSearchParams,console,setTimeout,clearTimeout,
 catalogInput:catalog,
 document:{getElementById:()=>({addEventListener(){}}),querySelector:()=>null},
 window:{addEventListener(){}},history:{replaceState(){}},
});
vm.runInContext(appSource+`\ndata=prepareCatalogue(catalogInput);detailIndex=createDetailIndex(data);
globalThis.ui={
 setCombo(state){combo={region:'BY',period:'p2023',program:'',q:'',view:'matrix',measure:'',...state};comboSelection=null;},
 combo(){return combo;},facets:comboFacets,normalizeCombo,comboHTML:comboFiltersHTML,
 setFilters(state){filters={...defaults(),...state};},filters(){return filters;},
 measureFacets,normalizeMeasureFilters,requirementHTML,requirementListHTML,
 measureHTML(id){route={name:'measure',params:new URLSearchParams({id})};renderMeasure();return app.innerHTML;},
 detailEntries(id){return detailIndex.byMeasure.get(id)||[];},
 annotations(){return data.annotations;},
 regionsHTML(){route={name:'regions',params:new URLSearchParams()};renderRegions();return app.innerHTML;},
};`,context);
const ui=context.ui;
const listValues=items=>Array.from(items,x=>typeof x==='object'?x.value:x);
const selectHTML=(html,name)=>html.match(new RegExp(`<select[^>]*data-combo="${name}"[^>]*>[\\s\\S]*?<\\/select>`))?.[0]||'';

test('Kombinationsauswahl NW zeigt ausschließlich dort vorhandene Perioden und Programme',()=>{
 ui.setCombo({region:'NW',period:'p2023',program:'KULAP'});ui.normalizeCombo();
 const f=ui.facets();
 assert.deepEqual(listValues(f.regions),expectedRegionIds);
 assert.ok(!listValues(f.periods).includes('p2007'));
 assert.ok(f.programs.length>0);
 assert.ok(!listValues(f.programs).includes('KULAP'));
 assert.equal(ui.combo().program,'');
 assert.doesNotMatch(selectHTML(ui.comboHTML(),'program'),/KULAP/);
});

test('Ein Bundeslandwechsel entfernt eine ungültige Periode, ein Programm und Maßnahmenfokus',()=>{
 ui.setCombo({region:'NW',period:'p2007',program:'KULAP',measure:'by-2007-a27'});ui.normalizeCombo();
 assert.ok(listValues(ui.facets().periods).includes(ui.combo().period));
 assert.notEqual(ui.combo().period,'p2007');
 assert.equal(ui.combo().program,'');
 assert.equal(ui.combo().measure,'');
});

test('Eine Direktroute in ein leeres Bundesland gibt keine fremden Programme frei',()=>{
 ui.setCombo({region:'HH',period:'p2023',program:'KULAP'});ui.normalizeCombo();
 assert.equal(ui.combo().region,'HH');
 assert.equal(ui.combo().period,'');
 assert.equal(ui.combo().program,'');
 assert.equal(ui.facets().periods.length,0);
 assert.equal(ui.facets().programs.length,0);
 const html=ui.comboHTML();
 assert.match(html,/Hamburg · keine Daten/);
 assert.match(selectHTML(html,'period'),/<select disabled/);
 assert.match(selectHTML(html,'program'),/<select disabled/);
 assert.doesNotMatch(html,/KULAP/);
 assert.deepEqual(listValues(ui.facets().regions),expectedRegionIds);
});

test('Ein gültiges Programm bleibt bestehen, wenn die Kaskade es weiterhin zulässt',()=>{
 ui.setCombo({region:'BY',period:'p2014'});ui.normalizeCombo();
 const existing=ui.facets().programs[0];
 assert.ok(existing);ui.setCombo({region:'BY',period:'p2014',program:existing});ui.normalizeCombo();
 assert.equal(ui.combo().program,existing);
});

test('Katalogfacetten beschränken Programme und Fassungen auf Bundesland und Periode',()=>{
 ui.setFilters({region:'NW',period:'p2023',program:'KULAP',edition:'Bayerische Fremdfassung'});
 ui.normalizeMeasureFilters('region');
 assert.equal(ui.filters().program,'');assert.equal(ui.filters().edition,'');
 const f=ui.measureFacets();assert.ok(f.programs.length>0);assert.ok(!listValues(f.programs).includes('KULAP'));
 const nwEditions=new Set(catalog.measures.filter(m=>m.region==='NW'&&m.period_id==='p2023'&&m.status!=='placeholder'&&m.status!=='external').map(m=>m.edition));
 assert.ok(Array.from(f.editions).every(e=>nwEditions.has(e)));
});

test('Auflagen bleiben vollständig; Faktchips verwenden den konkreten Faktbeleg',()=>{
 const [a,b]=ui.annotations();
 const text='Zusammenhängender Quelltext bleibt auch bei längeren Abschnitten erhalten. '.repeat(20);
 const req={id:'ui-long-source',text,source_refs:[a.id],constraints:[{fact_id:'f-limit',dimension:'ratio',subject:'Flächenanteil',operator:'gt',value:20,unit:'percent',modality:'condition'}],structured:{schema_version:'2.0',status:'partial',facts:[{id:'f-limit',kind:'quantity',subject:{id:'share',label:'Flächenanteil'},operator:'gt',value:20,unit:'percent',modality:'condition',evidence:{source_refs:[b.id]}}],rules:[]}};
 const html=ui.requirementHTML(req,0,{id:'ui-measure'});
 assert.ok(html.includes(text));
 assert.match(html,/Strukturierte Bedeutung/);
 assert.match(html,/Teilweise strukturiert/);
 const chip=html.match(/<span class="constraint fact-segments"[\s\S]*?<\/span>/)?.[0]||'';
 const pdf=html.match(/<button\b[^>]*class="fact-source-shortcut"[^>]*>/)?.[0]||'';
 assert.ok(pdf.includes(`data-sources="${b.id}"`));
 assert.match(chip,/Bedingung:/);
 assert.ok(html.includes('Flächenanteil:') && html.includes('mehr als') && html.includes('20'));
 assert.ok(html.includes(`data-claim="${text}"`));
});

test('Quellenüberschriften erhalten keine Auflagennummer und verschieben die Nummern nicht',()=>{
 const m={id:'ui-measure'},ctx={id:'context',role:'source_context',text:'Antragsberechtigt sind:',source_refs:[],review:{status:'reviewed_context',reason:'Einleitung'}},r={id:'requirement',text:'Vollständige Anforderung',source_refs:[],constraints:[]};
 const html=ui.requirementListHTML([ctx,r],m);
 assert.match(html,/class="source-context"/);assert.match(html,/data-detail-anchor="context"/);
 assert.equal((html.match(/class="req-number"/g)||[]).length,1);
 assert.match(html,/aria-label="Auflage 1"/);assert.doesNotMatch(html,/aria-label="Auflage 2"/);
});

test('Echte Detailseiten rendern jeden belegten Feldanker für PDF-Rücksprünge',()=>{
 for(const id of ['by-2014-f22-2015','by-2023-q05','nw-2023-vns-5131','by-2014-b58-2022-reference','by-2014-vnp-teiche-2022-group']){
  const html=ui.measureHTML(id);assert.match(html,/class="topbar"/);assert.match(html,/class="crumb-current"/);
  for(const d of ui.detailEntries(id)){
   if(!d.refs.length)continue;
   const target=d.anchorField||d.fieldId;
   assert.ok(html.includes(`data-detail-anchor="${model.escapeHTML(target)}"`),`${id}: ${d.kind} ${target}`);
  }
 }
});

test('Behördenfakten bleiben in unnummeriertem Quellenkontext sichtbar und exakt anspringbar',()=>{
 for(const id of ['req-v4-byh-2022-pond-publication','req-v4-byh-2022-pond-authority-records']){
  const r=catalog.requirements.find(r=>r.id===id);assert.ok(r);
  const html=ui.requirementHTML(r,0,{id:'by-2014-b58-2022-reference'});
  assert.match(html,/class="source-context"/);assert.doesNotMatch(html,/class="req-number"/);
  assert.match(html,/Geprüft · Fakten zugeordnet/);assert.match(html,/Strukturierte Bedeutung/);
  for(const f of r.structured.facts)assert.ok(html.includes(`data-detail-anchor="${f.id}"`),f.id);
 }
});


test('Bundesländerübersicht nennt genau die belegten Regionen und begrenzt die Aussage auf erfasste Fassungen',()=>{
 const html=ui.regionsHTML(),description=html.match(/<h1>Bundesländer<\/h1><p>(.*?)<\/p>/)?.[1];
 assert.ok(description);
 assert.match(description,/hinterlegten Programme und Dokumentfassungen/);
 const stated=description.match(/Erfasste Quellen: (.*?)\. Erfasst/)?.[1].split(/, | und /)||[];
 assert.deepEqual(stated.sort(),catalog.regions.filter(r=>liveRegions.has(r.id)).map(r=>r.name).sort());
 for(const region of catalog.regions){
  assert.ok(html.includes('region='+region.id),`Region ${region.id} bleibt navigierbar.`);
 }
});
