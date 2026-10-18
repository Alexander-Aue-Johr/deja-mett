import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as M from '../web/js/model.js';
import {COVERAGE_NOTE_EMPTY,COVERAGE_NOTE_MISSING} from '../web/js/developer-filters.js';

function fact(id,subject=id,extra={}) {return {id,kind:'quantity',subject:{id:subject,label:subject},dimension:'area',operator:'gte',value:.05,unit:'ha',...extra};}
function requirement(id,facts=[],note='Geprüft',extra={}) {return {id,text:id,source_refs:[],constraints:[],structured:{facts,coverage_note:note},...extra};}
// Isolated fictional records for edge cases. The actual shipped catalogue is
// loaded separately below; all real measure versions in this release are 0.10.
function syntheticCatalogue(measures) {
  return M.prepareCatalogue({measures:measures.map((m,i)=>({id:'m'+i,code:'G'+i,title:'Test '+i,region:'BY',period_id:'p2023',edition:'2023',requirements:[],...m})),requirements:[],documents:[],annotations:[],relations:[],vocabularies:{}});
}
const ids=rows=>rows.map(m=>m.id).sort();
const enabled={developerMode:true};

test('Synthetic version fixture keeps 0.1 and 0.10 distinct; neither is converted to a decimal',()=>{
  const c=syntheticCatalogue([{id:'old',version:'0.1'},{id:'current',version:'0.10'},{id:'numeric',version:.1},{id:'missing'}]);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devVersion:'0.10'})),['current']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devVersion:'0.1'})),['old']);
  assert.deepEqual(M.developerFilterOptions(c.measures,enabled).devVersion.map(o=>o.value),['0.1','0.10']);
});

test('Disabled or absent developer mode cannot leave invisible restrictions active',()=>{
  const c=syntheticCatalogue([{id:'a',version:'0.10'},{id:'b',version:'0.10'}]);
  for(const developerMode of [false,undefined,'false','0']){
    const f={developerMode,devVersion:'0.1',devSubject:'nonexistent',devCoverageNote:'note:none'};
    assert.deepEqual(ids(M.filterMeasures(c.measures,f)),['a','b']);
    assert.deepEqual(M.normalizeDeveloperFilters(f),M.developerFilterDefaults());
    assert.deepEqual(M.developerFilterOptions(c.measures,f),{devVersion:[],devSubject:[],devCoverageNote:[]});
  }
});

test('Subject filters use exact canonical IDs and include real grouped subject items',()=>{
  const c=syntheticCatalogue([{id:'compound',requirements:[requirement('r1',[fact('f1','fertilisers',{subject:{id:'fertilisers',label:'Gruppe',items:[{id:'mineral_fertilizer',label:'Mineraldünger'},{id:'organic_fertilizer',label:'Organischer Dünger'}]},exceptions:[{id:'liming',label:'Kalkung'}]})])]},
    {id:'label-only',requirements:[requirement('r2',[fact('f2','different',{subject:{id:'different',label:'mineral_fertilizer'}})])]}]);
  for(const devSubject of ['fertilisers','mineral_fertilizer','organic_fertilizer'])assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devSubject})),['compound']);
  for(const devSubject of ['mineral','Mineraldünger','liming'])assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devSubject})),[]);
});

test('Source history, inactive requirements and excluded measure scopes do not create Subject values',()=>{
  const c=syntheticCatalogue([{id:'active',code:'G1',requirements:[
    requirement('r1',[fact('f1','active',{applies_to:{measure_codes:['G1']}})],'Aktuell',{structured:{coverage_note:'Aktuell',facts:[fact('f1','active')],fact_history:[{original_fact:fact('gone','archived')}]}}),
    requirement('r2',[fact('retired','retired')],'Historie',{lifecycle:{status:'superseded',replacement_ids:['r1']}}),
    requirement('r3',[fact('elsewhere','other_measure',{applies_to:{measure_codes:['G2']}})]),
    requirement('r4',[fact('excluded','excluded',{applies_to:{excluded_measure_codes:['G1']}})])]}]);
  assert.deepEqual(M.developerFilterOptions(c.measures,enabled).devSubject.map(o=>o.value),['active']);
  for(const devSubject of ['archived','retired','other_measure','excluded'])assert.equal(M.filterMeasures(c.measures,{...enabled,devSubject}).length,0);
});

test('Subject and exact coverage note must match within the same requirement',()=>{
  const c=syntheticCatalogue([{id:'split',requirements:[requirement('area',[fact('a','plot_area')],'Teilrekonstruktion'),requirement('animal',[fact('b','animals')],'Geprüft')]},
    {id:'together',requirements:[requirement('same',[fact('c','plot_area')],'Geprüft')]}]);
  const state={...enabled,devSubject:'plot_area',devCoverageNote:'note:Geprüft'};
  assert.deepEqual(ids(M.filterMeasures(c.measures,state)),['together']);
  assert.deepEqual(M.matchingDeveloperRequirements(c.byId.get('together'),state).map(r=>r.id),['same']);
  assert.deepEqual(M.matchingDeveloperRequirements(c.byId.get('split'),state),[]);
  assert.equal(M.filterMeasures(c.measures,{...enabled,devCoverageNote:'note:Geprü'}).length,0);
});

test('Missing, empty, and documented coverage notes are distinct data states',()=>{
  const c=syntheticCatalogue([{id:'missing',requirements:[{id:'r1',text:'x',structured:{facts:[]}}]},
    {id:'empty',requirements:[requirement('r2',[],'  ')]},{id:'documented',requirements:[requirement('r3',[],'Keine Ausnahme')]}]);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devCoverageNote:COVERAGE_NOTE_MISSING})),['missing']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devCoverageNote:COVERAGE_NOTE_EMPTY})),['empty']);
  assert.deepEqual(ids(M.filterMeasures(c.measures,{...enabled,devCoverageNote:'note:Keine Ausnahme'})),['documented']);
  assert.equal(M.developerFilterOptions(c.measures,enabled).devCoverageNote.length,3);
});

test('Dependent developer facets count measures once and preserve the other active filters',()=>{
  const c=syntheticCatalogue([{id:'by',version:'0.10',region:'BY',requirements:[requirement('a',[fact('a1','plot_area'),fact('a2','plot_area')],'Geprüft'),requirement('b',[fact('b','another')],'Teilweise')]},
    {id:'nw',version:'0.1',region:'NW',requirements:[requirement('c',[fact('c','only_nw')],'Andere Notiz')]}]);
  const values=M.developerFilterOptions(c.measures,{...enabled,region:'BY',devSubject:'plot_area'});
  assert.deepEqual(values.devSubject.map(o=>[o.value,o.count]),[['another',1],['plot_area',1]]);
  assert.deepEqual(values.devCoverageNote.map(o=>[o.value,o.count]),[['note:Geprüft',1]]);
  assert.deepEqual(values.devVersion.map(o=>o.value),['0.10']);
  assert.equal(M.developerFilterOptions(c.measures,{...enabled,region:'SH'}).devSubject.length,0);
});

test('Actual catalogue Subject and coverage values return exactly their advertised counts',()=>{
  const read=path=>JSON.parse(fs.readFileSync(new URL('../'+path,import.meta.url),'utf8'));
  const input=read('web/data/catalog.json');input.requirements=read('data/requirements.json');
  input.measures=fs.readdirSync(new URL('../data/measures/',import.meta.url)).filter(n=>n.endsWith('.json')).map(n=>read('data/measures/'+n));
  const c=M.prepareCatalogue(input),live=c.measures.filter(m=>!['placeholder','external'].includes(m.status));
  const facets=M.developerFilterOptions(live,{...enabled,devSubject:'plot_area'});
  assert.ok(facets.devCoverageNote.length);assert.ok(facets.devSubject.some(o=>o.value==='plot_area'));
  for(const option of facets.devCoverageNote){
    const state={...enabled,devSubject:'plot_area',devCoverageNote:option.value};
    const matches=M.filterMeasures(live,state);assert.equal(matches.length,option.count);
    assert.ok(matches.every(m=>M.matchingDeveloperRequirements(m,state).length));
  }
  assert.ok(M.filterMeasures(live,{...enabled,devSubject:'organic_fertilizer'}).length);
});
