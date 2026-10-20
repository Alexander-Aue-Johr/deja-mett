import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../web/vendor/three/three.module.min.js';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {taxonomyIllustrations} from '../web/js/taxonomy-illustrations.js';
import {illustrationAssetSource,loadIllustrationSource,cloneIllustration,AtlasIllustrationModels,loadIllustrationAsset} from '../web/js/taxonomy-illustration-models.js';
import {createIllustrationPrimitive,ILLUSTRATION_PRIMITIVES} from '../web/js/taxonomy-illustration-primitives.js';
import {animalBounds,disposeModelInstance,modelActions} from '../web/js/taxonomy-animal-models.js';
import {ANIMAL_MODEL_LIMIT,ANIMAL_ANIMATION_LIMIT} from '../web/js/animal-illustrations.js';

function assetFixture(t,{animated=false}={}){
 const scene=new THREE.Group(),geometry=new THREE.BoxGeometry(2,4,1),material=new THREE.MeshStandardMaterial({color:0x3366cc});
 const body=new THREE.Mesh(geometry,material);body.name='body';body.position.set(1,3,-2);scene.add(body);
 const clip=animated?new THREE.AnimationClip('Idle',1,[new THREE.NumberKeyframeTrack('body.rotation[y]',[0,.5,1],[0,.2,0])]):null;
 t.after(()=>{geometry.dispose();material.dispose();});
 return {scene,clip,geometry,material,animations:clip?[clip]:[]};
}
function registryFixture(components,count=1){
 const nodes=Array.from({length:count},(_,i)=>({id:'jrc:class:'+i,code:String(i),kind:'class'}));
 const registry={schemes:{jrc:{root:nodes[0].id,nodes}},model_illustrations:{assets:[{id:'source',animation_clip:null}],recipes:[{id:'example',label:{de:'Beispiel'},components}],assignments:nodes.map(node=>({class_id:node.id,recipe_id:'example',kind:'illustration',note:{de:'Nur Illustration'}}))}};
 return taxonomyIndex(registry,'jrc');
}
function graphicsFixture(ids){
 const details=new THREE.Group(),entry={details},camera=new THREE.PerspectiveCamera(38,1.6,.25,150000);camera.position.set(0,0,1500);camera.lookAt(0,0,0);camera.updateMatrixWorld();
 const occurrences=new Map(ids.map(id=>[id,{id,definitionId:id,panelId:'panel',entry,box:{w:320,h:240},local:new THREE.Vector3()}]));
 const graphics={width:1600,height:1000,occurrences,worldPoint:()=>new THREE.Vector3(),cardCorners:()=>[new THREE.Vector3(-160,0,0),new THREE.Vector3(160,0,0)],isOccluded:()=>false,
  project(point,view,width,height){const p=point.clone().project(view);return{x:(p.x+1)*width/2,y:(1-p.y)*height/2,visible:p.z>=-1&&p.z<=1};}};
 return{graphics,camera,details,options:{camera,selectedOccurrenceId:ids[0],currentPanelId:'panel',visibleLabelIds:new Set(ids)}};
}

test('static GLBs load without idle while requested clip names are verified exactly',t=>{
 const fixture=assetFixture(t);
 assert.equal(illustrationAssetSource(fixture,{animation_clip:null}).clip,null);
 assert.throws(()=>illustrationAssetSource(fixture,{animation_clip:'idle',title:'Static'}),/Animationsclip/);
 const animated=assetFixture(t,{animated:true});assert.strictEqual(illustrationAssetSource(animated,{animation_clip:'Idle'}).clip,animated.clip);
 assert.throws(()=>illustrationAssetSource(animated,{animation_clip:'idle'}),/Animationsclip/);
});

test('local loader rejects URLs and parent traversal rather than downloading external runtime assets',async()=>{
 for(const path of ['https://example.org/model.glb','../outside.glb','/absolute.glb','assets/../../other.glb','assets\\model.glb'])await assert.rejects(loadIllustrationAsset({id:'unsafe',entry_path:path}),/Ungültiger lokaler Modellpfad/);
});

test('source meshes are normalised centrally before component position and scale',async t=>{
 const asset=assetFixture(t),index=registryFixture([{asset_id:'source',position:[2,3,4],scale:2}]);
 const source=await loadIllustrationSource(taxonomyIllustrations('jrc:class:0',index)[0],{loadAsset:async()=>asset}),instance=cloneIllustration(source);t.after(()=>disposeModelInstance(instance));
 const bounds=animalBounds(instance.object),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
 assert.ok(center.distanceTo(new THREE.Vector3(2,3,4))<1e-10);assert.equal(Math.max(size.x,size.y,size.z),2);assert.deepEqual(modelActions(instance),[]);
});

test('brown slurry materials never recolour blue water or another illustration',async t=>{
 const asset=assetFixture(t),index=registryFixture([{asset_id:'source',material:{color:'#735435',roughness:.15}}]);
 const texture=new THREE.Texture();asset.material.map=texture;asset.material.vertexColors=true;t.after(()=>texture.dispose());
 const source=await loadIllustrationSource(taxonomyIllustrations('jrc:class:0',index)[0],{loadAsset:async()=>asset});
 const first=cloneIllustration(source),second=cloneIllustration(source);t.after(()=>{disposeModelInstance(first);disposeModelInstance(second);});
 const mesh=instance=>{let found;instance.object.traverse(node=>{if(node.isMesh)found=node;});return found;};
 assert.equal(asset.material.color.getHexString(),'3366cc');assert.equal(mesh(first).material.color.getHexString(),'735435');
 assert.notStrictEqual(mesh(first).material,mesh(second).material);assert.strictEqual(mesh(first).geometry,asset.geometry);
 assert.equal(mesh(first).material.map,null);assert.equal(mesh(first).material.vertexColors,false);
 assert.strictEqual(asset.material.map,texture);assert.equal(asset.material.vertexColors,true,'The shared coloured source remains intact');
 mesh(first).material.color.set('#ffffff');assert.equal(mesh(second).material.color.getHexString(),'735435');assert.equal(asset.material.color.getHexString(),'3366cc');
});

test('disposing a scene releases its symbols and material overrides but preserves shared sources',async t=>{
 const asset=assetFixture(t),index=registryFixture([{asset_id:'source',material:{color:'#735435'}},{primitive:'cross'}]);
 const source=await loadIllustrationSource(taxonomyIllustrations('jrc:class:0',index)[0],{loadAsset:async()=>asset}),instance=cloneIllustration(source);
 let sourceGeometry=0,sourceMaterial=0,ownedGeometry=0,ownedMaterial=0;
 asset.geometry.addEventListener('dispose',()=>sourceGeometry++);asset.material.addEventListener('dispose',()=>sourceMaterial++);
 for(const geometry of instance.ownedGeometries)geometry.addEventListener('dispose',()=>ownedGeometry++);
 for(const material of instance.ownedMaterials)material.addEventListener('dispose',()=>ownedMaterial++);
 disposeModelInstance(instance);assert.equal(sourceGeometry,0);assert.equal(sourceMaterial,0);
 assert.equal(ownedGeometry,instance.ownedGeometries.size);assert.equal(ownedMaterial,instance.ownedMaterials.size);
});

test('every supported symbol has finite nonempty geometry and prohibition is an X',()=>{
 for(const name of ILLUSTRATION_PRIMITIVES){
  const primitive=createIllustrationPrimitive(name),bounds=animalBounds(primitive.object),size=bounds.getSize(new THREE.Vector3());
  assert.ok(Number.isFinite(size.length())&&size.length()>0,name);assert.ok(primitive.geometries.size>0,name);
  if(name==='cross')assert.deepEqual(primitive.object.children.map(child=>child.rotation.z),[Math.PI/4,-Math.PI/4]);
  for(const geometry of primitive.geometries)geometry.dispose();for(const material of primitive.materials)material.dispose();
 }
 assert.throws(()=>createIllustrationPrimitive('unregistered'),/Unbekanntes/);
});

test('static atlas recipes attach, stay visible and do not request an animation loop',async t=>{
 const index=registryFixture([{primitive:'plot'},{primitive:'water',scale:.5,position:[0,.4,0]}]),fixture=graphicsFixture([...index.nodes.keys()]);
 const models=new AtlasIllustrationModels(fixture.graphics,{index});t.after(()=>models.dispose());
 await models.sync(fixture.options);assert.equal(models.instances.size,1);
 assert.equal(models.tick(100,fixture.camera),false);assert.equal(models.tick(200,fixture.camera),false);
 const instance=[...models.instances.values()][0];assert.equal(instance.object.children.length,2);assert.equal(instance.group.visible,true);
 models.setOptions({models:false});assert.equal(models.instances.size,0);assert.equal(fixture.details.children.length,0);
});

test('model limit counts composition components and retains the selected class',async t=>{
 const index=registryFixture(Array.from({length:6},(_,i)=>({primitive:'leaf',position:[i*.2,0,0]})),12),ids=[...index.nodes.keys()],fixture=graphicsFixture(ids);
 fixture.options.selectedOccurrenceId=ids.at(-1);
 const models=new AtlasIllustrationModels(fixture.graphics,{index});t.after(()=>models.dispose());
 const plans=models.plans(fixture.options);assert.equal(plans.reduce((sum,p)=>sum+p.descriptor.instanceCost,0),ANIMAL_MODEL_LIMIT);assert.equal(plans[0].card.id,ids.at(-1));
 await models.sync(fixture.options);assert.equal(models.instances.size,4);
});

test('animation limit counts component mixers and prioritises selected recipes',async t=>{
 const asset=assetFixture(t,{animated:true}),index=registryFixture(Array.from({length:6},(_,i)=>({asset_id:'source',position:[i*.2,0,0]})),4),ids=[...index.nodes.keys()],fixture=graphicsFixture(ids);
 fixture.options.selectedOccurrenceId=ids.at(-1);
 const models=new AtlasIllustrationModels(fixture.graphics,{index,loadSource:descriptor=>loadIllustrationSource(descriptor,{loadAsset:async()=>asset})});t.after(()=>models.dispose());
 await models.sync(fixture.options);models.tick(100,fixture.camera);models.tick(200,fixture.camera);
 const instances=[...models.instances.values()],actions=instances.flatMap(modelActions);
 assert.equal(actions.filter(action=>!action.paused).length,ANIMAL_ANIMATION_LIMIT);
 assert.ok(modelActions(instances.find(i=>i.definitionId===ids.at(-1))).every(action=>!action.paused));
 assert.equal(new Set(instances.flatMap(i=>i.mixers)).size,24,'Each component owns its mixer');
 models.setOptions({animations:false});assert.ok(actions.every(action=>action.paused));assert.equal(models.tick(300,fixture.camera),false);
 models.setOptions({animations:true,reducedMotion:true});assert.equal(models.tick(400,fixture.camera),false);
});

test('missing optional models produce one actionable error without repeated network attempts',async t=>{
 const index=registryFixture([{asset_id:'source'}]),fixture=graphicsFixture([...index.nodes.keys()]);let requests=0,errors=0;
 const models=new AtlasIllustrationModels(fixture.graphics,{index,loadSource:async()=>{requests++;throw new Error('Run python download_taxonomy_models.py');},onError:error=>{errors++;assert.match(error.message,/download_taxonomy_models/);}});t.after(()=>models.dispose());
 await models.sync(fixture.options);await models.sync(fixture.options);assert.equal(requests,1);assert.equal(errors,1);assert.equal(models.instances.size,0);assert.equal(index.nodes.size,1);
 models.setOptions({models:false});models.setOptions({models:true});await models.sync(fixture.options);assert.equal(requests,2,'Explicitly re-enabling models can retry');
});
