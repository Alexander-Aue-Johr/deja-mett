/** Regressions for discrepancies found by reading the supplied PDF editions. */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import {prepareCatalogue, filterMeasures, paymentSummary, isPayable, valueSatisfies, matchingRequirements, calculateCombination, convertUnit, UNIT_LABELS} from '../web/js/model.js';
import {evaluateAst, factText} from '../web/js/semantics.js';

const read = p => JSON.parse(readFileSync(new URL('../'+p, import.meta.url), 'utf8'));
const requirements = read('data/requirements.json');
const byReq = new Map(requirements.map(r=>[r.id,r]));
const measures = readdirSync(new URL('../data/measures/',import.meta.url)).filter(p=>p.endsWith('.json')).map(p=>read('data/measures/'+p));
const data = prepareCatalogue({requirements,measures,relations:read('data/relations.json'),annotations:read('data/annotations.json'),documents:read('data/documents.json')});
const facts = id => {const req=byReq.get(id);assert.ok(req,id);return req.structured.facts;};

test('23 February is the control-contract deadline, not an application deadline',()=>{
 const f=facts('req-039739de4a89edb4').find(f=>f.value==='2023-02-23');
 assert.ok(f);assert.match(f.subject.label,/Kontrollvertrag/);assert.doesNotMatch(f.subject.label,/Antragsfrist/);
 assert.equal(f.operator,'lte');assert.equal(f.temporal.recurrence,'once');
});

test('Two years after approval and seven days after draining remain maximum delays',()=>{
 for(const id of ['req-6e1a9b7d9841bbf3','req-d39111b5514cc3e4','req-be61ba31b1373c76']){
  const f=facts(id).find(f=>f.unit==='year'&&f.value===2);
  assert.equal(f.operator,'lte',id);assert.match(f.temporal.relative_to,/Bewilligung/);
  assert.equal(valueSatisfies(f,1,'year'),true);assert.equal(valueSatisfies(f,3,'year'),false);
 }
 for(const id of ['req-57b3141eac6d682c','req-7e8495d41dc5af6e']){
  const f=facts(id).find(f=>f.unit==='day'&&f.value===7);
  assert.equal(f.operator,'lte',id);assert.match(f.temporal.relative_to,/Ablassen/);
  assert.equal(valueSatisfies(f,6,'day'),true);assert.equal(valueSatisfies(f,8,'day'),false);
 }
});

test('Livestock per fodder area and received manure per agricultural area are separate facts',()=>{
 const fs=facts('req-9694dc80b4bd3945').filter(f=>f.unit==='gv/ha');
 assert.equal(fs.length,2);
 assert.deepEqual(new Set(fs.map(f=>f.scope.area_basis)),new Set(['main_fodder_area','agricultural_area']));
 assert.equal(new Set(fs.map(f=>f.dimension)).size,2);
 assert.ok(fs.every(f=>f.operator==='lte'&&f.value===1));
});

test('A22 and A23 each match their own maximum livestock threshold',()=>{
 const a22=data.byId.get('by-2007-a22-2012'),a23=data.byId.get('by-2007-a23-2012');
 assert.ok(a22&&a23);
 const sourceFact=mid=>mid.requirements.flatMap(r=>r.structured?.facts||[]).filter(f=>f.subject?.id==='stocking_density'&&f.unit==='gv/ha');
 assert.ok(sourceFact(a22).some(f=>f.value===1.76&&f.operator==='lte'));
 assert.ok(sourceFact(a23).some(f=>f.value===1.4&&f.operator==='lte'));
 assert.ok(!a23.requirement_ids.includes('req-bd048bb36fb07426'));
 assert.equal(valueSatisfies(sourceFact(a23).find(f=>f.value===1.4),1.5,'gv/ha'),false);
 assert.equal(valueSatisfies(sourceFact(a22).find(f=>f.value===1.76),1.5,'gv/ha'),true);
 const rule={dimension:'stocking_density',unit:'gv/ha',context:'Maximaler Viehbesatz',value:1.5};
 assert.ok(matchingRequirements(a22,rule).length,'The semantic filter finds the A22 maximum');
 assert.equal(matchingRequirements(a23,rule).length,0,'The A23 maximum rejects 1.5 GV/ha');
});

test('The orchard exception belongs to B37 and is absent from B38, including PDF ownership',()=>{
 const rid='req-580623c5d0b47d79';
 assert.ok(data.byId.get('by-2014-b37-2015').requirement_ids.includes(rid));
 assert.ok(!data.byId.get('by-2014-b38-2015').requirement_ids.includes(rid));
 for(const a of data.annotations)assert.ok(!a.owners.some(o=>o.field_id===rid&&o.measure_id==='by-2014-b38-2015'),a.id);
});

test('NW minimum standards do not become a command to apply pesticides',()=>{
 const r=byReq.get('req-806f81cfd28fd2e8');
 assert.ok(r.structured.facts.some(f=>/Mindestanforderungen.*Pflanzenschutzmitteln/.test(f.subject.label)));
 assert.ok(!r.structured.facts.some(f=>f.operator==='required'&&/^Pflanzenschutzmittel (einsetzen|anwenden)$/.test(f.subject.label)));
 const f=r.structured.facts.find(f=>f.unit==='year'&&/aufbewahrung/i.test(f.subject.label));
 assert.equal(f.value,5);assert.equal(f.operator,'gte');assert.match(f.temporal.relative_to,/Ende des Verpflichtungszeitraums/);
 assert.equal(valueSatisfies(f,6,'year'),true);
});

test('The 2025 grouped meadow matrix obeys the restrictions in its footnotes',()=>{
 const pairs=[['Q14','E22'],['R07','E23'],['Q34','G22'],['G20','D21']];
 for(const [a,b] of pairs){
  const ids=new Set(['by-2023-'+a.toLowerCase(),'by-2023-'+b.toLowerCase()]);
  const rs=data.relations.filter(r=>ids.has(r.from)&&ids.has(r.to)&&r.edition==='VNP-Antragstellung 2025–2029');
  assert.ok(rs.length,`${a}/${b}`);
  assert.ok(rs.every(r=>r.type==='incompatible'),`${a}/${b}`);
  assert.ok(rs.some(r=>r.source_refs.some(id=>data.annotationById.get(id)?.page===56)));
 }
 const conflict=data.relations.find(r=>new Set([r.from,r.to]).has('by-2023-q13')&&new Set([r.from,r.to]).has('by-2023-q34')&&r.edition==='VNP-Antragstellung 2025–2029');
 assert.equal(conflict.status,'unresolved');assert.equal(calculateCombination(conflict).kind,'unknown');
});

test('T10 is searchable as a documented cap and is never treated as a fixed payout',()=>{
 const m=data.byId.get('by-2023-t10'),cap=m.payments.find(p=>p.kind==='cap');
 assert.ok(cap);assert.equal(cap.amount,75);assert.equal(isPayable(cap),false);
 assert.match(String(paymentSummary(m)),/Höchstbetrag.*75/);
 assert.equal(filterMeasures([m],{payKind:'cap',payUnit:'gv',payMin:'75',payMax:'75'}).length,1);
 assert.equal(filterMeasures([m],{payUnit:'gv',payMin:'75',payMax:'75'}).length,0);
});

test('Seasonal reed-cut permissions use OR rather than requiring both date conditions',()=>{
 const r=byReq.get('req-afef3624cc0bf17f');
 const rule=r.structured.rules.find(r=>r.condition?.op==='any');assert.ok(rule);
 const [a,b]=rule.condition.args.map(n=>n.fact_id);
 assert.equal(evaluateAst(rule.condition,{[a]:true,[b]:false}),true);
 assert.equal(evaluateAst(rule.condition,{[a]:false,[b]:true}),true);
 assert.equal(evaluateAst(rule.condition,{[a]:false,[b]:false}),false);
});

test('Workday deadlines retain their meaning, and archived geometry has no active owner',()=>{
 assert.equal(UNIT_LABELS.working_day,'Arbeitstage');
 assert.match(factText({kind:'duration',subject:{label:'Meldung'},operator:'lte',value:15,unit:'working_day',modality:'obligation'}),/15 Arbeitstage/);
 const historical=data.annotations.filter(a=>a.historical_only);assert.ok(historical.length>=5);
 for(const a of historical)assert.equal(a.owners.length,0,a.id);
 for(const a of data.annotations.filter(a=>!a.owners.length))assert.equal(a.historical_only,true,a.id);
});

test('Calendar-year cutoffs remain year points instead of thousands of years of duration',()=>{
 const fs=facts('req-v4-byh-2015-record-retention');
 const old=fs.find(f=>f.subject.id==='old_records'),recent=fs.find(f=>f.subject.id==='new_records');
 for(const f of [old,recent]){assert.equal(f.kind,'date');assert.equal(f.dimension,'calendar_year');assert.doesNotMatch(factText(f),/2\.00[56]|Kalenderjahre/);}
 assert.match(factText(old),/bis einschließlich 2005/);assert.match(factText(recent),/ab 2006/);
 assert.equal(valueSatisfies(old,2004,'calendar_year'),true);assert.equal(valueSatisfies(old,2006,'calendar_year'),false);
 assert.equal(valueSatisfies(recent,2006,'calendar_year'),true);assert.equal(valueSatisfies(recent,2005,'calendar_year'),false);
});

test('The requested Stück animal filter accepts 12 animals without converting other counted objects',()=>{
 const m=data.byId.get('by-2007-a27-2012');
 assert.ok(matchingRequirements(m,{dimension:'animal_count',unit:'count',animal:'sheep',value:12}).length);
 assert.equal(matchingRequirements(m,{dimension:'animal_count',unit:'count',animal:'sheep',value:9}).length,0);
 assert.equal(convertUnit(12,'count','head'),null,'Generic Stück is not globally converted to animals');
 const pond=data.byId.get('by-2014-b58-2015');
 assert.ok(matchingRequirements(pond,{animal:'fish',unit:'head/ha',value:300}).length,'Fisch includes the documented carp and tench types');
});

test('A documented February-end deadline resolves its leap-year alternative against the entered year',()=>{
 const f=facts('req-a7aabb36b50b5b3a').find(f=>f.id==='fact-v4-byh-a88e0b8a0428450b');
 assert.equal(valueSatisfies(f,'2023-02-28','date','threshold_eq'),true);
 assert.equal(valueSatisfies(f,'2024-02-29','date','threshold_eq'),true);
 assert.equal(valueSatisfies(f,'2024-02-28','date','threshold_eq'),false);
 assert.equal(valueSatisfies(f,'2023-02-29','date'),false,'An impossible calendar date must not match');
 assert.match(factText(f),/in Jahren ohne 29\. Februar: 28\.02\./);
});

test('A two-year duration also matches 24 calendar months while day estimates remain unsupported',()=>{
 const m=data.byId.get('by-2014-b56-2022');
 assert.ok(matchingRequirements(m,{dimension:'duration',unit:'month',context:'Bewilligungszeitraum',value:24}).length);
 assert.equal(matchingRequirements(m,{dimension:'duration',unit:'month',context:'Bewilligungszeitraum',value:25}).length,0);
 assert.equal(convertUnit(24,'month','day'),null);
 assert.equal(valueSatisfies({dimension:'calendar_year',unit:'calendar_year',operator:'eq',value:2005},24060,'month'),false);
});
