import * as THREE from '../vendor/three/three.module.min.js';
import {buildAtlas,occurrenceForDefinition,pathForOccurrence,parentOptionsForOccurrence,navigateAtlas,relatedRelations,atlasRelationParticipants,atlasRelationText,relationOccurrences} from './taxonomy-atlas-model.js';
import {AtlasScene} from './taxonomy-atlas-scene.js';
import {AtlasCameraRig,ATLAS_CAMERA_FOV} from './taxonomy-atlas-camera.js';
import {AtlasLabels} from './taxonomy-atlas-labels.js';
import {animalDisplayPreferences} from './animal-illustrations.js';
import {animalModelBay} from './animal-display.js';
import {ILLUSTRATED_SCHEMES,taxonomyIllustrations} from './taxonomy-illustrations.js';

const DEGREES=180/Math.PI;
const captions={
 subclass_of:['Unterkategorie','Subcategory'],member_of:['Gruppenmitgliedschaft','Group membership'],
 component_of:['Bestandteil eines Aggregats','Aggregate component'],mapped_to:['Dokumentierte Zuordnung','Documented mapping'],
 overlaps:['Überschneidung','Overlap'],reporting_unit_of:['Gesondertes Zählobjekt','Separate reporting unit'],
 mapping:['Gemeinsame Zuordnungszeile','Shared mapping row'],same_code:['Gleiches Kürzel ≠ gleiche Definition','Same code ≠ same definition'],
 produces:['Dokumentiertes Erzeugnis','Documented product'],uses:['Dokumentierte Vorleistung','Documented input'],
 occurrence:['Dieselbe qualifizierte Definition','Same qualified definition'],
};

/**
 * Dashboard adapter for a genuine WebGL atlas. It owns no taxonomy definitions.
 * Closing releases the renderer; opening rebuilds from deterministic source data.
 */
export class TaxonomyDepthView{
 constructor(viewport,callbacks={}){
  this.viewport=viewport;this.callbacks=callbacks;this.host=document.createElement('div');
  this.host.className='taxonomy-atlas-scene';this.host.hidden=true;
  Object.assign(this.host.style,{position:'absolute',inset:'0',overflow:'hidden'});viewport.append(this.host);
  this.history=new Map();this.trail=[];this.mode='work';this.comparisonIds=[];this.quality='balanced';this.visible=true;
  this.animalPreferences=animalDisplayPreferences();this.animalRequest=0;this.lastAnimalSync=-Infinity;this.animalViewportDirty=true;
  this.motion=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
  this.onMotionChange=()=>{if(this.motion?.matches)this.rig?.cancel();this.animals?.setOptions({...this.animalPreferences,reducedMotion:!!this.motion?.matches});this.requestRender();this.callbacks.onState?.();};
  this.motion?.addEventListener?.('change',this.onMotionChange);
  this.onVisibilityChange=()=>{if(document.hidden)this.pause();else this.requestRender();};
  document.addEventListener('visibilitychange',this.onVisibilityChange);
  this.observer=typeof ResizeObserver!=='undefined'?new ResizeObserver(()=>this.resize()):null;this.observer?.observe(viewport);
  this.intersection=typeof IntersectionObserver!=='undefined'?new IntersectionObserver(entries=>{
   this.visible=entries.some(entry=>entry.isIntersecting);if(this.visible)this.requestRender();else this.pause();
  }):null;this.intersection?.observe(this.host);
  this.abort=new AbortController();const options={signal:this.abort.signal};
  this.host.addEventListener('pointerdown',event=>{this.pointerStart={id:event.pointerId,x:event.clientX,y:event.clientY,button:event.button,rotate:event.altKey||event.shiftKey};},options);
  this.host.addEventListener('pointermove',event=>{
   if(!event.buttons)this.pointerStart=null;
   if(this.pointerStart&&this.pointerStart.id===event.pointerId&&Math.hypot(event.clientX-this.pointerStart.x,event.clientY-this.pointerStart.y)>4)this.pointerStart.moved=true;
   if(this.pointerStart?.moved){this.clearBridgeHover();return;}
   const label=event.target.closest('[data-occurrence-id]');
   if(label){this.labels.hideBridgeTooltip();if(this.graphics.highlightBridge(null,1,label.dataset.occurrenceId))this.requestRender({labels:false});return;}
   if(event.target!==this.graphics?.renderer.domElement){this.clearBridgeHover();return;}
   const rect=this.host.getBoundingClientRect();this.hoverPointer={x:event.clientX-rect.left,y:event.clientY-rect.top};
   if(!this.hoverFrame)this.hoverFrame=requestAnimationFrame(()=>{
    this.hoverFrame=null;if(this.host.hidden||!this.graphics||!this.rig)return;
    const card=this.graphics.pick(this.hoverPointer,this.rig.camera,this.graphics.width,this.graphics.height);
    if(card?.kind==='card'){this.labels.hideBridgeTooltip();if(this.graphics.highlightBridge(null,1,card.occurrenceId))this.requestRender({labels:false});return;}
    const hit=this.graphics.bridgeAt(this.hoverPointer,this.rig.camera,this.graphics.width,this.graphics.height);
    this.labels.showBridgeTooltip(hit,this.hoverPointer);
    if(this.graphics.highlightBridge(hit?.bridge.id||null,hit?.direction||1))this.requestRender({labels:false});
   });
  },options);
  this.host.addEventListener('pointerleave',()=>this.clearBridgeHover(),options);
  this.host.addEventListener('click',event=>this.click(event),options);
 }
 get camera(){return this.rig?.state||{k:1,x:0,y:0,targetX:0,targetY:0,targetZ:0,distance:1000,yaw:0,pitch:0};}
 get layout(){return this.atlas?.layouts.get(this.current?.id);}
 get language(){return this.callbacks.getLanguage?.()||'de';}
 viewportSize(){
  // Pointer coordinates, CSS labels and projection share fractional CSS pixels.
  // WebGLRenderer alone rounds the actual GPU drawing buffer to device pixels.
  const bounds=this.viewport.getBoundingClientRect();
  return {width:Math.max(1,bounds.width),height:Math.max(1,bounds.height)};
 }
 setIndex(index,selected){
  this.stopAnimation();this.animals?.dispose();this.animals=null;this.animalRequest++;this.index=index;this.atlas=buildAtlas(index);this.layers=this.atlas.panels;
  this.history.clear();this.trail=[];this.comparisonIds=[];this.mode='work';this.followedRelationId=null;
  const occurrence=occurrenceForDefinition(this.atlas,selected)||this.atlas.occurrences.values().next().value;
  this.selected=index?.nodes.has(selected)?selected:occurrence?.definitionId;
  this.selectedOccurrenceId=occurrence?.id||null;this.current=this.atlas.panelsById.get(occurrence?.panelId)||this.layers[0];
  this.needsSceneRebuild=true;if(this.graphics){this.graphics.setAtlas(this.atlas);this.needsSceneRebuild=false;this.labels.clear();}
 }
 ensureGraphics(){
  if(this.graphics)return;
  this.graphics=new AtlasScene(this.host,{quality:this.quality,onContextLost:error=>{this.pause();this.callbacks.onError?.(error);}});
  this.rig=new AtlasCameraRig({...this.viewportSize(),onChange:value=>{this.labelsDirty=true;this.callbacks.onCamera?.(value);}});
  this.labels=new AtlasLabels(this.host,{
   label:node=>this.callbacks.label?.(node)||node?.label||'',code:node=>this.callbacks.code?.(node)||node?.code||'',language:()=>this.language,
    count:id=>this.atlas.scheme==='eurostat_animals'?this.callbacks.count?.(id):null,modelsEnabled:()=>this.animalPreferences.models,
   onOccurrence:id=>this.chooseOccurrence(id),onPanel:id=>this.goToLayer(id),onBridge:(id,target)=>this.followRelation(id,target),
   onParent:id=>{this.labels.clearParents();this.chooseOccurrence(id);},
  });
  this.graphics.setAtlas(this.atlas);this.needsSceneRebuild=false;this.planes=this.graphics.panels;
  this.locator=document.createElement('button');this.locator.type='button';this.locator.className='taxonomy-atlas-locator';this.locator.dataset.atlasLocator='true';
  this.locator.innerHTML='<span class="atlas-locator-caption"></span>';
  Object.assign(this.locator.style,{position:'absolute',left:'13px',bottom:'13px',width:'200px',height:'141px',zIndex:'130',border:'1px solid #506e80',borderRadius:'7px',background:'transparent',color:'#bacdd9',textAlign:'left',padding:'7px 9px',display:'flex',alignItems:'flex-start',fontSize:'9px',letterSpacing:'.06em',cursor:'pointer',boxShadow:'0 6px 18px #0005'});
  this.host.append(this.locator);

  const bounds=this.graphics.worldBounds;
  this.rig.setBounds({minX:bounds.min.x-1800,maxX:bounds.max.x+1800,minY:bounds.min.y-1800,maxY:bounds.max.y+1800,
   minZ:bounds.min.z-1400,maxZ:bounds.max.z+1400,minDistance:10,maxDistance:Math.max(14000,bounds.getSize(new THREE.Vector3()).length()*3)});
  this.resize();
 }
 show(selected=this.selected){
  this.host.hidden=false;this.visible=true;
  if(!this.atlas?.panels.length)return this.selected;
  this.ensureGraphics();
  if(selected!==this.selected){const occurrence=occurrenceForDefinition(this.atlas,selected,this.current?.id);if(occurrence){this.selected=selected;this.selectedOccurrenceId=occurrence.id;this.current=this.atlas.panelsById.get(occurrence.panelId);}}
  this.mode='work';this.comparisonIds=[];this.render();
  if(this.selected===this.index.tree.root){this.overview({animate:false,history:false});}
  else this.focus({animate:false});return this.selected;
 }
 hide(){
  this.host.hidden=true;this.pause();this.pointerStart=null;this.labels?.dispose();this.labels=null;
  this.animalRequest++;this.animals?.dispose();this.animals=null;
  this.graphics?.dispose();this.graphics=null;this.rig=null;this.locator?.remove();this.locator=null;this.planes=new Map();
 }
 pause(){
  this.clearBridgeHover();
  if(this.animationFrame)cancelAnimationFrame(this.animationFrame);this.animationFrame=null;
  clearTimeout(this.animalViewportTimer);this.animalViewportTimer=null;
  clearTimeout(this.pulseTimer);this.pulseTimer=null;this.rig?.cancel();
  this.animals?.pause();
 }
 stopAnimation(){this.pause();}
 activePlane(){return this.graphics?.panels.get(this.current?.id);}
 snapshot(){return {selected:this.selected,occurrenceId:this.selectedOccurrenceId,panelId:this.current?.id,camera:this.rig?.snapshot(),mode:this.mode,comparisonIds:[...this.comparisonIds],comparisonRelationId:this.comparisonRelationId,comparisonIdentity:this.comparisonIdentity,followedRelationId:this.followedRelationId};}
 remember(){if(this.restoring)return;this.trail.push(this.snapshot());if(this.trail.length>40)this.trail.shift();}
 getSelectionContext(){
  const records=relatedRelations(this.atlas,this.selected),occurrences=this.atlas?.definitionOccurrences.get(this.selected)||[];
  return {occurrenceId:this.selectedOccurrenceId,path:this.selected===this.index?.tree.root?[]:pathForOccurrence(this.atlas,this.selectedOccurrenceId),
   otherOccurrences:occurrences.filter(id=>id!==this.selectedOccurrenceId).map(id=>this.atlas.occurrences.get(id)),
   relations:records.filter(record=>!record.participants),mappings:records.filter(record=>record.participants),
   panel:this.current,mode:this.mode,canGoBack:!!this.trail.length,followedRelationId:this.followedRelationId,
   origin:this.trail.at(-1)||null,comparisonIds:[...this.comparisonIds]};
 }
 publish(){this.callbacks.onState?.(this.getSelectionContext());}
 render({rebuild=false}={}){
  if(this.host.hidden||!this.atlas)return;
  this.ensureGraphics();
  if(this.needsSceneRebuild){this.graphics.setAtlas(this.atlas);this.labels.clear();this.needsSceneRebuild=false;}
  // Language and information changes update DOM labels, never scene positions.
  if(rebuild)this.labelsDirty=true;
  this.refreshFocus();this.requestRender();this.publish();
 }
 refreshFocus(){
  if(!this.graphics)return;
  const contextOnly=this.selected===this.index.tree.root;
  const path=contextOnly?[]:pathForOccurrence(this.atlas,this.selectedOccurrenceId),peerIds=contextOnly?[]:(this.atlas.definitionOccurrences.get(this.selected)||[]).filter(id=>id!==this.selectedOccurrenceId);
  this.pathIds=path.map(occurrence=>occurrence.id);
  this.graphics.setFocus({selectedOccurrenceId:contextOnly?null:this.selectedOccurrenceId,selectedId:this.selected,currentPanelId:this.current?.id,
   pathIds:this.pathIds,peerIds,comparisonIds:this.comparisonIds,mode:this.mode,isAssigned:id=>!!this.callbacks.isAssigned?.(id)});
  this.graphics.setBridges(this.bridgeSpecifications());this.labelsDirty=true;
  this.updateAnimals();
 }
 setAnimalOptions(options){
  Object.assign(this.animalPreferences,options);this.animals?.setOptions({...this.animalPreferences,reducedMotion:!!this.motion?.matches});
  this.updateAnimals();this.requestRender();
 }
 async updateAnimals(){
  if(!ILLUSTRATED_SCHEMES.includes(this.atlas?.scheme)||!this.graphics||this.host.hidden)return;
  if(!this.animalPreferences.models){this.animals?.clear();return;}
  const request=++this.animalRequest,graphics=this.graphics;
  try{
   if(!this.animals){
    const {AtlasIllustrationModels}=await import('./taxonomy-illustration-models.js');
    if(request!==this.animalRequest||this.host.hidden||graphics!==this.graphics)return;
    this.animals=new AtlasIllustrationModels(graphics,{index:this.index,onChange:()=>this.requestRender({labels:false}),onError:(error,descriptor)=>this.callbacks.onAnimalError?.(error,descriptor)});
   }
   this.animals.setOptions({...this.animalPreferences,reducedMotion:!!this.motion?.matches});
   await this.syncAnimalViewport(performance.now(),true);
  }catch(error){if(request===this.animalRequest)this.callbacks.onAnimalError?.(error);}
 }
 syncAnimalViewport(time,force=false){
  if(!this.animals||!this.rig||!this.graphics)return;
  if(!force&&!this.animalViewportDirty)return;
  if(!force&&time-this.lastAnimalSync<140){
   clearTimeout(this.animalViewportTimer);
   this.animalViewportTimer=setTimeout(()=>this.requestRender({labels:false}),150-(time-this.lastAnimalSync));
   return;
  }
  clearTimeout(this.animalViewportTimer);this.animalViewportTimer=null;
  this.lastAnimalSync=time;
  this.animalViewportDirty=false;
  const visibleLabelIds=new Set([...this.labels?.cards||[]].filter(([,button])=>!button.hidden&&button.style.visibility!=='hidden').map(([id])=>id));
  return this.animals.sync({selectedOccurrenceId:this.selectedOccurrenceId,currentPanelId:this.current?.id,
   mode:this.mode,camera:this.rig.camera,visibleLabelIds,isAssigned:id=>!!this.callbacks.isAssigned?.(id)});
 }
 bridgeSpecifications(){
  if(this.mode==='overview')return [];
  const specifications=[],records=relatedRelations(this.atlas,this.selected);
  const en=this.language==='en';
  for(const parent of parentOptionsForOccurrence(this.atlas,this.selectedOccurrenceId).filter(value=>!value.current)){
   specifications.push({id:`parent-path:${parent.occurrenceId}`,from:this.selectedOccurrenceId,to:parent.occurrenceId,
    type:'member_of',caption:en?'Alternative parent path':'Weiterer Elternpfad',targetId:parent.definitionId,
    targetOccurrenceId:parent.occurrenceId,explanation:en?'Documented parent membership':'Belegte übergeordnete Mitgliedschaft'});
  }
  if(this.mode==='compare'&&this.comparisonIdentity){
   return this.comparisonIds.filter(id=>id!==this.selectedOccurrenceId).map(id=>({
    id:`occurrence:${id}`,from:this.selectedOccurrenceId,to:id,type:'occurrence',directed:false,targetId:this.selected,
    targetOccurrenceId:id,caption:captions.occurrence[en?1:0],explanation:`${this.selected}\n${en?'One definition, separate documented membership paths':'Eine Definition, unterschiedliche belegte Mitgliedschaftspfade'}`,
   }));
  }
  for(const relation of records){
   if(this.mode==='compare'&&this.comparisonRelationId&&relation.id!==this.comparisonRelationId)continue;
   const participants=relationOccurrences(this.atlas,relation,{selectedOccurrenceId:this.selectedOccurrenceId,preferredPanelId:this.current?.id});
   if(participants.length<2)continue;
   // Local hierarchy branches are already drawn exactly once in their chapter.
   if(participants.every(occurrence=>occurrence.panelId===this.current?.id)&&!relation.participants&&this.mode!=='compare')continue;
   const other=participants.find(occurrence=>occurrence.definitionId!==this.selected);if(!other)continue;
   const caption=(captions[relation.type]||captions.mapping)[en?1:0];
   const sourceNames=(relation.source_refs||[]).map(ref=>this.atlas.sources[ref]?.title||ref).join(' · ');
   const definitionCaption=id=>{const node=this.index.nodes.get(id);return `${this.callbacks.code?.(node)||node?.code||id} [${node?.namespace||this.atlas.scheme}]`;};
   // Explain the named endpoints, never silently reversing a membership when
   // the selected object happens to be its group/aggregate endpoint.
   const statement=relation.participants?`${participants.map(value=>definitionCaption(value.definitionId)).join(' · ')}: ${atlasRelationText(relation,this.language)}`
    :`${definitionCaption(relation.from)} — ${definitionCaption(relation.to)}\n${en?'Statement about the first definition':'Aussage über die erste Definition'}: ${atlasRelationText(relation,this.language)}`;
   const base={id:relation.id,type:relation.type,caption,explanation:`${statement}${relation.context?'\n'+(typeof relation.context==='string'?relation.context:JSON.stringify(relation.context)):''}${sourceNames?'\n'+sourceNames:''}`,
    targetId:other.definitionId,sourceRefs:relation.source_refs||[],relation};
   if(relation.participants){
    for(const target of participants.filter(value=>value.id!==this.selectedOccurrenceId))
     specifications.push({...base,id:`${relation.id}:${target.id}`,from:this.selectedOccurrenceId,to:target.id,
      targetId:target.definitionId,targetOccurrenceId:target.id,directed:false,
      caption:en?'Shared mapping context':'Gemeinsamer Zuordnungskontext'});
   }else{
    const from=participants.find(value=>value.definitionId===relation.from),to=participants.find(value=>value.definitionId===relation.to);
    if(from&&to)specifications.push({...base,from:from.id,to:to.id,
     directed:relation.type!=='same_code'&&['forward','directed','source_to_target'].includes(relation.direction)});
   }
  }
  // Repeated occurrences share exact identity; this is display linkage only.
  if(this.mode==='compare'&&!specifications.length){
   for(const id of this.comparisonIds){const occurrence=this.atlas.occurrences.get(id);if(occurrence?.definitionId===this.selected&&id!==this.selectedOccurrenceId)
    specifications.push({id:`occurrence:${id}`,from:this.selectedOccurrenceId,to:id,type:'occurrence',directed:false,targetId:this.selected,
     targetOccurrenceId:id,caption:captions.occurrence[en?1:0],explanation:this.selected});}
  }
  return specifications;
 }
 select(id,{occurrenceId=null,center=true,animate=true,history=true}={}){
  const occurrence=occurrenceForDefinition(this.atlas,id,this.current?.id,occurrenceId);if(!occurrence)return this.selected;
  const changed=this.selected!==id||this.selectedOccurrenceId!==occurrence.id;
  if(changed&&history)this.remember();
  if(this.current)this.history.set(this.current.id,this.selectedOccurrenceId);
  this.current=this.atlas.panelsById.get(occurrence.panelId);this.selected=id;this.selectedOccurrenceId=occurrence.id;
  this.mode='work';this.comparisonIds=[];this.comparisonRelationId=null;this.followedRelationId=null;this.labels?.clearParents();
  this.render();if(center)this.focus({animate});return this.selected;
 }
 chooseOccurrence(occurrenceId,{navigate=true,history=true}={}){
  const occurrence=this.atlas.occurrences.get(occurrenceId);if(!occurrence)return;
  this.callbacks.onSelect?.(occurrence.definitionId,{occurrenceId,navigate,center:true,history});
 }
 goToLayer(id){
  const next=this.atlas?.panelsById.get(id);if(!next)return;
  const occurrence=this.atlas.occurrences.get(this.history.get(id)||next.rootOccurrenceId);
  if(occurrence)this.chooseOccurrence(occurrence.id,{navigate:false});
 }
 cycle(delta){
  if(!this.layers?.length)return;const start=Math.max(0,this.layers.findIndex(layer=>layer.id===this.current?.id));
  const next=this.layers[((start+Math.trunc(delta))%this.layers.length+this.layers.length)%this.layers.length];this.goToLayer(next.id);
 }
 navigate(key){
  const next=navigateAtlas(this.atlas,this.selectedOccurrenceId,key);
  if(next.parentOptions?.length>1){this.labels.showParents(next.parentOptions,this.atlas);return {parentChooser:true};}
  if(next.occurrenceId&&next.occurrenceId!==this.selectedOccurrenceId)this.chooseOccurrence(next.occurrenceId);
 }
 focus({animate=true,reset=false}={}){
  if(this.host.hidden)return;this.ensureGraphics();
  if(this.selected===this.index.tree.root){this.overview({animate:animate&&!reset,history:false});return;}
  const card=this.graphics.occurrences.get(this.selectedOccurrenceId);if(!card)return;
  if(this.mode!=='work'){this.mode='work';this.comparisonIds=[];this.comparisonRelationId=null;this.refreshFocus();this.publish();}
  const entry=card.entry,{width,height}=this.viewportSize();
  this.rig.setScale(entry.scale);
  const minimumCardPixels=Math.min(280,width*.68),availableWidth=Math.max(100,width-64);
  const modelBay=ILLUSTRATED_SCHEMES.includes(this.atlas.scheme)&&this.animalPreferences.models?animalModelBay(taxonomyIllustrations(card.definitionId,this.index).length).width:0;
  let left=card.box.x,right=card.box.x+card.box.w+modelBay;
  // Include as much of the real ancestry spine as fits with readable cards.
  // A distant parent's Y position never causes a huge vertical zoom-out.
  const ancestry=pathForOccurrence(this.atlas,card.id).slice(0,-1).reverse();
  for(const occurrence of ancestry){
   if(occurrence.structuralHeader)continue;
   const nextLeft=Math.min(left,occurrence.x),nextRight=Math.max(right,occurrence.x+occurrence.w);
   if((nextRight-nextLeft)*minimumCardPixels/card.box.w>availableWidth)break;
   left=nextLeft;right=nextRight;
  }
  const preferredPixels=Math.min(330,Math.max(minimumCardPixels,width*.34));
  const desiredPixels=Math.min(preferredPixels,availableWidth*card.box.w/(right-left));
  const distance=height/(2*Math.tan(ATLAS_CAMERA_FOV/DEGREES/2))*(card.box.w*entry.scale)/Math.max(100,desiredPixels);
  const target=entry.group.localToWorld(new THREE.Vector3((left+right)/2-entry.layout.width/2,entry.layout.height/2-card.box.y-card.box.h/2,1));
  this.rig.set({targetX:target.x,targetY:target.y,targetZ:target.z,distance,yaw:entry.rotationY*DEGREES,pitch:2.5},
   {animate:animate&&!reset,reducedMotion:!!this.motion?.matches});this.requestRender();
 }
 fit({animate=true}={}){
  const entry=this.activePlane();if(!entry)return;
  this.mode='work';this.comparisonIds=[];this.comparisonRelationId=null;this.refreshFocus();this.rig.setScale(entry.scale);
  this.rig.frame(entry.origin,{width:entry.width+100,height:entry.height+140,yaw:entry.rotationY*DEGREES,pitch:0,
   animate,reducedMotion:!!this.motion?.matches,fill:.8});this.requestRender();this.publish();
 }
 overview({animate=true,history=true}={}){
  if(!this.graphics)return;if(history)this.remember();this.mode='overview';this.comparisonIds=[];this.comparisonRelationId=null;
  this.refreshFocus();const bounds=this.graphics.worldBounds,size=bounds.getSize(new THREE.Vector3()),target=bounds.getCenter(new THREE.Vector3());target.y+=70;
  this.rig.setScale(this.activePlane()?.scale||1);
  this.rig.frame(target,{width:size.x+200,height:size.y+350,yaw:-10,pitch:16,animate,reducedMotion:!!this.motion?.matches,fill:.83});
  this.requestRender();this.publish();
 }
 compare(targetId,{relationId=null,occurrenceId=null,animate=true}={}){
  if(!this.graphics)return;
  const relation=this.atlas.relationsById.get(relationId),definitionIds=relation?atlasRelationParticipants(relation):[this.selected,targetId];
  const candidates=relation?relationOccurrences(this.atlas,relation,{selectedOccurrenceId:this.selectedOccurrenceId,preferredPanelId:this.current?.id})
   :definitionIds.map(id=>occurrenceForDefinition(this.atlas,id,id===this.selected?this.current?.id:null,id===targetId?occurrenceId:id===this.selected?this.selectedOccurrenceId:null)).filter(Boolean);
  if(!candidates.length)return;
  this.remember();this.mode='compare';this.comparisonRelationId=relationId;this.comparisonIdentity=!relationId&&targetId===this.selected&&occurrenceId&&occurrenceId!==this.selectedOccurrenceId;this.comparisonIds=[...new Set([this.selectedOccurrenceId,...candidates.map(value=>value.id)])];
  this.refreshFocus();const bounds=new THREE.Box3();
  for(const id of this.comparisonIds){for(const corner of this.graphics.cardCorners(id))bounds.expandByPoint(corner);}
  const size=bounds.getSize(new THREE.Vector3()),target=bounds.getCenter(new THREE.Vector3());
  this.rig.frame(target,{width:Math.max(650,size.x+400),height:Math.max(340,size.y+300)+size.z*.3,
   yaw:0,pitch:5,animate,reducedMotion:!!this.motion?.matches,fill:.75});this.requestRender();this.publish();
 }
 followRelation(relationId,targetId=null){
  const display=this.graphics?.bridges.find(bridge=>bridge.id===relationId),relation=this.atlas.relationsById.get(relationId);
  const destination=targetId||display?.targetId||atlasRelationParticipants(relation).find(id=>id!==this.selected);if(!destination)return;
  const occurrence=relation?relationOccurrences(this.atlas,relation,{selectedOccurrenceId:this.selectedOccurrenceId,preferredPanelId:this.current?.id}).find(value=>value.definitionId===destination):null;
  this.callbacks.onSelect?.(destination,{occurrenceId:display?.targetOccurrenceId||occurrence?.id||null,navigate:false,center:true,history:true});
  this.followedRelationId=relationId;this.publish();
 }
 back(){
  const state=this.trail.pop();if(!state)return;
  this.restoring=true;
  this.callbacks.onSelect?.(state.selected,{occurrenceId:state.occurrenceId,navigate:false,center:false,history:false});
  this.selected=state.selected;this.selectedOccurrenceId=state.occurrenceId;this.current=this.atlas.panelsById.get(state.panelId);
  this.mode=state.mode;this.comparisonIds=state.comparisonIds;this.comparisonRelationId=state.comparisonRelationId;this.comparisonIdentity=state.comparisonIdentity;this.followedRelationId=state.followedRelationId;this.restoring=false;
  this.refreshFocus();this.rig.setScale(this.activePlane()?.scale||1);if(state.camera)this.rig.restore(state.camera,{animate:true,reducedMotion:!!this.motion?.matches});this.requestRender();this.publish();
 }
 reset(){this.focus({reset:true,animate:false});}
 interrupt(){this.rig?.cancel();this.requestRender();}
 drag(start,dx,dy,rotate=false){if(!this.rig)return;this.rig.drag(start,dx,dy,rotate);this.requestRender();}
 zoom(factor,pointer){if(!this.rig)return;const hit=pointer?this.graphics.pick(pointer,this.rig.camera,this.graphics.width,this.graphics.height):null;this.rig.zoom(factor,pointer,hit?.point);this.requestRender();}
 transform(){this.rig?.apply();this.requestRender();}
 resize(){
  if(!this.graphics||this.host.hidden)return;
  const {width,height}=this.viewportSize();
  this.graphics.resize(width,height);this.rig.resize(width,height);this.requestRender();
 }
 setQuality(quality){this.quality=quality;this.graphics?.setQuality(quality);this.requestRender();}
 click(event){
  const start=this.pointerStart;this.pointerStart=null;
  if(event.detail!==0&&start&&(start.moved||start.rotate||start.button!==0))return;
  if(event.target.closest('[data-atlas-locator]')){
   const bounds=this.viewport.getBoundingClientRect(),panel=event.detail===0?null:this.graphics.pickLocator({x:event.clientX-bounds.left,y:event.clientY-bounds.top});
   if(panel)this.goToLayer(panel);else this.overview();event.preventDefault();event.stopPropagation();return;
  }
  if(this.labels?.handleClick(event)){event.preventDefault();event.stopPropagation();return;}
  if(event.target!==this.graphics?.renderer.domElement)return;
  const rect=this.viewport.getBoundingClientRect(),point={x:event.clientX-rect.left,y:event.clientY-rect.top};
  const hit=this.graphics.pick(point,this.rig.camera,rect.width,rect.height);
  if(hit?.kind==='card')this.chooseOccurrence(hit.occurrenceId);
  else{
   const connection=this.graphics.bridgeAt(point,this.rig.camera,rect.width,rect.height);
   if(connection)this.chooseOccurrence(connection.targetOccurrenceId);
   else if(hit?.kind==='panel')this.goToLayer(hit.panelId);
  }
  event.stopPropagation();
 }
 requestRender({labels=true}={}){
  if(labels)this.clearBridgeHover();
  this.dirty=true;if(labels){this.labelsDirty=true;this.animalViewportDirty=true;}clearTimeout(this.pulseTimer);this.pulseTimer=null;
  if(this.host.hidden||document.hidden||!this.visible||!this.graphics||this.animationFrame)return;
  this.animationFrame=requestAnimationFrame(time=>this.draw(time));
 }
 clearBridgeHover(){
  if(this.hoverFrame)cancelAnimationFrame(this.hoverFrame);this.hoverFrame=null;
  this.labels?.hideBridgeTooltip();
  if(this.graphics?.highlightBridge(null))this.requestRender({labels:false});
 }
 draw(time){
  this.animationFrame=null;if(this.host.hidden||document.hidden||!this.visible||!this.graphics||this.graphics.lost)return;
  const wasAnimating=!!this.rig.transition,animating=this.rig.tick(time);
  if(wasAnimating||this.labelsDirty)this.animalViewportDirty=true;
  const animalAnimating=this.animals?.tick(time,this.rig.camera)||false;
  const connectionAnimating=this.graphics.animateConnections(time,!this.motion?.matches);
  const pulse=!this.motion?.matches&&this.mode!=='overview'&&this.quality!=='low';
  if(pulse)this.graphics.pulse(time);
  if(this.dirty||wasAnimating||pulse||animalAnimating||connectionAnimating){
   this.graphics.render(this.rig.camera);
   const locatorRect=this.graphics.locatorRect();
   if(this.locator){
    this.locator.hidden=!locatorRect;this.locator.style.display=locatorRect?'flex':'none';
    this.locator.querySelector('span').textContent=`${this.language==='en'?'ATLAS LOCATION':'ATLASLAGE'} · ${String((this.current?.index||0)+1).padStart(2,'0')} / ${this.layers.length}`;
    this.locator.setAttribute('aria-label',this.language==='en'?'Atlas location. Click a chapter or press Enter for overview.':'Atlaslage. Kapitel anklicken oder mit Eingabe den Überblick öffnen.');
   }
   if(this.labelsDirty||wasAnimating){this.labels.update(this.graphics,this.rig.camera,{width:this.graphics.width,height:this.graphics.height,
    selectedOccurrenceId:this.selectedOccurrenceId,currentPanelId:this.current?.id,mode:this.mode,pathIds:this.pathIds,comparisonIds:this.comparisonIds,locatorRect:locatorRect?{left:13,right:214,top:this.graphics.height-154,bottom:this.graphics.height-13}:null});this.labelsDirty=false;this.callbacks.onPreviewLayout?.();}
   this.syncAnimalViewport(time);
   this.dirty=false;
  }
  if(animating)this.animationFrame=requestAnimationFrame(next=>this.draw(next));
  else if(animalAnimating||pulse||connectionAnimating)this.pulseTimer=setTimeout(()=>this.requestRender({labels:false}),animalAnimating||connectionAnimating?33:65);
 }
 dispose(){
  this.hide();this.abort.abort();this.observer?.disconnect();this.intersection?.disconnect();
  this.motion?.removeEventListener?.('change',this.onMotionChange);document.removeEventListener('visibilitychange',this.onVisibilityChange);this.host.remove();
 }
}
