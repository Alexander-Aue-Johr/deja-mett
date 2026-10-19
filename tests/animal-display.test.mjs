import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {animalIllustration} from '../web/js/animal-illustrations.js';
import {animalIllustrations,animalModelBay,chapterAnimalIllustrations} from '../web/js/animal-display.js';

const registry=JSON.parse(fs.readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
const index=taxonomyIndex(registry,'eurostat_animals');
const id=code=>'eurostat:animals:'+code;

test('broad pig and cattle classes have explicitly marked display examples',()=>{
 for(const [code,modelCode]of [['A2000','A2500'],['A2000_ORG','A2500'],['A3000','A3100'],['A3000_ORG','A3100']]){
  const models=animalIllustrations(id(code),index),expected=animalIllustration(id(modelCode),index);
  assert.equal(models.length,1,code);
  assert.equal(models[0].asset,expected.asset,code);
  assert.equal(models[0].representedClassId,id(code));
  assert.equal(models[0].modelClassId,id(modelCode));
  assert.equal(models[0].representative,true);
 }
 // A broad illustration is not a fallback rule for an unrepresented species.
 assert.equal(animalIllustration(id('A2000'),index),null);
 assert.deepEqual(animalIllustrations(id('A2400'),index),[]);
});

test('limited livestock shows all four documented animal members',()=>{
 const before=JSON.stringify(registry);
 const models=animalIllustrations(id('A0020'),index);
 assert.deepEqual(new Set(models.map(model=>model.representedClassId)),
  new Set(['A2000','A3000','A4100','A4200'].map(id)));
 assert.equal(new Set(models.map(model=>model.asset)).size,4);
 assert.equal(models.find(model=>model.representedClassId===id('A4100')).representative,false);
 assert.equal(JSON.stringify(registry),before,'Display resolution never changes the registry');
});

test('cattle age and production classes receive examples without giving buffaloes a house-cow model',()=>{
 for(const code of ['A2030','A2030B','A2030C','A2100','A2200','A2000X2300F']){
  const models=animalIllustrations(id(code),index);assert.equal(models.length,1,code);
  assert.equal(models[0].representative,true,code);
 }
 for(const code of ['A2400','A2410','A2410_ORG','A2420','A2421'])assert.deepEqual(animalIllustrations(id(code),index),[],code);
 assert.equal(animalIllustrations(id('A2010'),index)[0].asset,'calf');
 const models=chapterAnimalIllustrations(index,[id('A2030'),id('A2030B'),id('A2030C'),id('A5130')]);
 assert.equal(models[0].asset,'highlandcow');assert.equal(models[0].frequency,3);
 assert.equal(models.length,2);
});

test('an exact or nearest inherited illustration wins over group expansion',()=>{
 for(const code of ['A4100','A4121','A2511','A2300F_ORG']){
  const own=animalIllustration(id(code),index),models=animalIllustrations(id(code),index);
  assert.equal(models.length,1,code);
  assert.equal(models[0].asset,own.asset,code);
  assert.equal(models[0].representedClassId,id(code));
  assert.equal(models[0].representative,false);
 }
 const edge=(from,to,type)=>({from,to,type,hierarchy_eligible:type==='subclass_of'});
 const fixture={tree:{graph:{relations:[
  edge('lamb','young','subclass_of'),edge('young',id('A4100'),'subclass_of'),
  edge(id('A4200'),'lamb','member_of'),
 ]}}};
 const models=animalIllustrations('lamb',fixture);
 assert.equal(models.length,1);
 assert.equal(models[0].asset,animalIllustration(id('A4100'),index).asset);
});

test('group resolution follows only documented membership or components, deduplicates assets and handles cycles',()=>{
 const edge=(from,to,type='member_of')=>({from,to,type});
 const fixture={tree:{graph:{relations:[
  edge('nested','group'),edge(id('A4100'),'nested'),
  edge(id('A4200'),'group','component_of'),
  edge(id('A4100'),'group'),edge('group','nested'),
  edge(id('A3100'),'group','overlaps'),
  edge(id('A6710'),'group','reporting_unit_of'),
  edge(id('A2500'),'group','subclass_of'),
 ]}}};
 const models=animalIllustrations('group',fixture);
 assert.deepEqual(models.map(model=>model.asset),[
  animalIllustration(id('A4100'),index).asset,
  animalIllustration(id('A4200'),index).asset,
 ]);
 assert.deepEqual(animalIllustrations('unknown',fixture),[]);
 assert.deepEqual(animalIllustrations('fish',index),[]);
});

test('model bays retain the existing single-model position and fit complete groups into a bounded grid',()=>{
 const none=animalModelBay(0);
 assert.equal(none.width,0);assert.deepEqual(none.offsets,[]);
 assert.deepEqual(animalModelBay(-1),none);
 assert.deepEqual(animalModelBay(Infinity),none);
 assert.deepEqual(animalModelBay(1).offsets,[{x:82,y:-48,z:64}]);
 const four=animalModelBay(4);
 assert.equal(four.columns,2);assert.equal(four.rows,2);assert.equal(four.offsets.length,4);
 assert.equal(new Set(four.offsets.map(({x,y})=>`${x}:${y}`)).size,4);
 for(const count of [2,3,4,5,10,15]){
  const bay=animalModelBay(count);
  assert.ok(bay.columns<=3);assert.equal(bay.offsets.length,count);
  assert.ok(bay.width<=190,'The complete group fits the reserved Eurostat gap');
  for(const offset of bay.offsets){
   assert.ok(offset.x-bay.modelSize/2>0,'Models stay to the right of the text');
   assert.ok(offset.x+bay.modelSize/2<=bay.width);
   assert.ok(Math.abs(offset.y+bay.modelSize/2)+bay.modelSize/2<=bay.height/2);
  }
 }
});
