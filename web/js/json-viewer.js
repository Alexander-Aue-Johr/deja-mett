import { escapeHTML as h } from './model.js';

const PAGE_SIZE=80;
const isContainer=value=>value!==null&&typeof value==='object';
const pointerDisplay=pointer=>pointer===''?'""':pointer;
const sameDescriptor=(a,b)=>Boolean(a&&b)&&['file','pointer','measureId','fieldId','label'].every(key=>a[key]===b[key])&&a.refs.length===b.refs.length&&a.refs.every((ref,index)=>ref===b.refs[index]);
const sameFactDescriptor=(a,b)=>Boolean(a&&b)&&['file','pointer','measureId','fieldId'].every(key=>a[key]===b[key]);

/** RFC 6901, without the URI-fragment extension. Property access is own-only. */
export function pointerTokens(pointer){
 if(typeof pointer!=='string'||(pointer!==''&&!pointer.startsWith('/')))throw new Error('Der JSON Pointer muss leer sein oder mit / beginnen.');
 if(/~(?:[^01]|$)/.test(pointer))throw new Error('Der JSON Pointer enthält eine ungültige ~-Escape-Sequenz.');
 return pointer===''?[]:pointer.slice(1).split('/').map(part=>part.replace(/~1/g,'/').replace(/~0/g,'~'));
}
export function jsonPointer(tokens){return tokens.length?'/'+tokens.map(part=>String(part).replace(/~/g,'~0').replace(/\//g,'~1')).join('/'):'';}
export function pointerContains(parent,child){const a=pointerTokens(parent),b=pointerTokens(child);return a.length<=b.length&&a.every((token,index)=>token===b[index]);}
export function factFocusPointer(pointer,focusPointer=pointer){
 if(!pointerContains(pointer,focusPointer))throw new Error('Das ausgewählte Teilfeld gehört nicht zum geöffneten Fakt.');
 return focusPointer;
}
export function valueAtPointer(root,pointer){
 let value=root;
 for(const token of pointerTokens(pointer)){
  if(!isContainer(value)||!Object.hasOwn(value,token)||(Array.isArray(value)&&! /^(0|[1-9]\d*)$/.test(token)))throw new Error(`Der JSON Pointer ${pointerDisplay(pointer)} ist in dieser Quelldatei nicht vorhanden.`);
  value=value[token];
 }
 return value;
}
export function detailContextPointer(root,pointer){
 const tokens=pointerTokens(pointer),value=valueAtPointer(root,pointer);
 if(isContainer(value))return pointer;
 while(tokens.length){tokens.pop();const candidate=valueAtPointer(root,jsonPointer(tokens));if(isContainer(candidate)&&!Array.isArray(candidate))return jsonPointer(tokens);}
 return '';
}
export function canonicalFileURL(file,canonicalFiles,baseURI){
 const allowed=canonicalFiles instanceof Set?canonicalFiles:new Set(canonicalFiles||[]);
 if(typeof file!=='string'||!allowed.has(file)||!file.startsWith('data/')||!file.endsWith('.json')||/[\\?#:%\u0000-\u001f]/.test(file)||file.split('/').some(part=>!part||part==='.'||part==='..'))throw new Error('Diese JSON-Datei ist nicht im Quellenverzeichnis des Katalogs freigegeben.');
 return new URL('data/canonical/'+file.slice(5),baseURI).href;
}
export function visibleChildKeys(value,shown=PAGE_SIZE,selectedKey=null){
 const keys=Object.keys(value),visible=keys.slice(0,shown);
 if(selectedKey!==null&&Object.hasOwn(value,selectedKey)&&!visible.includes(selectedKey))visible.push(selectedKey);
 return {keys,visible:visible.sort((a,b)=>keys.indexOf(a)-keys.indexOf(b))};
}

/** A read-only tree of the fetched canonical file, never of catalogue objects. */
export class JsonViewer {
 constructor(host,{canonicalFiles=[],onClose,onOpenPdf,fetchImpl}={}){
  this.host=host;this.canonicalFiles=new Set(canonicalFiles);this.onClose=onClose;this.onOpenPdf=onOpenPdf;
  this.fetchImpl=fetchImpl||((...args)=>fetch(...args));this.cache=new Map();this.generation=0;this.opened=false;this.nodeByPointer=new Map();this.branchByPointer=new Map();this.focusPointer=null;
 }
 get selectedPointer(){return this.focusPointer??this.descriptor?.pointer??'';}
 open(descriptor){
  const next={...descriptor,refs:[...(descriptor?.refs||descriptor?.annotationIds||[])]};
  if(this.opened&&sameDescriptor(this.descriptor,next)){
   let focus;try{focus=factFocusPointer(next.pointer,next.focusPointer??next.pointer);}catch{return Promise.resolve(false);}
   if(this.root!==undefined){
    if(focus!==this.selectedPointer&&!this.setFocusPointer(focus,{restoreContext:true,scroll:false}))return Promise.resolve(false);
    this.scheduleLocate();return Promise.resolve(true);
   }
   this.focusPointer=focus;this.descriptor.focusPointer=focus;
   if(this.pending)return this.pending.promise;
  }
  const pending={promise:null};this.pending=pending;
  pending.promise=this.loadDescriptor(next).finally(()=>{if(this.pending===pending)this.pending=null;});
  return pending.promise;
 }
 async loadDescriptor(descriptor){
  const generation=++this.generation;this.controller?.abort();this.controller=new AbortController();this.opened=true;
  this.descriptor={...descriptor,refs:[...(descriptor?.refs||descriptor?.annotationIds||[])]};this.root=undefined;this.focusPointer=descriptor.focusPointer??descriptor.pointer;
  this.renderShell();
  try{
   factFocusPointer(this.descriptor.pointer,this.focusPointer);
   this.sourceURL=canonicalFileURL(this.descriptor.file,this.canonicalFiles,document.baseURI);
   this.host.querySelector('[data-json-file-link]').href=this.sourceURL;
   let raw;
   if(this.cache.has(this.descriptor.file)){raw=this.cache.get(this.descriptor.file);this.cache.delete(this.descriptor.file);this.cache.set(this.descriptor.file,raw);}
   else{
    const response=await this.fetchImpl(this.sourceURL,{signal:this.controller.signal});
    if(!response.ok)throw new Error(`Quelldatei nicht erreichbar (${response.status}). Bitte das vollständige Projekt über START.bat oder start.py starten.`);
    raw=await response.json();
    if(generation!==this.generation||!this.opened)return false;
    this.cache.set(this.descriptor.file,raw);while(this.cache.size>2)this.cache.delete(this.cache.keys().next().value);
   }
   if(generation!==this.generation||!this.opened)return false;
   valueAtPointer(raw,this.descriptor.pointer);valueAtPointer(raw,this.focusPointer);this.root=raw;
   this.initialContext=detailContextPointer(raw,this.descriptor.pointer);this.contextPointer=this.initialContext;
   this.renderTree();this.scheduleLocate();return true;
  }catch(error){
   if(generation!==this.generation||!this.opened)return false;
   this.host.querySelector('.json-tree-scroll').innerHTML=`<div class="source-error"><strong>JSON konnte nicht angezeigt werden</strong><p>${h(error.message)}</p></div>`;
   return false;
  }
 }
 renderShell(){
  const d=this.descriptor,hasRefs=d.refs.length>0;
  this.host.innerHTML=`<section class="json-panel" aria-labelledby="json-heading">
   <div class="json-head"><div class="json-head-main"><strong id="json-heading">JSON-Datensatz</strong><small>${h(d.label||'Kanonische Quelldatei')}</small></div><span class="source-readonly">Nur lesen</span><button class="btn icon-only" data-json="close" aria-label="JSON ausblenden" title="JSON ausblenden">×</button></div>
   <div class="json-location"><div class="json-file-line"><span>Datei</span><code>${h(d.file||'')}</code><a class="json-file-link" data-json-file-link target="_blank" rel="noopener" title="Unveränderte JSON-Quelldatei öffnen">Datei öffnen ↗</a></div><div class="json-pointer-line"><span>JSON Pointer</span><code>${h(pointerDisplay(d.pointer??''))}</code></div><div class="json-pointer-line json-focus-line" data-json-focus-line${this.selectedPointer===d.pointer?' hidden':''}><span>Teilfeld</span><code data-json-focus-location>${h(this.selectedPointer===d.pointer?'':this.selectedPointer)}</code></div></div>
   <div class="json-controls"><button class="btn small" data-json="locate" title="Die ausgewählte Angabe im JSON finden">Auswahl finden</button><button class="btn small" data-json="parent" disabled>Elternobjekt</button><button class="btn small" data-json="detail" disabled>Zum Detail</button>${d.relatedContext?'<button class="btn small" data-json="relation-context">Gemeinsame Regel anzeigen</button>':''}${d.returnRelation?'<button class="btn small" data-json="relation-edge">Zur Beziehung</button>':''}${hasRefs&&this.onOpenPdf?'<button class="btn small" data-json="pdf">PDF ansehen</button>':''}</div>
   <nav class="json-breadcrumbs" aria-label="Angezeigter JSON-Ausschnitt"></nav>
   <div class="json-tree-scroll" tabindex="0" aria-label="JSON-Datenbaum"><p class="source-loading" role="status">Originaldaten werden geladen …</p></div>
   <div class="json-foot">Farblich markiert: ausgewählte Angabe und gegebenenfalls ihr Teilfeld. Objekte und Listen lassen sich einzeln aufklappen.</div>
  </section>`;
  this.host.onclick=e=>{
   const b=e.target.closest('[data-json]');if(b){
    if(b.dataset.json==='close')this.onClose?.();
    if(b.dataset.json==='locate')this.locateSelection(true);
    if(b.dataset.json==='parent'&&this.root!==undefined){const parts=pointerTokens(this.contextPointer);parts.pop();this.showContext(jsonPointer(parts));}
    if(b.dataset.json==='detail'&&this.root!==undefined)this.showContext(this.initialContext);
    if(b.dataset.json==='pdf')this.onOpenPdf?.(this.descriptor);
    if(b.dataset.json==='relation-context'&&this.descriptor.relatedContext)this.open({...this.descriptor.relatedContext,returnRelation:this.descriptor});
    if(b.dataset.json==='relation-edge'&&this.descriptor.returnRelation)this.open(this.descriptor.returnRelation);
   }
   const crumb=e.target.closest('[data-json-context]');if(crumb&&this.root!==undefined)this.showContext(crumb.dataset.jsonContext);
  };
 }
 showContext(pointer){valueAtPointer(this.root,pointer);this.contextPointer=pointer;this.renderTree();this.scheduleLocate();}
 renderTree(){
  const tokens=pointerTokens(this.contextPointer),context=valueAtPointer(this.root,this.contextPointer);
  this.nodeByPointer=new Map();this.branchByPointer=new Map();this.focusedNode=null;
  this.host.querySelector('[data-json="parent"]').disabled=this.contextPointer==='';
  this.host.querySelector('[data-json="detail"]').disabled=this.contextPointer===this.initialContext;
  this.host.querySelector('.json-breadcrumbs').innerHTML=`<span>Ausschnitt</span><button data-json-context="" title="Dokumentwurzel">Wurzel</button>${tokens.map((token,index)=>`<span aria-hidden="true">/</span><button data-json-context="${h(jsonPointer(tokens.slice(0,index+1)))}" title="${h(jsonPointer(tokens.slice(0,index+1)))}">${h(token||'""')}</button>`).join('')}`;
  const tree=document.createElement('div');tree.className='json-tree';tree.append(this.renderNode(context,null,this.contextPointer,true));
  this.host.querySelector('.json-tree-scroll').replaceChildren(tree);
  this.updateFocusLocation();
 }
 renderNode(value,key,pointer,isRoot=false){
  if(isRoot&&this.contextPointer===undefined)this.contextPointer=pointer;
  const container=isContainer(value),selected=pointer===this.descriptor.pointer,focused=pointer===this.selectedPointer,selectedTokens=pointerTokens(this.selectedPointer),tokens=pointerTokens(pointer);
  const ancestor=tokens.length<selectedTokens.length&&tokens.every((token,index)=>token===selectedTokens[index]);
  const element=document.createElement(container?'details':'div');element.className=(container?'json-node':'json-leaf')+(selected?' json-selected':'')+(focused&&!selected?' json-field-focused':'');element.dataset.jsonPointer=pointer;
  if(focused){element.setAttribute('aria-current','true');this.focusedNode=element;}this.nodeByPointer.set(pointer,element);
  const row=document.createElement(container?'summary':'div');row.className='json-row';if(!container)row.tabIndex=-1;
  if(key!==null){const name=document.createElement('span');name.className='json-key';name.textContent=JSON.stringify(String(key))+': ';row.append(name);}
  if(container){
   const keys=Object.keys(value),isArray=Array.isArray(value),summary=document.createElement('span');summary.className='json-collection';summary.textContent=isArray?`[ ${keys.length} ${keys.length===1?'Eintrag':'Einträge'} ]`:`{ ${keys.length} ${keys.length===1?'Feld':'Felder'} }`;row.append(summary);
   element.append(row);let loaded=false,addPage;const pinned=new Set(ancestor?[selectedTokens[tokens.length]]:[]),childNodes=new Map();
   const populate=()=>{
    if(loaded)return;loaded=true;
    const children=document.createElement('div');children.className='json-children';element.append(children);
    let shown=PAGE_SIZE;
    addPage=()=>{
     const {visible}=visibleChildKeys(value,shown);
     for(const childKey of pinned)if(Object.hasOwn(value,childKey)&&!visible.includes(childKey))visible.push(childKey);
     visible.sort((a,b)=>keys.indexOf(a)-keys.indexOf(b));
     for(const childKey of visible)if(!childNodes.has(childKey))childNodes.set(childKey,this.renderNode(value[childKey],childKey,jsonPointer([...tokens,childKey])));
     const nodes=visible.map(childKey=>childNodes.get(childKey));
     if(visible.length<keys.length){const more=document.createElement('button');more.className='json-more';more.textContent=`Weitere Einträge anzeigen (${visible.length} von ${keys.length})`;more.onclick=()=>{shown+=PAGE_SIZE;addPage();};nodes.push(more);}
     if(!keys.length){const empty=document.createElement('span');empty.className='json-empty';empty.textContent=isArray?'Leere Liste':'Leeres Objekt';nodes.push(empty);}
     children.replaceChildren(...nodes);
    };addPage();
   };
   this.branchByPointer.set(pointer,{ensureChild:childKey=>{
    element.open=true;populate();
    if(!Object.hasOwn(value,childKey))return null;
    if(!childNodes.has(childKey)){pinned.add(childKey);addPage();}
    return childNodes.get(childKey);
   },open:()=>{element.open=true;populate();}});
   element.addEventListener('toggle',()=>{if(element.open)populate();});
   if(isRoot||selected||ancestor){element.open=true;populate();}
  }else{
   const text=document.createElement('span');text.className='json-value json-'+(value===null?'null':typeof value);text.textContent=JSON.stringify(value);row.append(text);element.append(row);
  }
  if(selected){const marker=document.createElement('span');marker.className='json-selection-label';marker.textContent='Auswahl';row.append(marker);}
  if(focused&&!selected){const marker=document.createElement('span');marker.className='json-focus-label';marker.textContent='Teilfeld';row.append(marker);}
  return element;
 }
 /** Materialize only the requested path, including a late child outside page one. */
 ensurePointer(pointer){
  if(this.root===undefined||typeof this.contextPointer!=='string'||!pointerContains(this.contextPointer,pointer))return null;
  const tokens=pointerTokens(pointer),contextDepth=pointerTokens(this.contextPointer).length;
  let element=this.nodeByPointer.get(this.contextPointer);if(!element)return null;
  for(let depth=contextDepth;depth<tokens.length;depth++){
   const parentPointer=jsonPointer(tokens.slice(0,depth)),branch=this.branchByPointer.get(parentPointer);
   if(branch)element=branch.ensureChild(tokens[depth]);
   else{const parent=this.nodeByPointer.get(parentPointer);if(parent?.className.split(' ').includes('json-node'))parent.open=true;element=this.nodeByPointer.get(jsonPointer(tokens.slice(0,depth+1)));}
   if(!element)return null;
  }
  return element;
 }
 /** A hover is allowed to update only the already opened fact, never to load one. */
 focusField(descriptor){
  if(!this.opened||this.root===undefined||!sameFactDescriptor(this.descriptor,descriptor))return false;
  return this.setFocusPointer(descriptor.focusPointer??descriptor.pointer,{restoreContext:false});
 }
 setFocusPointer(pointer,{restoreContext=false,scroll=true}={}){
  if(this.root===undefined)return false;
  try{factFocusPointer(this.descriptor.pointer,pointer);valueAtPointer(this.root,pointer);}catch{return false;}
  if(!pointerContains(this.contextPointer,pointer)){
   if(!restoreContext)return false;
   this.focusPointer=pointer;this.descriptor.focusPointer=pointer;this.contextPointer=this.initialContext;this.renderTree();
  }
  const selected=this.ensurePointer(pointer);if(!selected)return false;
  if(pointer===this.selectedPointer&&selected===this.focusedNode)return true;
  const previous=this.focusedNode;
  if(previous){previous.classList.remove('json-field-focused');previous.removeAttribute?.('aria-current');previous.querySelector('.json-focus-label')?.remove();}
  this.focusPointer=pointer;this.descriptor.focusPointer=pointer;this.focusedNode=selected;
  selected.setAttribute('aria-current','true');
  const base=this.nodeByPointer.get(this.descriptor.pointer);if(base&&base!==selected)base.removeAttribute?.('aria-current');
  if(pointer!==this.descriptor.pointer){
   selected.classList.add('json-field-focused');const row=selected.querySelector('.json-row')||selected;
   if(!row.querySelector('.json-focus-label')){const marker=document.createElement('span');marker.className='json-focus-label';marker.textContent='Teilfeld';row.append(marker);}
  }
  this.updateFocusLocation();
  if(scroll)this.scheduleLocate({restoreContext:false});return true;
 }
 updateFocusLocation(){
  const location=this.host.querySelector('[data-json-focus-location]'),line=this.host.querySelector('[data-json-focus-line]'),isBase=this.selectedPointer===this.descriptor.pointer;
  if(location)location.textContent=isBase?'':this.selectedPointer;if(line)line.hidden=isBase;
 }
 scheduleLocate({restoreContext=true}={}){
  this.locateRequest={generation:this.generation,restoreContext};if(this.locateScheduled)return;this.locateScheduled=true;
  requestAnimationFrame(()=>{this.locateScheduled=false;const request=this.locateRequest;this.locateRequest=null;if(request&&this.opened&&request.generation===this.generation)this.locateSelection(false,{restoreContext:request.restoreContext});});
 }
 locateSelection(focus=false,{restoreContext=true}={}){
  if(this.root===undefined)return;
  let selected=this.ensurePointer(this.selectedPointer);
  if(!selected&&restoreContext){this.contextPointer=this.initialContext;this.renderTree();selected=this.ensurePointer(this.selectedPointer);}
  if(!selected)return;
  const tokens=pointerTokens(this.selectedPointer);
  for(let depth=0;depth<=tokens.length;depth++){const parent=this.nodeByPointer.get(jsonPointer(tokens.slice(0,depth)));if(parent?.className.split(' ').includes('json-node'))parent.open=true;}
  const row=selected.querySelector('.json-row')||selected,scroll=this.host.querySelector('.json-tree-scroll');
  const rowRect=row.getBoundingClientRect(),scrollRect=scroll.getBoundingClientRect();
  if(rowRect.top<scrollRect.top+12||rowRect.bottom>scrollRect.bottom-12)scroll.scrollTop+=rowRect.top-scrollRect.top-Math.min(64,scroll.clientHeight*.25);
  if(focus)row.focus({preventScroll:true});
 }
 close(){this.opened=false;this.generation++;this.controller?.abort();this.pending=null;this.nodeByPointer.clear();this.branchByPointer.clear();this.focusedNode=null;this.focusPointer=null;this.locateRequest=null;this.root=undefined;this.host.innerHTML='';}
}
