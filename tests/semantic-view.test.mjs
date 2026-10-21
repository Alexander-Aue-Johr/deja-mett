import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {requirementStructuredView, evaluateAst, structuredRuleText, factText} from '../web/js/semantics.js';
import {paymentText, constraintText, valueSatisfies} from '../web/js/model.js';

const requirements=JSON.parse(fs.readFileSync(new URL('../data/requirements.json',import.meta.url),'utf8'));

test('EA meaning remains renderable when original text and all evidence quotes are removed',()=>{
 const req=structuredClone(requirements.find(r=>r.id==='req-ae19716b07b1d99e'));
 assert.ok(req?.structured?.facts.length);
 delete req.text;
 delete req.source_fragments;
 for(const item of [...req.structured.facts,...req.structured.rules])if(item.evidence)delete item.evidence.quote;
 const view=requirementStructuredView(req),text=[...view.facts,...view.rules].map(x=>x.label).join('\n');
 for(const expression of [/Nass- und Feuchtwiesen/,/Streuwiesen/,/Magerrasen und Heiden/,/§ 30 Abs\. 2 BNatSchG/,/Art\. 23 Abs\. 1 BayNatSchG/,/Erschwernisausgleich/,/14\.03\./,/im Folgejahr/,/schriftlich/,/Amt für Ernährung, Landwirtschaft und Forsten/,/Untere Naturschutzbehörde/,/AUSSER WENN/,/F26/,/mindestens 2 Jahre/,/höchstens 3 Jahre/,/innerhalb von 5 Jahre/,/Altgrasstreifen und Altgrasflächen/,/mehr als 20 %/,/Gesamtfläche des Feldstücks/,/betreffenden Verpflichtungsjahr/,/Notwendige Bedingung/])assert.match(text,expression);
 assert.ok(!text.includes('true'));
 assert.ok(!text.includes('Unaufgelöster Faktenverweis'));
 assert.match(text,/Teilweise modelliert/);
 assert.match(text,/verschobener Ersatztermin/);
 assert.ok(view.partial,'Remaining references and unresolved details must stay visible');
});

test('Rules retain OR and NOT without pretending that missing input is false',()=>{
 const a={op:'fact',fact_id:'a'},b={op:'fact',fact_id:'b'};
 assert.equal(evaluateAst({op:'all',args:[a,b]},{a:true}),null);
 assert.equal(evaluateAst({op:'all',args:[a,b]},{a:false}),false);
 assert.equal(evaluateAst({op:'any',args:[a,b]},{a:true}),true);
 assert.equal(evaluateAst({op:'any',args:[a,b]},{a:false}),null);
 assert.equal(evaluateAst({op:'not',arg:b},{a:false}),null);
 assert.equal(evaluateAst({op:'not',arg:b},{b:false}),true);
 const structured={facts:[{id:'a',subject:{label:'Antrag'},operator:'required'},{id:'b',subject:{label:'Ausnahme'},operator:'eq',value:true}]};
 const rendered=structuredRuleText({kind:'if',condition:{op:'any',args:[a,{op:'not',arg:b}]},then:a},structured);
 assert.match(rendered,/ ODER NICHT /);
 assert.match(rendered,/WENN .*DANN /);
});

test('Source-independent rendering distinguishes annual density, relative deadlines and winter windows',()=>{
 const density=factText({subject:{label:'Viehbesatz'},kind:'quantity',operator:'between',value:.6,max_value:1.4,unit:'rgv/ha',aggregation:'Jahresdurchschnitt',scope:{holding:'entire_farm',area_basis:'main_fodder_area'},modality:'obligation'});
 assert.match(density,/zwischen 0,6 und 1,4 RGV\/ha/);
 assert.match(density,/Hauptfutterfläche/);
 assert.match(density,/Jahresdurchschnitt/);
 const deadline=factText({subject:{label:'Meldeabstand'},kind:'duration',operator:'gte',value:2,unit:'week',temporal:{direction:'before',relative_to:'following_action'},modality:'obligation'});
 assert.match(deadline,/mindestens 2 Wochen/);
 assert.match(deadline,/vor der nachfolgenden Tätigkeit/);
 const winter=factText({subject:{label:'Beweiden'},kind:'date',operator:'between',value:'11-01',max_value:'02-15',unit:'date',temporal:{wraps_year:true},modality:'prohibition'});
 assert.match(winter,/Verbot:.*vom 01\.11\. bis 15\.02\./);
 assert.match(winter,/über den Jahreswechsel/);
});

test('Animal welfare quantities display their exact denominator without converting the threshold',()=>{
 const units={'m2/head':'m²/Tier','ha/rgv':'ha/RGV','kg/m2':'kg/m²','head/m2':'Tiere/m²','g/day':'g/Tag',degree:'°','m/1000head':'m/1000 Tiere','100_head':'100 Tiere'};
 for(const [unit,label] of Object.entries(units)){
  const text=factText({subject:{label:'Belegte Tierwohlgrenze'},kind:'quantity',operator:'gte',value:0.15,unit,modality:'condition'});
  assert.ok(text.includes('mindestens 0,15 '+label),text);
 }
});

test('Per-hundred-head payments retain the original amount and denominator',()=>{
 assert.equal(paymentText({amount:25,unit:'100_head',period:'year'}),'25 € / 100 Tiere / Jahr');
 assert.equal(paymentText({amount:25,unit:'head',period:'year'}),'25 € / Tiere / Stück / Jahr');
});

test('Fence voltage remains a numeric minimum and cannot be compared with a length',()=>{
 const fact={subject:{label:'Hütespannung'},kind:'quantity',dimension:'electric_voltage',operator:'gte',value:3000,unit:'V',modality:'obligation'};
 assert.match(factText(fact),/mindestens 3\.000 V/);
 assert.match(constraintText({...fact,subject:undefined}),/^Elektrische Spannung: mindestens 3\.000 V$/);
 assert.equal(valueSatisfies(fact,3500,'V'),true);
 assert.equal(valueSatisfies(fact,2999,'V'),false);
 assert.equal(valueSatisfies(fact,3500,'m'),false);
});
