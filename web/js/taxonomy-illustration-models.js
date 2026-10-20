import * as THREE from '../vendor/three/three.module.min.js';
import {GLTFLoader} from '../vendor/three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from '../vendor/three/addons/utils/SkeletonUtils.js';
import {AtlasAnimalModels,loadAnimalSource,cloneAnimal,animalBounds} from './taxonomy-animal-models.js';
import {taxonomyIllustrations} from './taxonomy-illustrations.js';
import {createIllustrationPrimitive} from './taxonomy-illustration-primitives.js';

const loader=new GLTFLoader(),sources=new Map();
export const MODEL_DOWNLOAD_HINT='python download_taxonomy_models.py';

/** Explicit clip names only; a static source is valid without an idle action. */
export function illustrationAssetSource(gltf,asset){
 const clip=asset.animation_clip?THREE.AnimationClip.findByName(gltf.animations||[],asset.animation_clip):null;
 if(asset.animation_clip&&(!clip||clip.duration<=0||!clip.tracks.length))throw new Error(`Animationsclip „${asset.animation_clip}“ fehlt: ${asset.title}`);
 gltf.scene.updateMatrixWorld(true);return {scene:gltf.scene,clip};
}

export async function loadIllustrationAsset(asset){
 const path=asset.entry_path;
 if(!path||/^(?:[a-z]+:|\/)|(?:^|\/)\.\.(?:\/|$)|\\/i.test(path))throw new Error('Ungültiger lokaler Modellpfad: '+asset.id);
 const key=path+'#'+(asset.animation_clip||'');
 if(!sources.has(key))sources.set(key,loader.loadAsync(new URL('../'+path,import.meta.url).href)
  .then(gltf=>illustrationAssetSource(gltf,asset)).catch(error=>{sources.delete(key);throw Object.assign(new Error(asset.legacy?`Ursprüngliches Tierasset „${asset.title}“ fehlt oder ist nicht lesbar. Datei aus dem Originalprojekt wiederherstellen.`:`3D-Modell „${asset.title}“ fehlt oder ist nicht lesbar. Im Projektordner ${MODEL_DOWNLOAD_HINT} ausführen.`,{cause:error}),{assetId:asset.id,assetTitle:asset.title,assetLegacy:!!asset.legacy});}));
 return sources.get(key);
}

export async function loadIllustrationSource(descriptor,{loadAsset=loadIllustrationAsset}={}){
 if(!descriptor.recipe)return loadAnimalSource(descriptor);
 const parts=await Promise.all(descriptor.recipe.components.map(async component=>{
  if(component.primitive)return {component};
  const asset=descriptor.assets.get(component.asset_id);if(!asset)throw new Error('Modellmetadaten fehlen: '+component.asset_id);
  return {component,asset,source:await loadAsset(asset)};
 }));
 return {kind:'composition',parts};
}

export function cloneIllustration(source){
 if(source.kind!=='composition')return cloneAnimal(source);
 const object=new THREE.Group(),actions=[],mixers=[],ownedGeometries=new Set(),ownedMaterials=new Set();
 for(const {component,source:part}of source.parts){
  let content;
  if(component.primitive){
   const primitive=createIllustrationPrimitive(component.primitive);content=primitive.object;
   for(const geometry of primitive.geometries)ownedGeometries.add(geometry);
   for(const material of primitive.materials)ownedMaterials.add(material);
  }else{
   content=SkeletonUtils.clone(part.scene);
   if(part.clip){const mixer=new THREE.AnimationMixer(content),action=mixer.clipAction(part.clip);action.setLoop(THREE.LoopRepeat,Infinity);action.timeScale=.45;action.play();mixer.update(0);actions.push(action);mixers.push(mixer);}
  }
  if(component.material){
   const copies=new Map();
   content.traverse(node=>{
    if(!node.isMesh)return;
    const change=original=>{
     if(copies.has(original))return copies.get(original);
     // Source materials and textures remain immutable across scenes/recipes.
     const material=ownedMaterials.has(original)?original:original.clone();ownedMaterials.add(material);copies.set(original,material);
     const override=component.material;
     if(override.color&&material.color){material.color.set(override.color);material.vertexColors=false;material.map=null;}
     if(override.roughness!=null)material.roughness=override.roughness;
     if(override.metalness!=null)material.metalness=override.metalness;
     if(override.opacity!=null){material.opacity=override.opacity;material.transparent=override.opacity<1;material.depthWrite=override.opacity>=1;}
     return material;
    };
    node.material=Array.isArray(node.material)?node.material.map(change):change(node.material);
   });
  }
  const bounds=animalBounds(content),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
  const normal=1/Math.max(size.x,size.y,size.z,.001),normalised=new THREE.Group(),frame=new THREE.Group();
  normalised.add(content);normalised.scale.setScalar(normal);normalised.position.copy(center.multiplyScalar(-normal));frame.add(normalised);
  frame.position.fromArray(component.position||[0,0,0]);frame.rotation.fromArray([...(component.rotation||[0,0,0]),'XYZ']);
  if(Array.isArray(component.scale))frame.scale.fromArray(component.scale);else frame.scale.setScalar(component.scale??1);
  object.add(frame);
 }
 return {object,actions,mixers,ownedGeometries,ownedMaterials};
}

export class AtlasIllustrationModels extends AtlasAnimalModels{
 constructor(graphics,options={}){super(graphics,{resolveIllustrations:taxonomyIllustrations,loadSource:loadIllustrationSource,cloneSource:cloneIllustration,...options});}
}
