import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { prepareCatalogue,filterMeasures,matchingRequirements,valueSatisfies,convertUnit,calculateCombination,paymentSummary } from '../web/js/model.js';
const catalogue=prepareCatalogue(JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json',import.meta.url),'utf8')));
const measure=id=>{const m=catalogue.byId.get(id);assert.ok(m,'Missing fixture '+id);return m;};
const a27=measure('by-2007-a27-2012');
test('Original A27: 12 sheep/goats meet shared minimum 10; 9 do not',()=>{
 const twelve={rules:[{dimension:'animal_count',unit:'head',value:12,mode:'satisfies'}]};
 assert.ok(filterMeasures([a27],twelve).length);
 assert.equal(filterMeasures([a27],{rules:[{...twelve.rules[0],value:9}]}).length,0);
 for(const animal of ['sheep','goat','Mutterschaf'])assert.ok(filterMeasures([a27],{rules:[{...twelve.rules[0],animal}]}).length,animal);
 const source=matchingRequirements(a27,twelve.rules[0])[0];
 assert.match(source.text,/mindestens 10 Mutterschafe/);
 assert.ok(source.source_refs.some(ref=>{const a=catalogue.annotationById.get(ref);return a.doc==='doc-02'&&a.page===6&&a.boxes.length;}));
});
test('An animal filter without a numeric value finds documented goats without inventing a count',()=>{
 const goat= catalogue.measures.find(m=>m.region==='NW'&&m.code==='5500');assert.ok(goat);
 assert.ok(filterMeasures([goat],{rules:[{dimension:'animal_count',animal:'goat',unit:'head',value:''}]}).length);
 assert.equal(filterMeasures([goat],{rules:[{dimension:'animal_count',animal:'goat',unit:'head',value:12}]}).length,0);
});
test('Units: hectares convert to square metres; GV, RGV, heads and density stay separate',()=>{
 assert.equal(convertUnit(1,'ha','m2'),10000);assert.equal(convertUnit(12,'head','animal'),12);
 assert.equal(valueSatisfies({dimension:'area',operator:'lte',value:10000,unit:'m2'},'abc','ha'),false);
 for(const [from,to] of [['gv','rgv'],['gv/ha','rgv/ha'],['tree','head'],['head/ha','head']])assert.equal(convertUnit(12,from,to),null);
});
test('Annual mowing dates and windows crossing New Year use calendar order',()=>{
 const c={dimension:'date',operator:'gte',value:'06-15',unit:'date'};
 assert.equal(valueSatisfies(c,'2026-06-15'),true);assert.equal(valueSatisfies(c,'2026-06-14'),false);
 const winter={dimension:'date',operator:'between',value:'11-01',max_value:'02-15',unit:'date'};
 assert.equal(valueSatisfies(winter,'2026-01-20'),true);assert.equal(valueSatisfies(winter,'2026-07-01'),false);
});
test('Species and numeric value must match the SAME typed condition',()=>{
 const m={...a27,requirements:[{id:'req-test',text:'Test fixture',constraints:[{dimension:'animal_count',animal_types:['goat'],value:20,operator:'gte',unit:'head'},{dimension:'animal_count',animal_types:['cattle'],value:10,operator:'gte',unit:'head'}]}]};
 assert.equal(filterMeasures([m],{rules:[{dimension:'animal_count',animal:'goat',value:12,unit:'head'}]}).length,0);
});
test('Payment caps are not premiums: NW 5022 does not match >= 2000 EUR/ha',()=>{
 const m=catalogue.measures.find(m=>m.region==='NW'&&m.code==='5022');assert.ok(m);
 assert.ok(m.payments.some(p=>p.kind==='cap'&&p.amount>=2000));
 assert.equal(filterMeasures([m],{payUnit:'ha',payMin:2000}).length,0);
});
test('B48 basic premium is not displayed as an interval starting at its EMZ surcharge',()=>{
 const m=measure('by-2014-b48-2015');const text=paymentSummary(m).join(' ');
 assert.ok(!text.includes('15–600'),text);assert.match(text,/600/);
 assert.equal(filterMeasures([m],{payMin:14,payMax:16,payUnit:'ha'}).length,0);
});
test('Only a documented equation and comparable original variants yield a total',()=>{
 const p={id:'a',amount:100,currency:'EUR',unit:'ha',period:'year',kind:'base'},q={...p,id:'b',amount:70};
 assert.equal(calculateCombination({type:'combinable',status:'documented'},p,q).kind,'unknown');
 assert.equal(calculateCombination({type:'combinable',status:'documented',combination:{mode:'sum'}},p,{...q,unit:'tree'}).kind,'unknown');
 assert.equal(calculateCombination({type:'combinable',status:'inferred',combination:{mode:'sum'}},p,q).kind,'unknown');
 assert.equal(calculateCombination({type:'combinable',status:'documented',combination:{mode:'higher_only'}},p,q).amount,100);
 assert.equal(calculateCombination({type:'combinable',status:'documented',combination:{mode:'deduction',adjustment:30,payment_ids:['a','b']}},p,q).amount,140);
 assert.equal(calculateCombination({type:'combinable',status:'documented',combination:{mode:'deduction',adjustment:30,payment_ids:['a','b']}},p,{...q,id:'already-reduced',amount:40}).kind,'unknown');
});
test('Real B10+B35 2015 reduction gives 273 + 70 - 30 = 313, without double reduction',()=>{
 const a=measure('by-2014-b10-2015'),b=measure('by-2014-b35-2015');
 const r=catalogue.relations.find(r=>[r.from,r.to].includes(a.id)&&[r.from,r.to].includes(b.id)&&r.combination?.mode==='deduction');assert.ok(r);
 const pa=a.payments.find(p=>p.id==='by-2014-b10-2015-p1'),pb=b.payments.find(p=>p.id==='by-2014-b35-2015-p1');
 assert.equal(calculateCombination(r,pa,pb).amount,313);
 const reduced=b.payments.find(p=>p.amount===40);if(reduced)assert.equal(calculateCombination(r,pa,reduced).kind,'unknown');
});
test('All 16 states include the documented BB/BE editions; empty states and periods remain filterable',()=>{
 assert.equal(catalogue.regions.length,16);
 const berlin=filterMeasures(catalogue.measures,{region:'BE'});
 assert.deepEqual(berlin.map(m=>m.id).sort(),[
  'bb-2007-kulap-a1-2007','bb-2007-kulap-a2-2007','bb-2007-kulap-a3-2007',
  'bb-2007-kulap-a4-2007','bb-2007-kulap-a5-2007','bb-2007-kulap-b2-2007','bb-2007-kulap-c1-2007'
 ]);
 for(const m of berlin)assert.deepEqual(m.region_ids,['BB','BE']);
 assert.equal(filterMeasures(catalogue.measures,{region:'HH'}).length,0);
 assert.ok(catalogue.periods.some(p=>p.id==='p2000'));assert.equal(filterMeasures(catalogue.measures,{period:'p2000'}).length,0);
});
test('Classification status belongs to the selected scheme and code',()=>{
 const m={...a27,classifications:[{scheme:'capri',class_ids:['capri:example'],status:'proposed'},{scheme:'jrc',class_ids:[],status:'unresolved'}]};
 assert.equal(filterMeasures([m],{capri:'capri:example',classStatus:'unresolved'}).length,0);
 assert.equal(filterMeasures([m],{capri:'capri:example',classStatus:'proposed'}).length,1);
});
test('Agricultural wording does not create a sheep tag on a pond measure',()=>{
 const m=measure('by-2023-k76');
 assert.equal(filterMeasures([m],{rules:[{dimension:'animal_count',animal:'sheep',unit:'head',value:''}]}).length,0);
});
