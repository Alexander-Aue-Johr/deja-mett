/** Real-data regressions for the scope distinctions requested in V5. */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {prepareCatalogue,partitionRequirements,requirementScope} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';

const root=new URL('../',import.meta.url);
const raw=JSON.parse(readFileSync(new URL('web/data/catalog.json',root),'utf8'));
const data=prepareCatalogue(raw);
const model=JSON.parse(readFileSync(new URL('data/requirement_applicability.json',root),'utf8'));
const pair=(mid,rid)=>mid+'\0'+rid;
const assignmentPairs=model.assignments.filter(a=>a.lifecycle?.status!=='superseded')
 .flatMap(a=>a.measure_ids.map(mid=>pair(mid,a.requirement_id)));
const expectedPairs=new Set(assignmentPairs);
// Die Erstfassung lässt genau diese Reichweiten offen. Eine Quellenprüfung
// darf sie nicht für eine globale Null-Statistik zu gesicherten Pflichten machen.
const expectedUnresolved=new Map([
 ...['e1','e2','oel1','oel2'].map(code=>[
  pair(`th-2023-kulap-${code}-2023`,'req-th-dokumentation-acker-2023'),
  {reason:/Anlage 12.*E1\/E2\/ÖL1\/ÖL2.*Keine gesicherte zusätzliche Pflicht.*kein gesicherter Ausschluss/s,
   sourceRefs:['a-th-51ca6257ae9037e0']},
 ]),
 [pair('th-2023-kulap-k-2023','req-th-review-k-kombinationsmatrix-2023'),
  {reason:/K1.*6 bzw\. 8 Kennarten.*K2.*offen/s,
   sourceRefs:['a-th-review-kulap-fullrow-k-p24','a-th-review-oer-fullrow-k-p26']}],
]);
const knownSourceRefs=new Set(raw.annotations.map(row=>row.id));

test('Der integrierte Katalog teilt jeden vorhandenen Auflagenlink genau einer Liste zu',()=>{
 const actualPairs=[],actualUnresolved=[];
 assert.equal(assignmentPairs.length,expectedPairs.size,'Kanonische Zuordnungen enthalten keine doppelten Maßnahmen-Auflagen-Paare');
 for(const m of data.measures){
  const buckets=partitionRequirements(m);
  const ids=Object.values(buckets).flat().map(x=>x.requirement.id);
  assert.equal(ids.length,new Set(ids).size,m.id);
  assert.deepEqual([...ids].sort(),[...m.requirement_ids].sort(),m.id);
  for(const {requirement,assignment} of buckets.unresolved){
   const key=pair(m.id,requirement.id),expected=expectedUnresolved.get(key);
   assert.ok(expected,`${m.id} / ${requirement.id}: keine weitere ungeklärte Zuordnung erwartet`);
   assert.match(assignment.reason||'',expected.reason,`${m.id}: fachlicher Grund der offenen Reichweite`);
   assert.ok(Array.isArray(assignment.source_refs)&&assignment.source_refs.length>0,`${m.id}: Quellenanker fehlen`);
   for(const ref of assignment.source_refs)assert.ok(knownSourceRefs.has(ref),`${m.id}: unbekannter Quellenanker ${ref}`);
   for(const ref of expected.sourceRefs)assert.ok(assignment.source_refs.includes(ref),`${m.id}: erforderlicher Quellenanker ${ref}`);
   actualUnresolved.push(key);
  }
  for(const row of Object.values(buckets).flat())assert.notEqual(row.assignment.method,'legacy_fallback',m.id);
  actualPairs.push(...ids.map(rid=>pair(m.id,rid)));
 }
 assert.equal(actualPairs.length,new Set(actualPairs).size);
 assert.deepEqual(new Set(actualUnresolved),new Set(expectedUnresolved.keys()),'Genau die fünf belegten offenen Maßnahmen-Auflagen-Paare bleiben offen; alle anderen sind zugeordnet');
 assert.deepEqual(new Set(actualPairs),expectedPairs,'Jeder aktuelle kanonische Link erscheint genau einmal; keine frühere Statistikzahl ersetzt den Paarvergleich');
 assert.deepEqual(new Set(raw.requirement_applicability.assignments.filter(a=>a.lifecycle?.status!=='superseded')
  .flatMap(a=>a.measure_ids.map(mid=>pair(mid,a.requirement_id)))),expectedPairs,'Katalog und kanonische Quellenzuordnungen stimmen vollständig überein');
});

for(const [childId,parentId,expectedCount] of [
 ['nw-2023-aum-g-stoppel','nw-2023-aum-g',6],
 ['nw-2023-vns-5302','nw-2023-vns-5301',7],
]){
 test(`${childId}: nur die belegten eigenen Basisauflagen werden unmittelbar geerbt`,()=>{
  const child=data.byId.get(childId),parent=data.byId.get(parentId);
  const childBuckets=partitionRequirements(child);
  const inherited=childBuckets.parent.filter(({assignment:a})=>(a.parent_measure_id||a.group?.parent_measure_id)===parentId);
  assert.equal(inherited.length,expectedCount);
  for(const {requirement:r} of inherited){
   assert.ok(parent.requirement_ids.includes(r.id));
   assert.equal(requirementScope(parent,r).scope,'direct',r.id);
   assert.ok(!childBuckets.direct.some(x=>x.requirement.id===r.id));
  }
  const common=childBuckets.common.filter(({requirement:r})=>parent.requirement_ids.includes(r.id));
  assert.ok(common.length>0,'Gemeinsame Regeln bleiben außerhalb der Parent-Liste.');
  for(const {requirement:r} of common)assert.equal(requirementScope(parent,r).scope,'common',r.id);
 });
}

test('Die vom Nutzer genannten VNP-Antrags- und Flächenregeln stehen bei allen Besitzern unter gemeinsamen Auflagen',()=>{
 for(const rid of ['req-b8e38b4f28027987','req-f51fd22f103d395c','req-34b3acb45b33fb9d']){
  const owners=data.measures.filter(m=>m.requirement_ids.includes(rid));
  assert.equal(owners.length,63,rid);
  for(const m of owners){
   const r=m.requirements.find(r=>r.id===rid);
   assert.equal(requirementScope(m,r).scope,'common',m.id+' / '+rid);
   assert.ok(!partitionRequirements(m).direct.some(x=>x.requirement.id===rid));
  }
 }
});

test('Jeder reale Scope-JSON-Zeiger gehört zur konkreten Auflage, Maßnahme und zum richtigen Reiter',()=>{
 const index=createDetailIndex(data);
 const seen=[];
 for(const entry of index.entries.values()){
  if(entry.kind!=='requirement_scope')continue;
  assert.equal(entry.file,'data/requirement_applicability.json');
  const value=valueAtPointer(model,entry.pointer);
  assert.equal(value.requirement_id,entry.requirementId);
  assert.ok(value.measure_ids.includes(entry.measureId));
  assert.equal(value.scope,entry.requirementTab);
  seen.push(pair(entry.measureId,entry.requirementId));
 }
 assert.equal(seen.length,new Set(seen).size,'Genau ein Scope-JSON-Zeiger pro aktuellem Link');
 assert.deepEqual(new Set(seen),expectedPairs,'Alle aktuellen Quellenzuordnungen bleiben über den richtigen JSON-Zeiger erreichbar');
});
