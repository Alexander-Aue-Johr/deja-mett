import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../web/vendor/three/three.module.min.js';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {AtlasAnimalModels} from '../web/js/taxonomy-animal-models.js';
import {ANIMAL_ANIMATION_LIMIT} from '../web/js/animal-illustrations.js';

const registry=JSON.parse(fs.readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
const index=taxonomyIndex(registry,'eurostat_animals');
const id=code=>'eurostat:animals:'+code;

function deferred(){
 let resolve;
 const promise=new Promise(complete=>{resolve=complete;});
 return {promise,resolve};
}

function sourceFixture(t){
 const scene=new THREE.Group(),geometry=new THREE.BoxGeometry(1,2,1);
 const material=new THREE.MeshStandardMaterial(),body=new THREE.Mesh(geometry,material);
 body.name='body';scene.add(body);
 const clip=new THREE.AnimationClip('idle',1,[new THREE.NumberKeyframeTrack('body.position[x]',[0,.5,1],[0,.1,0])]);
 t.after(()=>{geometry.dispose();material.dispose();});
 return {scene,clip,animations:[clip]};
}

function graphicsFixture(){
 const group=new THREE.Group(),details=new THREE.Group();group.add(details);
 const entry={group,details},camera=new THREE.PerspectiveCamera(38,1.6,.25,150000);
 const graphics={
  width:1600,height:1000,occurrences:new Map(),
  worldPoint(key){return group.localToWorld(this.occurrences.get(key).local.clone());},
  cardCorners(key){
   const card=this.occurrences.get(key);
   return [[-1,-1],[-1,1],[1,-1],[1,1]].map(([x,y])=>group.localToWorld(
    card.local.clone().add(new THREE.Vector3(x*card.box.w/2,y*card.box.h/2,0))));
  },
  project(world,view,width,height){
   const point=world.clone().project(view);
   return {x:(point.x+1)*width/2,y:(1-point.y)*height/2,visible:point.z>=-1&&point.z<=1};
  },
  isOccluded(){return false;},
 };
 function card(definitionId,key=definitionId){
  const value={id:key,definitionId,panelId:'animals',entry,box:{w:320,h:240},local:new THREE.Vector3()};
  graphics.occurrences.set(key,value);return value;
 }
 function pixels(width){
  camera.position.set(0,0,320*graphics.height/(2*Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*width));
  camera.lookAt(0,0,0);camera.updateMatrixWorld();return camera;
 }
 pixels(200);
 const options=(selected=null)=>({selectedOccurrenceId:selected?.id,currentPanelId:'animals',camera,
  visibleLabelIds:new Set(graphics.occurrences.keys()),mode:'work'});
 return {graphics,camera,card,pixels,options,details};
}

function renderer(t,fixture,options={}){
 const models=new AtlasAnimalModels(fixture.graphics,options);
 t.after(()=>models.dispose());return models;
}

test('a selected aggregate creates a separate rig for every member beside its own card',async t=>{
 const fixture=graphicsFixture(),selected=fixture.card(id('A0020')),source=sourceFixture(t),requests=[];
 const models=renderer(t,fixture,{index,loadSource:async descriptor=>{requests.push(descriptor.asset);return source;}});
 await models.sync(fixture.options(selected));
 const instances=[...models.instances.values()];
 assert.equal(instances.length,4);
 assert.equal(new Set(requests).size,4);
 assert.deepEqual(new Set(instances.map(instance=>instance.descriptor.representedClassId)),
  new Set(['A2000','A3000','A4100','A4200'].map(id)));
 assert.equal(new Set(instances.map(instance=>instance.object)).size,4,'Every model owns its cloned rig');
 assert.equal(new Set(instances.map(instance=>instance.mixer)).size,4);
 for(const instance of instances){
  assert.equal(instance.group.parent,fixture.details);
  assert.ok(instance.group.position.x>selected.box.w/2);
  assert.equal(instance.definitionId,selected.definitionId,'An illustration keeps the aggregate identity');
 }
});

test('models follow their own projected size, independently of label visibility',async t=>{
 const fixture=graphicsFixture(),sheep=fixture.card(id('A4100')),source=sourceFixture(t);
 const models=renderer(t,fixture,{index,loadSource:async()=>source});
 models.setOptions({minPixels:80});
 fixture.pixels(100);assert.equal(models.plans(fixture.options()).length,0);
 fixture.pixels(200);await models.sync(fixture.options());assert.equal(models.instances.size,1);
 fixture.pixels(140);assert.equal(models.plans(fixture.options()).length,1,'A loaded model has size hysteresis');
 fixture.pixels(80);await models.sync(fixture.options());assert.equal(models.instances.size,0);
 fixture.pixels(200);
 fixture.graphics.isOccluded=()=>true;
 assert.equal(models.plans({...fixture.options(),visibleLabelIds:new Set()}).length,1,'Label suppression cannot hide a visible model');
 models.setOptions({minPixels:100});fixture.pixels(100);
 assert.equal(models.plans(fixture.options(sheep)).length,0,'Even selected models respect the size control');
 models.setOptions({minPixels:2});assert.equal(models.plans(fixture.options()).length,1,'Lowering the slider reveals smaller models');
});

test('partially visible model bays survive when their card centre leaves the viewport',async t=>{
 const fixture=graphicsFixture(),card=fixture.card(id('A4100')),source=sourceFixture(t);
 const models=renderer(t,fixture,{index,loadSource:async()=>source});
 fixture.pixels(200);
 card.local.x=-1500;
 assert.ok(fixture.graphics.project(fixture.graphics.worldPoint(card.id),fixture.camera,1600,1000).x<0);
 await models.sync(fixture.options());assert.equal(models.instances.size,1);
 models.tick(0,fixture.camera);assert.ok([...models.instances.values()][0].group.visible);
 card.local.x=-3000;await models.sync(fixture.options());assert.equal(models.instances.size,0);
});

test('selection and panning retain visible neighbouring rigs and repeated occurrences',async t=>{
 const fixture=graphicsFixture(),source=sourceFixture(t),left=fixture.card(id('A4100'),'left'),right=fixture.card(id('A4100'),'right');
 left.local.x=-400;right.local.x=400;
 const models=renderer(t,fixture,{index,loadSource:async()=>source});
 await models.sync(fixture.options(left));const originals=[...models.instances.values()];assert.equal(originals.length,2);
 await models.sync(fixture.options(right));
 assert.deepEqual(new Set(models.instances.values()),new Set(originals),'Selecting a neighbour reuses both rigs');
 fixture.camera.position.x+=100;fixture.camera.updateMatrixWorld();
 await models.sync(fixture.options(right));models.tick(0,fixture.camera);
 assert.deepEqual(new Set(models.instances.values()),new Set(originals),'Panning keeps both rigs alive');
 assert.ok(originals.every(instance=>instance.group.visible));
});

test('zooming into the overview reveals models without selecting a class',t=>{
 const fixture=graphicsFixture(),sheep=fixture.card(id('A4100')),models=renderer(t,fixture,{index});
 fixture.pixels(5);assert.equal(models.plans({...fixture.options(sheep),mode:'overview'}).length,0);
 fixture.pixels(100);const plans=models.plans({...fixture.options(sheep),mode:'overview'});
 assert.equal(plans.length,1);assert.equal(plans[0].selected,false);
});

test('repeated view updates share pending model requests and allocate each rig once',async t=>{
 const fixture=graphicsFixture(),selected=fixture.card(id('A0020')),source=sourceFixture(t),load=deferred();
 let requests=0;
 const models=renderer(t,fixture,{index,loadSource:()=>{requests++;return load.promise;}});
 const updates=[models.sync(fixture.options(selected)),models.sync(fixture.options(selected)),models.sync(fixture.options(selected))];
 assert.equal(requests,4);assert.equal(models.pending.size,4);
 load.resolve(source);await Promise.all(updates);
 assert.equal(models.instances.size,4);assert.equal(models.pending.size,0);
 const originals=[...models.instances.values()];
 await models.sync(fixture.options(selected));
 assert.equal(requests,4);assert.deepEqual([...models.instances.values()],originals);
});

test('closing during a model load cannot attach late models to the released scene',async t=>{
 const fixture=graphicsFixture(),selected=fixture.card(id('A4100')),source=sourceFixture(t),load=deferred();
 const models=renderer(t,fixture,{index,loadSource:()=>load.promise});
 const update=models.sync(fixture.options(selected));
 assert.equal(models.pending.size,1);
 models.dispose();load.resolve(source);await update;
 assert.equal(models.instances.size,0);assert.equal(models.pending.size,0);
 assert.equal(fixture.details.children.length,0);
});

test('a cleared generation cannot overwrite a newly opened model request',async t=>{
 const fixture=graphicsFixture(),selected=fixture.card(id('A4100')),source=sourceFixture(t);
 const oldLoad=deferred(),newLoad=deferred();let requests=0;
 const models=renderer(t,fixture,{index,loadSource:()=>++requests===1?oldLoad.promise:newLoad.promise});
 const oldUpdate=models.sync(fixture.options(selected));
 models.clear();const newUpdate=models.sync(fixture.options(selected));
 oldLoad.resolve(source);await oldUpdate;
 assert.equal(models.instances.size,0);assert.equal(models.pending.size,1);
 newLoad.resolve(source);await newUpdate;
 assert.equal(models.instances.size,1);assert.equal(models.pending.size,0);
});

test('selection preserves all visible neighbours, including repeated class occurrences',()=>{
 const fixture=graphicsFixture(),selected=fixture.card(id('A0020'));
 const relations=[...index.tree.graph.relations];
 for(let position=0;position<30;position++){
  const definitionId='nearby-'+position;fixture.card(definitionId);
  relations.push({from:definitionId,to:id('A4100'),type:'subclass_of',hierarchy_eligible:true});
 }
 const models=new AtlasAnimalModels(fixture.graphics,{index:{tree:{graph:{relations}}}});
 try{
  const plans=models.plans(fixture.options(selected));
  assert.equal(plans.length,34);
  assert.equal(models.plans(fixture.options()).length,34,'Changing selection does not evict neighbours');
  assert.equal(plans.filter(plan=>plan.selected).length,4);
  assert.ok(plans.slice(0,4).every(plan=>plan.selected));
 }finally{models.dispose();}
});

test('only eight visible idle animations run and selected group members receive priority',async t=>{
 const fixture=graphicsFixture(),source=sourceFixture(t);
 const members=['A4100','A4200','A3100','A6710','A2500','A2510','A2300F','A5210','A5220'];
 const selected=fixture.card('selected-group');fixture.card(id('A5310'));
 const groupedIndex={tree:{graph:{relations:members.map(code=>({from:id(code),to:'selected-group',type:'member_of'}))}}};
 const models=renderer(t,fixture,{index:groupedIndex,loadSource:async()=>source});
 await models.sync(fixture.options(selected));
 assert.equal(models.instances.size,10);
 // Loading order is not animation priority. Put the unselected model first.
 models.instances=new Map([...models.instances].reverse());
 models.tick(0,fixture.camera);assert.equal(models.tick(80,fixture.camera),true);
 const instances=[...models.instances.values()],running=instances.filter(instance=>!instance.action.paused);
 assert.equal(running.length,ANIMAL_ANIMATION_LIMIT);
 assert.ok(running.every(instance=>instance.selected));
 assert.ok(running.every(instance=>instance.mixer.time>0));
 assert.ok(instances.filter(instance=>!instance.selected).every(instance=>instance.action.paused));
 models.setOptions({animations:false});assert.equal(models.tick(160,fixture.camera),false);
 assert.ok(instances.every(instance=>instance.action.paused));
});
