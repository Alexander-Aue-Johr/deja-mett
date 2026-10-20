import * as THREE from '../vendor/three/three.module.min.js';
import {ANIMAL_ILLUSTRATIONS,animalAssetPath,ANIMAL_MODEL_LIMIT,ANIMAL_ANIMATION_LIMIT} from './animal-illustrations.js';
import {animalBounds,modelActions,modelMixers,disposeModelInstance} from './taxonomy-animal-models.js';
import {loadIllustrationSource,cloneIllustration} from './taxonomy-illustration-models.js';
import {modelAvailabilityMessage} from './taxonomy-illustrations.js';

/** One transparent renderer serves chapter badges and the active inspector. */
export class AnimalPreviews{
 constructor(host,{onError}={}){
  this.host=host;this.records=new Map();this.pending=new Map();this.disposed=false;
  this.onError=onError;this.failed=new Map();
  this.descriptors=new Map(Object.values(ANIMAL_ILLUSTRATIONS).map(value=>[value.asset,value]));
  this.renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});
  this.renderer.setClearColor(0,0);this.renderer.autoClear=false;
  this.renderer.setPixelRatio(Math.min(globalThis.devicePixelRatio||1,1.5));
  this.renderer.outputColorSpace=THREE.SRGBColorSpace;
  this.renderer.domElement.className='animal-preview-canvas';
  this.renderer.domElement.setAttribute('aria-hidden','true');host.append(this.renderer.domElement);
  this.onContextLost=event=>{event.preventDefault();this.dispose();};
  this.renderer.domElement.addEventListener('webglcontextlost',this.onContextLost);
  this.scene=new THREE.Scene();this.scene.add(new THREE.HemisphereLight(0xe8f3ff,0x53626b,2.5));
  const light=new THREE.DirectionalLight(0xffffff,3);light.position.set(3,5,4);this.scene.add(light);
  this.camera=new THREE.PerspectiveCamera(32,1,.01,100);this.camera.position.set(3,2.2,5);this.camera.lookAt(0,.85,0);
  this.motion=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
  this.onMotion=()=>this.requestRender();this.motion?.addEventListener('change',this.onMotion);
  this.abort=new AbortController();const options={signal:this.abort.signal,passive:true};
  host.addEventListener('scroll',()=>this.requestRender(),{...options,capture:true});
  document.addEventListener('visibilitychange',()=>this.requestRender(),options);
  this.observer=new ResizeObserver(()=>this.requestRender());this.observer.observe(host);
  this.animations=true;
 }
 sync({animations=true,illustrations=[],language='de'}={}){
  if(this.disposed)return;
  this.animations=animations;this.language=language;
  this.descriptors=new Map([...Object.values(ANIMAL_ILLUSTRATIONS),...illustrations].map(value=>[value.asset,value]));
  let cost=0;
  const slots=[...this.host.querySelectorAll('[data-animal-preview]')].sort((a,b)=>Number(!!b.closest('.taxonomy-selection'))-Number(!!a.closest('.taxonomy-selection'))).filter(slot=>{
   const descriptor=this.descriptors.get(slot.dataset.animalPreview);if(!descriptor)return false;
   const components=descriptor.instanceCost||1;if(cost+components>ANIMAL_MODEL_LIMIT)return false;
   cost+=components;return true;
  });
  const wanted=new Set(slots);
  for(const [slot,record]of this.records)if(!wanted.has(slot)){this.release(record);this.records.delete(slot);}
  for(const slot of slots){
   if(this.records.has(slot)||this.pending.has(slot))continue;
   const descriptor=this.descriptors.get(slot.dataset.animalPreview);if(!descriptor)continue;
   if(this.failed.has(descriptor.asset)){this.showFallback(slot,descriptor,this.failed.get(descriptor.asset));continue;}
   const task=loadIllustrationSource(descriptor).then(source=>{
    if(this.disposed||!slot.isConnected||!this.host.contains(slot))return;
    const record=cloneIllustration(source),bounds=animalBounds(record.object),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
    const scale=1.8/Math.max(size.x,size.y,size.z,.001);
    record.object.scale.setScalar(scale);record.object.position.set(-center.x*scale,-bounds.min.y*scale,-center.z*scale);
    const group=new THREE.Group();group.rotation.y=.15;group.add(record.object);group.visible=false;this.scene.add(group);
    Object.assign(record,{group,slot,targetY:size.y*scale/2,elevation:size.y/Math.max(size.x,size.z,.001)<.35?3.3:1.35});this.records.set(slot,record);slot.classList.add('is-rendered');this.requestRender();
   }).catch(error=>{
    if(this.disposed||!slot.isConnected)return;
    this.failed.set(descriptor.asset,error);this.showFallback(slot,descriptor,error);this.onError?.(error,descriptor);
   }).finally(()=>this.pending.delete(slot));
   this.pending.set(slot,task);
  }
  this.requestRender();
 }
 showFallback(slot,descriptor,error){
  if(!descriptor.recipe){const image=document.createElement('img');image.src=animalAssetPath(descriptor,{preview:true});image.alt='';slot.replaceChildren(image);return;}
  const text=document.createElement('span');text.className='taxonomy-model-unavailable';text.textContent=this.language==='en'?'3D model unavailable locally':'3D-Modell lokal nicht verfügbar';text.title=modelAvailabilityMessage(error,descriptor,this.language);slot.replaceChildren(text);slot.classList.add('is-unavailable');
 }
 requestRender(){
  if(this.frame)return;
  clearTimeout(this.timer);this.timer=null;
  if(this.disposed||document.hidden||!this.host.open)return;
  this.frame=requestAnimationFrame(time=>this.render(time));
 }
 render(time){
  this.frame=null;if(this.disposed||!this.host.open||document.hidden)return;
  const host=this.host.getBoundingClientRect(),width=host.width,height=host.height;
  if(!width||!height)return;
  const current=this.renderer.getSize(new THREE.Vector2());
  if(current.x!==width||current.y!==height)this.renderer.setSize(width,height,false);
  this.renderer.setScissorTest(false);this.renderer.setViewport(0,0,width,height);this.renderer.clear();
  const delta=this.lastTime==null?0:Math.min(.08,(time-this.lastTime)/1000);this.lastTime=time;
  const records=[...this.records.values()].sort((a,b)=>Number(!!b.slot.closest('.taxonomy-selection'))-Number(!!a.slot.closest('.taxonomy-selection')));
  for(const record of records)record.group.visible=false;
  let animated=0;
  for(const record of records){
   const {slot}=record,rect=slot.getBoundingClientRect();
   if(!rect.width||!rect.height||getComputedStyle(slot).visibility==='hidden')continue;
   const clip=(slot.closest('.taxonomy-selection')||slot.closest('.taxonomy-viewport')||this.host).getBoundingClientRect();
   const left=Math.max(rect.left,clip.left,host.left),right=Math.min(rect.right,clip.right,host.right);
   const top=Math.max(rect.top,clip.top,host.top),bottom=Math.min(rect.bottom,clip.bottom,host.bottom);
   if(right<=left||bottom<=top)continue;
   const mixers=modelMixers(record);
   for(const [i,action]of modelActions(record).entries()){
    const animate=this.animations&&!this.motion?.matches&&animated<ANIMAL_ANIMATION_LIMIT;
    action.paused=!animate;if(animate){mixers[i]?.update(delta);animated++;}
   }
   record.group.visible=true;
   this.camera.position.set(3,record.targetY+record.elevation,5);this.camera.lookAt(0,record.targetY,0);
   this.camera.aspect=rect.width/rect.height;this.camera.updateProjectionMatrix();
   this.renderer.setViewport(rect.left-host.left,height-(rect.bottom-host.top),rect.width,rect.height);
   this.renderer.setScissor(left-host.left,height-(bottom-host.top),right-left,bottom-top);this.renderer.setScissorTest(true);
   this.renderer.clearDepth();this.renderer.render(this.scene,this.camera);record.group.visible=false;
  }
  this.renderer.setScissorTest(false);
  if(animated)this.timer=setTimeout(()=>this.requestRender(),50);
 }
 release(record){
  record.slot.classList.remove('is-rendered');
  disposeModelInstance(record);
 }
 dispose(){
  if(this.disposed)return;
  this.disposed=true;clearTimeout(this.timer);if(this.frame)cancelAnimationFrame(this.frame);
  this.abort.abort();this.observer.disconnect();this.motion?.removeEventListener('change',this.onMotion);
  for(const record of this.records.values())this.release(record);this.records.clear();
  this.renderer.domElement.removeEventListener('webglcontextlost',this.onContextLost);
  this.renderer.dispose();this.renderer.forceContextLoss();this.renderer.domElement.remove();
 }
}
