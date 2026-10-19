import {escapeHTML as h} from './model.js';
import {buildDepthLayers,layerForNode,layoutDepthLayer,navigateDepthNode,stepDepthLayer} from './taxonomy-depth-model.js';

const MAX_PLANES=5;
const DEPTH_GAP=620;
const DURATION=420;
const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
const defaultCamera=()=>({k:.86,x:0,y:0,yaw:-12,pitch:4});

/** A small set of real CSS 3D planes. Dragging only changes the camera matrix. */
export class TaxonomyDepthView{
 constructor(viewport,{nodeHTML,label,code,onSelect,onCamera}={}){
  this.viewport=viewport;this.callbacks={nodeHTML,label,code,onSelect,onCamera};
  this.host=document.createElement('div');this.host.className='taxonomy-depth-scene';this.host.hidden=true;
  this.host.innerHTML='<div class="taxonomy-depth-camera"></div>';
  this.cameraElement=this.host.firstElementChild;viewport.append(this.host);
  this.camera=defaultCamera();this.planes=new Map();this.history=new Map();
  this.motion=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
  this.onMotionChange=()=>{if(this.motion?.matches)this.stopAnimation();};
  this.motion?.addEventListener?.('change',this.onMotionChange);
 }

 setIndex(index,selected){
  this.stopAnimation();this.index=index;this.layers=buildDepthLayers(index);
  this.current=layerForNode(this.layers,index,selected)||this.layers[0];
  this.selected=this.current?.nodeIds.includes(selected)?selected:this.current?.rootId;
  this.history=new Map();this.planes.clear();this.cameraElement.replaceChildren();this.camera=defaultCamera();
 }

 show(selected){
  this.host.hidden=false;
  const layer=layerForNode(this.layers,this.index,selected)||this.current;
  if(layer)this.current=layer;
  this.selected=this.current?.nodeIds.includes(selected)?selected:this.history.get(this.current?.id)||this.current?.rootId;
  if(!this.current)return;
  this.render();this.focus();
  return this.selected;
 }

 hide(){this.stopAnimation();this.host.hidden=true;}

 stopAnimation(){
  clearTimeout(this.cleanupTimer);this.cleanupTimer=null;
  if(this.animationFrame)cancelAnimationFrame(this.animationFrame);this.animationFrame=null;
  for(const entry of this.planes.values())entry.el.classList.remove('animating');
  this.cameraElement.classList.remove('animating');
  if(this.current&&!this.host.hidden)this.prune();
 }

 activePlane(){return this.planes.get(this.current?.id);}
 get layout(){return this.activePlane()?.layout;}

 makePlane(layer){
  const el=document.createElement('div');el.className='taxonomy-depth-plane';el.dataset.depthLayer=layer.id;
  const section=this.index.nodes.get(layer.sectionId),root=this.index.nodes.get(layer.rootId);
  const caption=[section&&section.id!==root?.id?this.callbacks.label(section):'',this.callbacks.code?.(root)||root?.code,this.callbacks.label(root)].filter(Boolean).join(' · ');
  el.innerHTML=`<div class="taxonomy-depth-paper" aria-hidden="true"></div><div class="taxonomy-depth-plane-caption" aria-hidden="true">${h(caption)}</div><svg class="taxonomy-edges" aria-hidden="true"></svg><div class="taxonomy-depth-groups" aria-hidden="true"></div><div class="taxonomy-nodes">${layer.nodeIds.map(id=>this.callbacks.nodeHTML(this.index.nodes.get(id))).join('')}</div>`;
  this.cameraElement.append(el);
  const nodes=el.querySelector('.taxonomy-nodes');
  const heights=new Map([...nodes.children].map(node=>[node.dataset.taxNode,node.offsetHeight]));
  const maxColumns=this.viewport.clientWidth<1000?3:4;
  const layout=layoutDepthLayer(this.index,layer,heights,{width:320,focusId:layer.nodeIds.includes(this.selected)?this.selected:null,maxColumns});
  for(const node of nodes.children){
   const box=layout.boxes.get(node.dataset.taxNode);if(!box)continue;
   node.style.left=box.x+'px';node.style.top=box.y+'px';node.style.width=box.w+'px';
  }
  el.style.width=layout.width+'px';el.style.height=layout.height+'px';
  const svg=el.querySelector('svg.taxonomy-edges');svg.setAttribute('width',layout.width);svg.setAttribute('height',layout.height);
  const capri=layer.kind==='capri-table';
  // CAPRI's table containment is encoded by labelled group frames; drawing
  // crossing tree edges through a card grid would suggest a false hierarchy.
  svg.innerHTML=capri?'':layout.edges.map(edge=>{
   if(layer.kind==='jrc-section'&&edge.from===layer.rootId)return '';
   const a=layout.boxes.get(edge.from),b=layout.boxes.get(edge.to);if(!a||!b)return '';
   const x=a.x+a.w,y=a.y+a.h/2,x2=b.x,y2=b.y+b.h/2,mid=(x+x2)/2;
   return `<path class="${edge.kind==='subclass'?'':'organisational'}" d="M${x} ${y}C${mid} ${y} ${mid} ${y2} ${x2} ${y2}"/>`;
  }).join('');
  if(capri)el.querySelector('.taxonomy-depth-groups').innerHTML=layout.groups.map(group=>`<div class="taxonomy-depth-group" style="left:${group.x-9}px;top:${group.y-9}px;width:${group.w+18}px;height:${group.h+18}px"></div>`).join('');
  const entry={el,layer,layout,nodes,slot:null};this.planes.set(layer.id,entry);return entry;
 }

 visibleLayers(){
  if(!this.current)return [];
  return Array.from({length:Math.min(MAX_PLANES,this.layers.length)},(_,slot)=>stepDepthLayer(this.layers,this.current.id,slot));
 }

 render({rebuild=false,animate=false,direction=0}={}){
  clearTimeout(this.cleanupTimer);
  if(this.animationFrame)cancelAnimationFrame(this.animationFrame);this.animationFrame=null;
  if(rebuild){this.planes.clear();this.cameraElement.replaceChildren();}
  const visible=this.visibleLayers(),ids=new Set(visible.map(layer=>layer.id));
  // A held key must not retain every visited plane until the user pauses.
  // Keep at most the previous foreground as an outgoing animation.
  for(const [id,entry]of this.planes)if(!ids.has(id)&&!entry.el.classList.contains('is-active')){entry.el.remove();this.planes.delete(id);}
  const motion=animate&&!this.motion?.matches&&!this.host.hidden;
  for(let slot=0;slot<visible.length;slot++){
   const layer=visible[slot];let entry=this.planes.get(layer.id);
   if(!entry){
    entry=this.makePlane(layer);
    this.place(entry,slot+(motion&&direction>0?1:0));
    if(motion)entry.el.style.opacity='0';
   }
   entry.el.classList.toggle('is-active',slot===0);
   entry.el.setAttribute('aria-hidden',String(slot!==0));
   // Inactive duplicate scene previews never add hundreds of tab stops.
   entry.el.inert=slot!==0;
   for(const node of entry.nodes.children){
    const selected=node.dataset.taxNode===this.selected;
    node.classList.toggle('selected',selected);node.setAttribute('aria-pressed',String(selected));
    node.tabIndex=slot===0&&selected?0:-1;
   }
   entry.nextSlot=slot;
  }
  for(const [id,entry]of this.planes){
   if(ids.has(id))continue;
   entry.el.inert=true;entry.el.setAttribute('aria-hidden','true');entry.el.classList.remove('is-active');
   if(motion){entry.el.classList.add('animating');this.place(entry,direction>0?-1:MAX_PLANES);entry.el.style.opacity='0';}
   else{entry.el.remove();this.planes.delete(id);}
  }
  const apply=()=>{
   for(const layer of visible){
    const entry=this.planes.get(layer.id);if(!entry)continue;
    entry.el.classList.toggle('animating',motion);this.place(entry,entry.nextSlot);
   }
   this.animationFrame=null;
  };
  if(motion){
   // Establish starting styles once per layer transition, never during pan.
   void this.host.offsetWidth;this.animationFrame=requestAnimationFrame(apply);
   this.cleanupTimer=setTimeout(()=>{this.prune();for(const entry of this.planes.values())entry.el.classList.remove('animating');this.cameraElement.classList.remove('animating');},DURATION+60);
  }else apply();
  this.transform();
 }

 place(entry,slot){
  entry.slot=slot;
  const {width,height}=entry.layout;
  entry.el.style.transform=`translate3d(${-width/2}px, ${-height/2}px, ${-slot*DEPTH_GAP}px)`;
  entry.el.style.opacity=slot<0?'0':String(slot===0?1:Math.max(.08,.42-slot*.075));
  entry.el.style.setProperty('--depth-slot',String(Math.max(0,slot)));
 }

 prune(){
  const visible=new Set(this.visibleLayers().map(layer=>layer.id));
  for(const [id,entry]of this.planes)if(!visible.has(id)){entry.el.remove();this.planes.delete(id);}
 }

 select(id,{center=true,animate=true}={}){
  const next=layerForNode(this.layers,this.index,id);if(!next)return;
  const old=this.current,previousSelection=this.selected;
  if(old)this.history.set(old.id,this.selected);
  this.current=next;this.selected=next.nodeIds.includes(id)?id:this.history.get(next.id)||next.rootId;
  const changed=old?.id!==next.id;
  if(!changed&&previousSelection!==this.selected&&next.kind==='jrc-section'){
   // Re-align only the active ancestry after selection. Cached background
   // planes, and all geometry during a drag, remain untouched.
   const active=this.planes.get(next.id);active?.el.remove();this.planes.delete(next.id);
  }
  const direction=old&&stepDepthLayer(this.layers,old.id,1)?.id===next.id?1:-1;
  this.render({animate:changed&&animate,direction});
  if(center)this.focus({animate:changed&&animate});
  return this.selected;
 }

 cycle(delta){
  const next=stepDepthLayer(this.layers,this.current?.id,delta);if(!next)return;
  this.callbacks.onSelect?.(this.history.get(next.id)||next.rootId,{navigate:false,center:true});
 }

 goToLayer(id){
  const next=this.layers.find(layer=>layer.id===id);if(!next)return;
  this.callbacks.onSelect?.(this.history.get(next.id)||next.rootId,{navigate:false,center:true});
 }

 navigate(key){
  if(!this.layout)return;
  const next=navigateDepthNode(this.index,this.current,this.layout,this.selected,key);
  if(next&&next!==this.selected)this.callbacks.onSelect?.(next,{navigate:true,center:true});
 }

 transform(){
  const v=this.camera;
  this.cameraElement.style.transform=`translate3d(${v.x}px,${v.y}px,0) scale(${v.k}) rotateX(${v.pitch}deg) rotateY(${v.yaw}deg)`;
  this.callbacks.onCamera?.(v);
 }

 drag(start,dx,dy,rotate=false){
  this.cameraElement.classList.remove('animating');
  this.camera=rotate?{...start,yaw:clamp(start.yaw+dx*.25,-72,72),pitch:clamp(start.pitch-dy*.22,-60,60)}:{...start,x:start.x+dx,y:start.y+dy};
  this.transform();
 }

 zoom(factor,pointer){
  const v=this.camera,k=clamp(v.k*factor,.12,2.25),ratio=k/v.k;
  const p=pointer||{x:this.viewport.clientWidth/2,y:this.viewport.clientHeight/2};
  const x=p.x-this.viewport.clientWidth/2,y=p.y-this.viewport.clientHeight/2;
  this.camera={...v,k,x:x-(x-v.x)*ratio,y:y-(y-v.y)*ratio};
  this.cameraElement.classList.remove('animating');this.transform();
 }

 focus({animate=false,reset=false}={}){
  const layout=this.layout,box=layout?.boxes.get(this.selected);if(!box)return;
  if(reset)this.camera=defaultCamera();
  const x=box.x+box.w/2-layout.width/2,y=box.y+box.h/2-layout.height/2;
  const yaw=this.camera.yaw*Math.PI/180,pitch=this.camera.pitch*Math.PI/180;
  const rotatedX=x*Math.cos(yaw),rotatedY=y*Math.cos(pitch)+x*Math.sin(yaw)*Math.sin(pitch);
  if(this.selected===this.current.rootId){
   const k=Math.min(this.camera.k,Math.max(.3,(this.viewport.clientWidth-110)/layout.width));
   if(this.current.kind==='capri-table'||this.current.kind==='jrc-section'){
    const rotatedZ=y*Math.sin(pitch)-x*Math.sin(yaw)*Math.cos(pitch);
    const perspective=this.viewport.clientWidth<=700?1200:1400;
    const targetY=-this.viewport.clientHeight/2+Math.min(90,this.viewport.clientHeight*.24);
    this.camera={...this.camera,k,x:0,y:targetY*(1-k*rotatedZ/perspective)-rotatedY*k};
   }else this.camera={...this.camera,k,x:0,y:-rotatedY*k};
  }else this.camera={...this.camera,x:-rotatedX*this.camera.k,y:-rotatedY*this.camera.k};
  this.cameraElement.classList.toggle('animating',animate&&!this.motion?.matches);
  this.transform();
 }

 fit(){
  const layout=this.layout;if(!layout)return;
  // Fit only the active plane; fitting the whole taxonomy recreates the tiny
  // unreadable labels which the depth navigation is intended to avoid.
  const k=clamp(Math.min((this.viewport.clientWidth-100)/layout.width,(this.viewport.clientHeight-80)/layout.height),.12,1);
  this.camera={k,x:0,y:0,yaw:0,pitch:0};this.cameraElement.classList.remove('animating');this.transform();
 }
}
