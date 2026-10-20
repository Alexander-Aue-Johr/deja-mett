import * as THREE from '../vendor/three/three.module.min.js';
import {GLTFLoader} from '../vendor/three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from '../vendor/three/addons/utils/SkeletonUtils.js';
import {animalAssetPath,ANIMAL_MODEL_LIMIT,ANIMAL_ANIMATION_LIMIT} from './animal-illustrations.js';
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
  this.revision=0;this.animations=true;this.enabled=true;this.disposed=false;this.lastTime=null;
  this.platformGeometry=new THREE.CylinderGeometry(64,68,5,32);
  this.platformMaterial=new THREE.MeshStandardMaterial({color:0x315266,roughness:.84,metalness:.12});
 }
 setOptions({models=true,animations=true,reducedMotion=false}={}){
  if(models&&!this.enabled)this.failed.clear();
  this.enabled=!!models;this.animations=!!animations&&!reducedMotion;this.lastTime=null;
  for(const instance of this.instances.values()){for(const action of modelActions(instance))action.paused=!this.animations;instance.group.visible=this.enabled;}
  if(!this.enabled)this.clear();this.onChange?.();
 }
 plans({selectedOccurrenceId,currentPanelId,isAssigned=()=>false,camera,visibleLabelIds,mode='work'}={}){
  if(!camera)return [];
  const {width,height}=this.graphics,candidates=[],retainedCards=new Set([...this.instances.values()].map(instance=>instance.card.id));
  camera.updateMatrixWorld();
  for(const card of this.graphics.occurrences.values()){
   if(!card.entry.details.visible)continue;
   const selected=mode!=='overview'&&card.id===selectedOccurrenceId;
   if(!selected&&visibleLabelIds&&!visibleLabelIds.has(card.id))continue;
   const descriptors=this.resolveIllustrations(card.definitionId,this.index);
   if(!descriptors.length)continue;
   const point=this.graphics.worldPoint(card.id),screen=this.graphics.project(point,camera,width,height);
   if(!screen.visible||screen.x<0||screen.x>width||screen.y<0||screen.y>height)continue;
   const corners=this.graphics.cardCorners(card.id).map(p=>this.graphics.project(p,camera,width,height));
   const pixels=Math.max(...corners.map(p=>p.x))-Math.min(...corners.map(p=>p.x));
   const retained=retainedCards.has(card.id);
   // Hysteresis avoids repeated load/release at a zoom boundary.
   if(!selected&&pixels<(retained?130:160))continue;
   candidates.push({card,descriptors,selected,
    priority:selected?1000:isAssigned(card.definitionId)?700:card.panelId===currentPanelId?300:100,
    distance:Math.hypot(screen.x-width/2,screen.y-height/2)});
  }
  candidates.sort((a,b)=>b.priority-a.priority||a.distance-b.distance);
  const plans=[],seen=new Set();let cost=0;
  for(const {card,descriptors,selected}of candidates){
   if(seen.has(card.definitionId)||this.graphics.isOccluded(card.id,camera,width,height))continue;
   seen.add(card.definitionId);
   const bay=animalModelBay(descriptors.length);
   const componentCost=descriptors.reduce((sum,descriptor)=>sum+(descriptor.instanceCost||1),0);
   if(!selected&&cost+componentCost>ANIMAL_MODEL_LIMIT)continue;
   cost+=componentCost;
   for(const [position,descriptor]of descriptors.entries()){
    plans.push({key:card.id+'::'+descriptor.asset,card,descriptor,bay,offset:bay.offsets[position],selected});
   }
  }
  return plans;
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
   const bounds=animalBounds(instance.object),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
   const scale=Math.min(bay.modelSize/Math.max(size.x,size.z,.001),bay.modelSize/Math.max(size.y,.001));
   instance.object.scale.setScalar(scale);instance.object.position.set(-center.x*scale,-bounds.min.y*scale,-center.z*scale);
   const orientation=new THREE.Group();orientation.rotation.y=.58;orientation.add(instance.object);group.add(orientation);
   const platform=new THREE.Mesh(this.platformGeometry,this.platformMaterial);
   platform.scale.set(bay.modelSize/106,1,bay.modelSize/106);platform.position.y=-3.5;group.add(platform);
   group.position.set(card.local.x+card.box.w/2+offset.x,card.local.y+offset.y,offset.z);card.entry.details.add(group);
   Object.assign(instance,{id:key,definitionId:card.definitionId,group,card,descriptor,selected,illustration:true});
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
   const point=instance.group.getWorldPosition(new THREE.Vector3()),screen=this.graphics.project(point,camera,this.graphics.width,this.graphics.height);
   const visible=this.enabled&&instance.card.entry.details.visible&&screen.visible&&screen.x>-60&&screen.x<this.graphics.width+60&&screen.y>-60&&screen.y<this.graphics.height+60;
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
