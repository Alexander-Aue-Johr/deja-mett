import * as THREE from '../vendor/three/three.module.min.js';
import {GLTFLoader} from '../vendor/three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from '../vendor/three/addons/utils/SkeletonUtils.js';
import {animalIllustration,ANIMAL_MODEL_LIMIT} from './animal-illustrations.js';

// Local source assets are loaded on demand and retained for this page. Clones share
// immutable geometries, materials and textures, but own their rig and mixer.
const sources=new Map(),loader=new GLTFLoader();
export async function loadAnimalSource(descriptor){
 if(!sources.has(descriptor.asset)){
  const url=new URL(`../assets/animals/gobkit/${descriptor.file}`,import.meta.url);
  sources.set(descriptor.asset,loader.loadAsync(url.href).then(gltf=>{
   const clip=THREE.AnimationClip.findByName(gltf.animations,'idle');
   // The downloaded files were checked: four separate named actions. Playing
   // animations[0] or a fallback whole track could run attack/dead/walk.
   if(!clip||clip.duration<=0||clip.duration>2||!clip.tracks.length)throw new Error(`Kein geprüfter Idle-Clip: ${descriptor.file}`);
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

/** Single scene; no renderer, sound, locomotion or taxonomic interpretation. */
export class AtlasAnimalModels{
 constructor(graphics,{onChange,onError,index}={}){
  this.index=index;
  this.graphics=graphics;this.onChange=onChange;this.onError=onError;this.instances=new Map();this.pending=new Set();
  this.revision=0;this.animations=true;this.enabled=true;this.disposed=false;this.lastTime=null;
  this.platformGeometry=new THREE.CylinderGeometry(64,68,5,32);
  this.platformMaterial=new THREE.MeshStandardMaterial({color:0x315266,roughness:.84,metalness:.12});
 }
 setOptions({models=true,animations=true,reducedMotion=false}={}){
  this.enabled=!!models;this.animations=!!animations&&!reducedMotion;this.lastTime=null;
  for(const instance of this.instances.values()){instance.action.paused=!this.animations;instance.group.visible=this.enabled;}
  if(!this.enabled)this.clear();this.onChange?.();
 }
 async sync({selectedOccurrenceId,currentPanelId,isAssigned=()=>false,mode='work'}={}){
  const revision=++this.revision;
  if(this.disposed||!this.enabled||mode==='overview'){this.clear();return;}
  const active=this.graphics.occurrences.get(selectedOccurrenceId);
  const nearby=[...this.graphics.occurrences.values()].filter(card=>card.id!==selectedOccurrenceId&&card.panelId===currentPanelId&&isAssigned(card.definitionId))
   .sort((a,b)=>a.local.distanceToSquared(active?.local||new THREE.Vector3())-b.local.distanceToSquared(active?.local||new THREE.Vector3()));
  const candidates=[active,...nearby]
   .filter(card=>card&&card.panelId===currentPanelId&&animalIllustration(card.definitionId,this.index));
  const unique=new Set(),selected=candidates.filter(card=>{if(unique.has(card.definitionId))return false;unique.add(card.definitionId);return true;}).slice(0,ANIMAL_MODEL_LIMIT);
  const wanted=new Set(selected.map(card=>card.id));
  for(const [id,instance]of this.instances)if(!wanted.has(id)){this.release(instance);this.instances.delete(id);}
  await Promise.allSettled(selected.map(async card=>{
   if(this.instances.has(card.id))return;
   const descriptor=animalIllustration(card.definitionId,this.index);this.pending.add(card.id);
   try{
    const source=await loadAnimalSource(descriptor);
    if(this.disposed||revision!==this.revision||!this.enabled)return;
    if(this.instances.has(card.id))return;
    const instance=cloneAnimal(source),group=new THREE.Group();group.name=`animal-illustration:${card.definitionId}`;
    const bounds=animalBounds(instance.object),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
    const scale=Math.min(106/Math.max(size.x,size.z,.001),100/Math.max(size.y,.001));
    instance.object.scale.setScalar(scale);instance.object.position.set(-center.x*scale,-bounds.min.y*scale,-center.z*scale);
    const orientation=new THREE.Group();orientation.rotation.y=.58;orientation.add(instance.object);group.add(orientation);
    const platform=new THREE.Mesh(this.platformGeometry,this.platformMaterial);platform.position.y=-3.5;group.add(platform);
    // The model has a separate bay to the right of the text card. The Eurostat
    // layout reserves that horizontal space; no label shares the model face.
    group.position.set(card.local.x+card.box.w/2+82,card.local.y-48,64);card.entry.details.add(group);
    Object.assign(instance,{id:card.id,definitionId:card.definitionId,group,card,descriptor,illustration:true});
    instance.action.paused=!this.animations;this.instances.set(card.id,instance);this.onChange?.();
   }catch(error){if(!this.disposed&&revision===this.revision)this.onError?.(error,descriptor);}
   finally{this.pending.delete(card.id);}
  }));
 }
 tick(time,camera){
  const delta=this.lastTime==null?0:Math.min(.08,Math.max(0,(time-this.lastTime)/1000));this.lastTime=time;
  let active=false;
  for(const instance of this.instances.values()){
   const point=instance.group.getWorldPosition(new THREE.Vector3()),screen=this.graphics.project(point,camera,this.graphics.width,this.graphics.height);
   const visible=this.enabled&&instance.card.entry.details.visible&&screen.visible&&screen.x>-60&&screen.x<this.graphics.width+60&&screen.y>-60&&screen.y<this.graphics.height+60;
   instance.group.visible=visible;instance.action.paused=!this.animations||!visible;
   if(visible&&this.animations){instance.mixer.update(delta);active=true;}
  }
  return active;
 }
 pause(){this.lastTime=null;}
 release(instance){
  instance.mixer.stopAllAction();instance.mixer.uncacheRoot(instance.object);instance.group.removeFromParent();
  // SkeletonUtils.clone shares geometry/materials, never dispose them here.
  const skeletons=new Set();instance.object.traverse(node=>{if(node.isSkinnedMesh)skeletons.add(node.skeleton);});
  for(const skeleton of skeletons)skeleton.dispose();
 }
 clear(){this.revision++;for(const instance of this.instances.values())this.release(instance);this.instances.clear();this.lastTime=null;}
 dispose(){this.disposed=true;this.clear();this.platformGeometry.dispose();this.platformMaterial.dispose();}
}
