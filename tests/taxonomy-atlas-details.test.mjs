import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {
 RELATION_GRAMMAR,relationExplanation,sourceRecords,sourceEvidenceHTML,
 mappingParticipants,mappingHTML,capriRelationsHTML,
} from '../web/js/taxonomy-atlas-details.js';

const registry=JSON.parse(readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
const index=taxonomyIndex(registry,'capri'),graph=index.tree.graph;
const label=node=>node.labels?.de||node.label||node.code;
const escape=value=>String(value??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');

test('relation sentences follow the documented endpoint direction',()=>{
 for(const type of ['subclass_of','member_of','component_of','mapped_to','produces','uses']){
  const relation={type,from:'qualified:source',to:'qualified:target'};
  const forward=relationExplanation(relation,relation.from),reverse=relationExplanation(relation,relation.to);
  assert.equal(forward.targetId,relation.to,type+' forward target');
  assert.equal(reverse.targetId,relation.from,type+' reverse target');
  assert.equal(forward.forward,true);assert.equal(reverse.forward,false);
  assert.equal(forward.text,RELATION_GRAMMAR[type].forward);
  assert.equal(reverse.text,RELATION_GRAMMAR[type].reverse);
  assert.notEqual(forward.text,reverse.text,type+' must not reverse the factual meaning');
 }
 assert.match(relationExplanation({type:'component_of',from:'part',to:'whole'},'part').text,/ist Bestandteil/);
 assert.match(relationExplanation({type:'component_of',from:'part',to:'whole'},'whole').text,/setzt sich/);
 assert.match(relationExplanation({type:'uses',from:'activity',to:'input'},'input').text,/verwendet von/);
});

test('literal code equality has its own symmetric warning and never claims equivalence',()=>{
 const relation={type:'same_code',from:'capri:supply_activity:GRAS',to:'capri:regio_row:GRAS',direction:'none'};
 const forward=relationExplanation(relation,relation.from),reverse=relationExplanation(relation,relation.to);
 assert.equal(forward.text,reverse.text);assert.equal(forward.label,'Gleiches Kürzel');
 assert.match(forward.text,/Bedeutung separat prüfen/);
 assert.doesNotMatch(forward.text,/gleichwertig|äquivalent|Unterkategorie|zugeordnet/);
 assert.notEqual(forward.symbol,RELATION_GRAMMAR.equivalent.symbol);
});

test('source evidence preserves exact context, locator, document date and an offline anchor',()=>{
 const fixture={sources:{proof:{title:'CAPRI · Originalabbildung',url:'https://www.capri-model.org/example#figure48',
  locator:'Abbildung 48',local_path:'assets/taxonomy-sources/capri-evidence.html#annex-figure48',
  source_last_modified:'2026-03-31',retrieved:'2026-10-19',excerpt:'Source wording'}}};
 const evidence={source_refs:['proof'],context:'COCO area composition',source_locator:'Figure 48: OLIVGR → FRUN',note:'No activity/area equivalence.'};
 const html=sourceEvidenceHTML(fixture,evidence);
 assert.match(html,/COCO area composition/);assert.match(html,/Abbildung 48/);
 assert.match(html,/Konkrete Fundstelle:<\/strong> Figure 48: OLIVGR → FRUN/);
 assert.match(html,/Dokumentationsstand: 2026-03-31/);assert.match(html,/Geprüft: 2026-10-19/);
 assert.match(html,/href="assets\/taxonomy-sources\/capri-evidence\.html#annex-figure48"/);
 assert.match(html,/href="https:\/\/www\.capri-model\.org\/example#figure48"/);
 assert.match(html,/No activity\/area equivalence\./);
 assert.equal(sourceRecords(fixture,['proof'])[0],fixture.sources.proof);
 assert.deepEqual(sourceRecords(fixture,['missing']),[]);
});

test('evidence escapes source content and rejects executable or escaping local links',()=>{
 const unsafeLocals=['javascript:alert(1)','https://other.example/snapshot','/etc/passwd',
  'assets/taxonomy-sources/../private.html','assets/taxonomy-sources/%2e%2e/private.html',
  'assets/taxonomy-sources/a.html#x" onclick="bad()'];
 for(const local of unsafeLocals){
  const fixture={sources:{bad:{title:'<img src=x onerror=bad()>',url:'javascript:alert(1)',local_path:local,locator:'<script>bad()</script>'}}};
  const html=sourceEvidenceHTML(fixture,{source_refs:['bad'],context:'<b>Context</b>',source_locator:'"unsafe" <tag>'});
  assert.doesNotMatch(html,/<a\b/);assert.doesNotMatch(html,/<script\b|<img\b/);
  assert.match(html,/&lt;img src=x onerror=bad\(\)&gt;/);assert.match(html,/&lt;b&gt;Context&lt;\/b&gt;/);
  assert.match(html,/&lt;tag&gt;/);
 }
});

test('n-ary mapping keeps blank source cells and column roles in their original positions',()=>{
 const mapping={id:'mapping-fixture',type:'mapping',context:'One original source row',source_refs:[],
  participants:[{definition_id:'capri:spel_activity:OLIV',role:'source_activity',column:0},
   {definition_id:'capri:regio_row:OLIV',role:'target_statistic',column:1},
   {definition_id:'capri:regio_row:PERM',role:'target_statistic',column:3}],
  row:{spel_code:'OLIV',regio_columns:['OLIV','','PERM',''],description:'Keep blank positions'},
  unresolved_participants:[]};
 const participants=mappingParticipants(mapping);
 assert.deepEqual(participants.map(participant=>participant.column),[0,1,3]);
 assert.deepEqual(participants.map(participant=>participant.position),[0,1,2]);
 assert.deepEqual(participants.map(participant=>participant.definitionId),mapping.participants.map(participant=>participant.definition_id));
 const before=JSON.stringify(mapping),html=mappingHTML(mapping,{index,label,selectedId:'capri:spel_activity:OLIV',graph});
 const row=html.match(/<tbody><tr>(.*?)<\/tr><\/tbody>/s)?.[1];
 assert.equal(row,'<td>OLIV</td><td>OLIV</td><td><span aria-label="Leere Quellzelle">—</span></td><td>PERM</td><td><span aria-label="Leere Quellzelle">—</span></td>');
 assert.match(html,/SPEL-Aktivität · Originalspalte 1/);
 assert.match(html,/REGIO-Zielkategorie · Originalspalte 2/);
 assert.match(html,/REGIO-Zielkategorie · Originalspalte 4/);
 assert.doesNotMatch(html,/REGIO-Zielkategorie · Originalspalte 3/);
 assert.match(html,/Sie bilden keine Eltern-Kind-Kette/);
 assert.equal(JSON.stringify(mapping),before,'HTML generation leaves source row untouched');
});

test('all published mapping rows retain four REGIO slots, blanks and unresolved source tokens',()=>{
 assert.ok(graph.mappings.length>0);
 for(const mapping of graph.mappings){
  assert.equal(mapping.row.regio_columns.length,4);
  const html=mappingHTML(mapping,{index,label,selectedId:mapping.participants[0].definition_id,graph});
  const body=html.match(/<tbody><tr>(.*?)<\/tr><\/tbody>/s)?.[1];
  assert.ok(body,mapping.id+' displays original row');
  const cells=[...body.matchAll(/<td>(.*?)<\/td>/gs)].map(match=>match[1]);
  assert.equal(cells.length,5,mapping.id+' one SPEL and four REGIO cells');
  assert.equal(cells[0],escape(mapping.row.spel_code));
  mapping.row.regio_columns.forEach((code,i)=>assert.equal(cells[i+1],code?escape(code):'<span aria-label="Leere Quellzelle">—</span>',mapping.id+' column '+i));
  for(const unresolved of mapping.unresolved_participants||[])assert.ok(html.includes(escape(unresolved.code)),mapping.id+' preserves unresolved '+unresolved.code);
 }
});

test('read-only mapping details keep source and original row without active navigation controls',()=>{
 const mapping=graph.mappings.find(record=>record.row.spel_code==='OLIV');
 const html=mappingHTML(mapping,{index,label,selectedId:'capri:spel_activity:OLIV',graph,interactive:false});
 assert.doesNotMatch(html,/data-tax-follow|data-tax-compare/);
 assert.match(html,/Originalzeile · alle Spalten/);assert.match(html,/Lokaler Quellenbeleg/);
 assert.match(html,/capri-evidence\.html#annex-table3/);
});

test('semantic relationship list is scoped to the exact qualified definition',()=>{
 const nodes=new Map([
  ['capri:supply_activity:GRAS',{id:'capri:supply_activity:GRAS',code:'GRAS',label:'Gras und Beweidung',namespace:'supply_activity'}],
  ['capri:regio_row:GRAS',{id:'capri:regio_row:GRAS',code:'GRAS',label:'Dauergrünland',namespace:'regio_row'}],
  ['capri:group:A',{id:'capri:group:A',code:'A',label:'Quellengruppe A'}],
  ['capri:group:B',{id:'capri:group:B',code:'B',label:'Quellengruppe B'}],
 ]);
 const graph={sources:{},relations:[
  {id:'supply-membership',type:'member_of',from:'capri:supply_activity:GRAS',to:'capri:group:A',source_refs:[]},
  {id:'statistics-membership',type:'member_of',from:'capri:regio_row:GRAS',to:'capri:group:B',source_refs:[]},
  {id:'same-spelling',type:'same_code',from:'capri:supply_activity:GRAS',to:'capri:regio_row:GRAS',source_refs:[]},
 ],mappings:[]};
 const fixture={nodes,tree:{graph}},html=capriRelationsHTML(fixture,'capri:supply_activity:GRAS',{label:node=>node.label});
 assert.match(html,/supply-membership/);assert.match(html,/Quellengruppe A/);
 assert.doesNotMatch(html,/statistics-membership|Quellengruppe B|same-spelling|Dauergrünland/);
 assert.match(html,/ist Mitglied dieser Gruppe/);
 const reverse=capriRelationsHTML(fixture,'capri:group:A',{label:node=>node.label});
 assert.match(reverse,/enthält dieses dokumentierte Mitglied/);assert.match(reverse,/Gras und Beweidung/);
});

test('missing semantic evidence stays an explicit absence, never inferred from a homonym',()=>{
 const fixture={nodes:new Map([['capri:x:GRAS',{id:'capri:x:GRAS',code:'GRAS',label:'Unknown contextual definition'}]]),
  tree:{graph:{sources:{},relations:[{id:'same',type:'same_code',from:'capri:x:GRAS',to:'capri:other:GRAS'}],mappings:[]}}};
 const html=capriRelationsHTML(fixture,'capri:x:GRAS',{label:node=>node.label});
 assert.match(html,/keine zusätzliche fachliche Beziehung belegt/);
 assert.doesNotMatch(html,/data-tax-follow|gleichwertig|Unterkategorie/);
});
