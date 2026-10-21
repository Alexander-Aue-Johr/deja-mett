import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {findQueryConcepts,queryResultsCSV,readQueryLabPreference,relationDirectionOptions,queryEvidenceReasonLabel} from '../web/js/query-lab.js';

test('evidence cards reuse controlled German context labels without changing source values',()=>{
 const facets={roles:[{id:'eligible_land_use',label:'Förderfähige Nutzungsart / Nutzcode'}],meanings:[{id:'eligibility',label:'Förderfähig'}]};
 const before=structuredClone(facets),reason='eligible_land_use · eligibility';
 assert.equal(queryEvidenceReasonLabel(reason,facets),'Förderfähige Nutzungsart / Nutzcode · Förderfähig');
 assert.equal(queryEvidenceReasonLabel('Fundstelle im ausgewählten Dokument',facets),'Fundstelle im ausgewählten Dokument');
 assert.equal(queryEvidenceReasonLabel('unbekannter_bezug',facets),'unbekannter_bezug');
 assert.deepEqual(facets,before);
 assert.equal(reason,'eligible_land_use · eligibility');
});

test('successor direction labels follow canonical newer-to-older edges without claiming legal succession',()=>{
 const relations=JSON.parse(fs.readFileSync(new URL('../data/relations.json',import.meta.url),'utf8'));
 const edge=relations.find(r=>r.type==='successor'&&r.from==='by-2023-g31'&&r.to==='by-2007-g31-2012');
 assert.ok(edge,'The actual canonical regression edge must exist.');
 assert.equal(edge.status,'inferred');
 const options=relationDirectionOptions('successor');
 assert.match(options.find(v=>v.id==='outgoing').label,/Vorgänger.*neuere/);
 assert.match(options.find(v=>v.id==='incoming').label,/Nachfolger.*ältere/);
 assert.ok(options.every(v=>v.label.includes('gespeichert')),'Inferred links must not be described as verified legal succession.');
 assert.ok(relationDirectionOptions('requires').every(v=>!/(Vor|Nach)gänger/.test(v.label)),'Other relation types do not inherit successor semantics.');
});

test('concept suggestions recognize approved spellings but preserve role and stable ID',()=>{
 const concepts=[
  {role:'topic',id:'fertilisation',label:'Düngung',aliases:['Nährstoffversorgung']},
  {role:'action',id:'fertilise',label:'Düngen',aliases:['Düngung','Düngemittel ausbringen'],hidden_aliases:['Dügung']},
  {role:'action',id:'lime',label:'Kalken',aliases:['Kalkung']},
 ];
 const before=structuredClone(concepts);
 const matches=findQueryConcepts(concepts,'Düngung');
 assert.deepEqual(matches.map(c=>[c.role,c.id]),[['action','fertilise'],['topic','fertilisation']]);
 assert.equal(findQueryConcepts(concepts,'Dügung')[0].id,'fertilise');
 assert.equal(findQueryConcepts(concepts,'DÜNGEMITTEL AUSBRINGEN')[0].id,'fertilise');
 assert.equal(findQueryConcepts(concepts,'Kalkung')[0].id,'lime');
 assert.deepEqual(findQueryConcepts(concepts,'Pflege des Bankkontos'),[]);
 assert.deepEqual(concepts,before,'Looking up suggestions must not mutate any concept or predicate.');
});

test('short concept search does not flood the interface or invent a new concept',()=>{
 const concepts=[{role:'action',id:'mow',label:'Mähen',aliases:['Mahd']}];
 assert.deepEqual(findQueryConcepts(concepts,'m'),[]);
 assert.deepEqual(findQueryConcepts(concepts,'   '),[]);
 assert.deepEqual(findQueryConcepts(concepts,'Mähen völlig anders'),[]);
 assert.equal(findQueryConcepts(concepts,'mahd').length,1);
});

test('result CSV exports the returned SQLite rows, quotes correctly and neutralizes formulas',()=>{
 const result={columns:['code','title','amount'],rows:[['A1','„Mahd“; "Zitat"',-5],['A2','=IMPORTDATA("remote")',3],['A3',' +SUM(1,2)',null]]};
 const csv=queryResultsCSV(result);
 assert.ok(csv.startsWith('\uFEFF"code";"title";"amount"'));
 assert.ok(csv.includes('"„Mahd“; ""Zitat""";"-5"'));
 assert.ok(csv.includes('"\'=IMPORTDATA(""remote"")"'));
 assert.ok(csv.includes('"\' +SUM(1,2)"'));
 assert.equal(csv.split('\r\n').length,4);
 assert.equal(result.rows[1][1],'=IMPORTDATA("remote")','CSV escaping must not mutate query results.');
});

test('query preferences use their own versioned key and tolerate unavailable storage',()=>{
 const keys=[];
 const value={version:1,state:{groups:[]},mode:'sql',sqlDraft:'SELECT 1'};
 assert.deepEqual(readQueryLabPreference({getItem(key){keys.push(key);return JSON.stringify(value);}}),value);
 assert.deepEqual(keys,['deja-mett.query-lab.v1']);
 assert.equal(readQueryLabPreference({getItem(){throw new Error('not available');}}),null);
 assert.equal(readQueryLabPreference({getItem(){return '{broken';}}),null);
 assert.equal(readQueryLabPreference({getItem(){return '{"version":2}';}}),null);
});
