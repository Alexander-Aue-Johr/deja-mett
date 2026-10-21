import * as THREE from '../vendor/three/three.module.min.js';
import {GLTFLoader} from '../vendor/three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from '../vendor/three/addons/utils/SkeletonUtils.js';
import {animalAssetPath,ANIMAL_ANIMATION_LIMIT,DEFAULT_MODEL_MIN_PIXELS} from './animal-illustrations.js';
import {animalIllustrations,animalModelBay} from './animal-display.js';

// Local source assets are loaded on demand and retained for this page. Clones share
// immutable geometries, materials and textures, but own their rig and mixer.
const sources=new Map(),loader=new GLTFLoader();
export async function loadAnimalSource(descriptor){
 if(!sources.has(descriptor.asset)){
  const url=new URL('../'+animalAssetPath(descriptor),import.meta.url);
  sources.set(descriptor.asset,loader.loadAsync(url.href).then(gltf=>{
   const clip=THREE.AnimationClip.findByName(gltf.animations,'idle');
   // Select a verified idle action by name; never play a whole FBX timeline.
   if(!clip||clip.duration<=0||clip.duration>30||!clip.tracks.length)throw new Error(`Kein geprüfter Idle-Clip: ${descriptor.file}`);
   gltf.scene.updateMatrixWorld(true);
   return {scene:gltf.scene,clip,animations:gltf.animations};
  }).catch(error=>{sources.delete(descriptor.asset);throw error;}));
 }
 return sources.get(descriptor.asset);
}

export function cloneAnimal(source){
 const object=SkeletonUtils.clone(source.scene),mixer=new THREE.AnimationMixer(object);
 const action=mixer.clipAction(source.clip);action.setLoop(THREE.LoopRepeat,Infinity);action.timeScale=.45;action.play();mixer.update(0);
 return {object,mixer,action,clip:source.clip};
}

/** FBX-derived assets can have scaled mesh nodes and a separately placed rig.
 * Refresh all bone matrices before measuring the current skinned pose. */
export function animalBounds(object){
 object.updateMatrixWorld(true);
 object.traverse(node=>{if(node.isSkinnedMesh){node.skeleton.update();node.computeBoundingBox();node.computeBoundingSphere();}});
 return new THREE.Box3().setFromObject(object);
}

export const modelActions=instance=>instance.actions||(instance.action?[instance.action]:[]);
export const modelMixers=instance=>instance.mixers||(instance.mixer?[instance.mixer]:[]);

/** Fit a complete composition once. A declared source plot replaces the display
 * disc and determines the horizontal centre; the recipe's relative sizes stay
 * intact. Tall or overhanging details still have a finite presentation envelope. */
export function fitModelInstance(instance,extent){
 const bounds=animalBounds(instance.object),size=bounds.getSize(new THREE.Vector3());
 const ground=instance.ground?.length?new THREE.Box3():null;
 for(const part of instance.ground||[])ground.union(animalBounds(part));
 const anchor=ground||bounds,center=anchor.getCenter(new THREE.Vector3());
 const floor=ground?ground.min.y:bounds.min.y;
 const groundSize=ground?.getSize(new THREE.Vector3());
 const scale=ground?Math.min(extent*1.2/Math.max(groundSize.x,groundSize.z,.001),
  extent*1.4/Math.max(size.y,.001),extent*1.5/Math.max(size.x,size.z,.001))
  :extent/Math.max(size.x,size.y,size.z,.001);
 instance.object.scale.setScalar(scale);instance.object.position.set(-center.x*scale,-floor*scale,-center.z*scale);
 return {scale,height:size.y*scale,targetY:((bounds.min.y+bounds.max.y)/2-floor)*scale,
  aspect:size.y/Math.max(size.x,size.z,.001),grounded:!!ground};
}
export function disposeModelInstance(instance){
 for(const mixer of modelMixers(instance)){mixer.stopAllAction();mixer.uncacheRoot(mixer.getRoot());}
 instance.group?.removeFromParent();
 // SkeletonUtils.clone shares geometries/materials. Only instance-owned
 // overrides and project symbols are disposed; source textures stay shared.
 const skeletons=new Set();instance.object.traverse(node=>{if(node.isSkinnedMesh)skeletons.add(node.skeleton);});
 for(const skeleton of skeletons)skeleton.dispose();
 for(const geometry of instance.ownedGeometries||[])geometry.dispose();
 for(const material of instance.ownedMaterials||[])material.dispose();
}

/** Single scene; no renderer, sound, locomotion or taxonomic interpretation. */
export class AtlasAnimalModels{
 constructor(graphics,{onChange,onError,index,loadSource=loadAnimalSource,cloneSource=cloneAnimal,resolveIllustrations=animalIllustrations}={}){
  this.index=index;
  this.graphics=graphics;this.onChange=onChange;this.onError=onError;this.loadSource=loadSource;this.cloneSource=cloneSource;this.resolveIllustrations=resolveIllustrations;
  this.instances=new Map();this.pending=new Map();this.wanted=new Map();
  this.failed=new Set();
  this.minPixels=DEFAULT_MODEL_MIN_PIXELS;this.revision=0;this.animations=true;this.enabled=true;this.disposed=false;this.lastTime=null;
  this.platformGeometry=new THREE.CylinderGeometry(64,68,5,32);
  this.platformMaterial=new THREE.MeshStandardMaterial({color:0x315266,roughness:.84,metalness:.12});
 }
 setOptions({models=true,animations=true,reducedMotion=false,minPixels=DEFAULT_MODEL_MIN_PIXELS}={}){
  this.minPixels=Math.max(2,Math.min(100,Number(minPixels)||DEFAULT_MODEL_MIN_PIXELS));
  if(models&&!this.enabled)this.failed.clear();
  this.enabled=!!models;this.animations=!!animations&&!reducedMotion;this.lastTime=null;
  for(const instance of this.instances.values()){for(const action of modelActions(instance))action.paused=!this.animations;instance.group.visible=this.enabled;}
  if(!this.enabled)this.clear();this.onChange?.();
 }
 /** Project the whole model bay, including its platform, rather than the text card.
  * A conservative box also covers idle motion without remeasuring skinned meshes. */
 footprint(card,bay,offset,camera){
  const radius=bay.modelSize*.85,points=[];
  for(const x of [-radius,radius])for(const y of [-8,bay.modelSize*1.15])for(const z of [-radius,radius]){
   const local=new THREE.Vector3(card.local.x+card.box.w/2+offset.x+x,card.local.y+offset.y+y,offset.z+z);
   const world=card.entry.details.localToWorld(local);
   points.push(this.graphics.project(world,camera,this.graphics.width,this.graphics.height));
  }
  const left=Math.min(...points.map(p=>p.x)),right=Math.max(...points.map(p=>p.x));
  const top=Math.min(...points.map(p=>p.y)),bottom=Math.max(...points.map(p=>p.y));
  return {visible:points.some(p=>p.visible)&&right>=0&&left<=this.graphics.width&&bottom>=0&&top<=this.graphics.height,
   pixels:Math.max(right-left,bottom-top)};
 }
 plans({selectedOccurrenceId,camera,mode='work'}={}){
  if(!camera)return [];
  camera.updateMatrixWorld();
  const plans=[];
  for(const card of this.graphics.occurrences.values()){
   if(!card.entry.details.visible)continue;
   const descriptors=this.resolveIllustrations(card.definitionId,this.index),bay=animalModelBay(descriptors.length);
   const selected=mode!=='overview'&&card.id===selectedOccurrenceId;
   for(const [position,descriptor]of descriptors.entries()){
    const key=card.id+'::'+descriptor.asset,offset=bay.offsets[position];
    const bounds=this.footprint(card,bay,offset,camera);
    // Hysteresis avoids load/release churn at the size boundary. Selection never
    // evicts a visible neighbour; only animation work has a fixed budget.
    const cutoff=this.minPixels*(this.instances.has(key)?.85:1);
    if(!bounds.visible||bounds.pixels<cutoff)continue;
    plans.push({key,card,descriptor,bay,offset,selected});
   }
  }
  return plans.sort((a,b)=>Number(b.selected)-Number(a.selected));
 }
 async sync(options={}){
  if(this.disposed||!this.enabled){this.clear();return;}
  const plans=this.plans(options);
  this.wanted=new Map(plans.map(plan=>[plan.key,plan]));
  for(const [key,instance]of this.instances){
   if(this.wanted.has(key))continue;
   this.release(instance);this.instances.delete(key);
  }
  const tasks=[];
  for(const plan of plans){
   const existing=this.instances.get(plan.key);
   if(existing){existing.selected=plan.selected;continue;}
   if(this.failed.has(plan.descriptor.asset))continue;
   if(!this.pending.has(plan.key)){
    const revision=this.revision;
    const task=this.create(plan,revision).finally(()=>{
     if(this.pending.get(plan.key)===task)this.pending.delete(plan.key);
    });
    this.pending.set(plan.key,task);
   }
   tasks.push(this.pending.get(plan.key));
  }
  await Promise.allSettled(tasks);
 }
 async create(plan,revision){
  const {key,descriptor}=plan;
  try{
   const source=await this.loadSource(descriptor);
   const current=this.wanted.get(key);
   if(this.disposed||revision!==this.revision||!this.enabled||!current||this.instances.has(key))return;
   const {card,bay,offset,selected}=current;
   const instance=this.cloneSource(source),group=new THREE.Group();group.name=`animal-illustration:${card.definitionId}:${descriptor.asset}`;
   const presentation=fitModelInstance(instance,bay.modelSize);
   const orientation=new THREE.Group();orientation.rotation.y=.58;orientation.add(instance.object);group.add(orientation);
   if(!presentation.grounded){
    const platform=new THREE.Mesh(this.platformGeometry,this.platformMaterial);platform.name='illustration-display-disc';
    platform.scale.set(bay.modelSize/106,1,bay.modelSize/106);platform.position.y=-2.5;group.add(platform);
   }
   group.position.set(card.local.x+card.box.w/2+offset.x,card.local.y+offset.y,offset.z);card.entry.details.add(group);
   Object.assign(instance,{id:key,definitionId:card.definitionId,group,card,descriptor,bay,offset,selected,illustration:true,presentation,overview:!!current.overview});
   for(const action of modelActions(instance))action.paused=!this.animations;this.instances.set(key,instance);this.onChange?.();
  }catch(error){
   if(!this.disposed&&revision===this.revision&&this.wanted.has(key)){this.failed.add(descriptor.asset);this.onError?.(error,descriptor);}
  }
 }
 tick(time,camera){
  const delta=this.lastTime==null?0:Math.min(.08,Math.max(0,(time-this.lastTime)/1000));this.lastTime=time;
  let active=false,animated=0;
  const ordered=[...this.instances.values()].sort((a,b)=>Number(b.selected)-Number(a.selected));
  for(const instance of ordered){
   const bounds=this.footprint(instance.card,instance.bay,instance.offset,camera);
   const visible=this.enabled&&instance.card.entry.details.visible&&bounds.visible&&bounds.pixels>=(instance.overview?4:this.minPixels*.85);
   const actions=modelActions(instance),mixers=modelMixers(instance);
   instance.group.visible=visible;
   for(const [i,action]of actions.entries()){
    const animate=visible&&this.animations&&animated<ANIMAL_ANIMATION_LIMIT;action.paused=!animate;
    if(animate){mixers[i]?.update(delta);active=true;animated++;}
   }
  }
  return active;
 }
 pause(){this.lastTime=null;}
 release(instance){
  disposeModelInstance(instance);
 }
 clear(){this.revision++;for(const instance of this.instances.values())this.release(instance);this.instances.clear();this.wanted.clear();this.pending.clear();this.lastTime=null;}
 dispose(){this.disposed=true;this.clear();this.platformGeometry.dispose();this.platformMaterial.dispose();}
}
