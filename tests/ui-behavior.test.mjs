/** Regression tests for the actual UI state and HTML producers.
 * The small document stub does not simulate browser layout; visual QA remains separate.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import * as model from '../web/js/model.js';

const appSource=readFileSync(new URL('../web/js/app.js',import.meta.url),'utf8')
 .replace(/^import .*;\s*$/gm,'')
 .replace(/^boot\(\);\s*$/gm,'');
const catalog=JSON.parse(readFileSync(new URL('../web/data/catalog.json',import.meta.url),'utf8'));
const context=vm.createContext({
 ...model,h:model.escapeHTML,URLSearchParams,console,setTimeout,clearTimeout,
 catalogInput:catalog,
 document:{getElementById:()=>({addEventListener(){}}),querySelector:()=>null},
 window:{addEventListener(){}},history:{replaceState(){}},
});
vm.runInContext(appSource+`\ndata=prepareCatalogue(catalogInput);
globalThis.ui={
 setCombo(state){combo={region:'BY',period:'p2023',program:'',q:'',view:'matrix',measure:'',...state};comboSelection=null;},
 combo(){return combo;},facets:comboFacets,normalizeCombo,comboHTML:comboFiltersHTML,
 setFilters(state){filters={...defaults(),...state};},filters(){return filters;},
 measureFacets,normalizeMeasureFilters,requirementHTML,
 annotations(){return data.annotations;},
};`,context);
const ui=context.ui;
const listValues=items=>Array.from(items,x=>typeof x==='object'?x.value:x);
const selectHTML=(html,name)=>html.match(new RegExp(`<select[^>]*data-combo="${name}"[^>]*>[\\s\\S]*?<\\/select>`))?.[0]||'';

test('Kombinationsauswahl NW zeigt ausschließlich dort vorhandene Perioden und Programme',()=>{
 ui.setCombo({region:'NW',period:'p2023',program:'KULAP'});ui.normalizeCombo();
 const f=ui.facets();
 assert.deepEqual(listValues(f.regions),['BY','NW']);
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
 ui.setCombo({region:'SH',period:'p2023',program:'KULAP'});ui.normalizeCombo();
 assert.equal(ui.combo().region,'SH');
 assert.equal(ui.combo().period,'');
 assert.equal(ui.combo().program,'');
 assert.equal(ui.facets().periods.length,0);
 assert.equal(ui.facets().programs.length,0);
 const html=ui.comboHTML();
 assert.match(html,/Schleswig-Holstein · keine Daten/);
 assert.match(selectHTML(html,'period'),/<select disabled/);
 assert.match(selectHTML(html,'program'),/<select disabled/);
 assert.doesNotMatch(html,/KULAP/);
 assert.deepEqual(listValues(ui.facets().regions),['BY','NW']);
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
 const chip=html.match(/<span class="constraint fact-click"[\s\S]*?<\/span>/)?.[0]||'';
 assert.ok(chip.includes(`data-sources="${b.id}"`));
 assert.match(chip,/Bedingung: /);
 assert.ok(html.includes(`data-claim="${text}"`));
});
