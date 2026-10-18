import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {factSegments} from '../web/js/fact-segments.js';
import {factText,structuredRuleText} from '../web/js/semantics.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
const rows=JSON.parse(fs.readFileSync(new URL('../data/requirements.json',import.meta.url)));
const row=id=>rows.find(r=>r.id===id);

test('A32 permission visibly specifies traditional shepherded sheep grazing in both views',()=>{
 const r=row('req-3cdefbf2c0079855'),f=r.structured.facts.find(f=>f.id==='fact-002dd977f5923adf');
 assert.equal(f.modality,'permission');assert.equal(f.operator,'permitted');
 const parts=factSegments(f),label=parts.map(p=>p.text).join(' | ');
 assert.match(label,/Erlaubnis.*traditionelle Hüteschafhaltung.*Schaf/);
 assert.match(factText(f),/Erlaubnis.*Hüteschafhaltung.*Schaf/);
 assert.equal(parts.find(p=>p.kind==='species').pointer,'/animal_labels/0');
 for(const p of parts)assert.notEqual(valueAtPointer(f,p.pointer),undefined);
});

test('B30 alternative obligation is not turned into an unconditional permission',()=>{
 const r=row('req-096719a670b79a0b'),f=r.structured.facts.find(f=>f.id==='fact-bdc0497bff25a8d6');
 assert.equal(f.modality,'condition');assert.equal(f.operator,'required');
 assert.match(factSegments(f).map(p=>p.text).join(' | '),/Bedingung.*Hüteschafhaltung.*Schaf.*jährlich/);
 const rule=structuredRuleText(r.structured.rules[0],r.structured);
 assert.match(rule,/Hüteschafhaltung.* ODER .*Mähen/);
 assert.match(rule,/15\.11\./);
 assert.match(factText(r.structured.facts.at(-1)),/Verbot: Sonstige Beweidung/);
});

test('A32 greening-period endpoint is not a sowing deadline or post-end usage duty',()=>{
 const r=row('req-3cdefbf2c0079855');
 assert.equal(r.structured.facts[0].modality,'definition');
 assert.equal(r.structured.facts[0].subject.id,'greening_period_end');
 assert.equal(r.structured.facts[0].value,'02-15');assert.equal(r.structured.facts[0].operator,'eq');
 assert.equal(r.structured.facts[1].modality,'prohibition');
 assert.ok(!('value' in r.structured.facts[1]));
 assert.match(factText(r.structured.facts[1]),/während.*auch nach.*15\.02/);
 assert.match(factText(r.structured.facts[2]),/Aufwuchs auf der Fläche belassen.*Mulchen \(nur als Beispiel\)/);
 assert.equal(r.constraints.length,1);assert.equal(r.constraints[0].modality,'definition');
});

test('Animal-only types without an explicit label still have real JSON pointers',()=>{
 const fact={kind:'action',modality:'permission',operator:'permitted',subject:{id:'grazing',label:'Beweiden'},animal_types:['sheep','goat']};
 const parts=factSegments(fact).filter(p=>p.kind==='species');
 assert.deepEqual(parts.map(p=>[p.text,p.pointer]),[['Tierart: Schaf','/animal_types/0'],['Ziege','/animal_types/1']]);
 assert.ok(!factSegments({...fact,animal_types:[]}).some(p=>p.kind==='species'));
});
