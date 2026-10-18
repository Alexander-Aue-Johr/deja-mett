import { escapeHTML as h } from './model.js';

const PAGE_SIZE=80;
const isContainer=value=>value!==null&&typeof value==='object';
const pointerDisplay=pointer=>pointer===''?'""':pointer;
const sameDescriptor=(a,b)=>Boolean(a&&b)&&['file','pointer','measureId','fieldId','label'].every(key=>a[key]===b[key])&&a.refs.length===b.refs.length&&a.refs.every((ref,index)=>ref===b.refs[index]);

/** RFC 6901, without the URI-fragment extension. Property access is own-only. */
export function pointerTokens(pointer){
 if(typeof pointer!=='string'||(pointer!==''&&!pointer.startsWith('/')))throw new Error('Der JSON Pointer muss leer sein oder mit / beginnen.');
 if(/~(?:[^01]|$)/.test(pointer))throw new Error('Der JSON Pointer enthält eine ungültige ~-Escape-Sequenz.');
 return pointer===''?[]:pointer.slice(1).split('/').map(part=>part.replace(/~1/g,'/').replace(/~0/g,'~'));
}
export function jsonPointer(tokens){return tokens.length?'/'+tokens.map(part=>String(part).replace(/~/g,'~0').replace(/\//g,'~1')).join('/'):'';}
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
  this.fetchImpl=fetchImpl||((...args)=>fetch(...args));this.cache=new Map();this.generation=0;this.opened=false;this.nodeByPointer=new Map();
 }
 open(descriptor){
  const next={...descriptor,refs:[...(descriptor?.refs||descriptor?.annotationIds||[])]};
  if(this.opened&&sameDescriptor(this.descriptor,next)){
   if(this.root!==undefined){this.scheduleLocate();return Promise.resolve(true);}
   if(this.pending)return this.pending.promise;
  }
  const pending={promise:null};this.pending=pending;
  pending.promise=this.loadDescriptor(next).finally(()=>{if(this.pending===pending)this.pending=null;});
  return pending.promise;
 }
 async loadDescriptor(descriptor){
  const generation=++this.generation;this.controller?.abort();this.controller=new AbortController();this.opened=true;
  this.descriptor={...descriptor,refs:[...(descriptor?.refs||descriptor?.annotationIds||[])]};this.root=undefined;
  this.renderShell();
  try{
   pointerTokens(this.descriptor.pointer);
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
   valueAtPointer(raw,this.descriptor.pointer);this.root=raw;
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
   <div class="json-location"><div class="json-file-line"><span>Datei</span><code>${h(d.file||'')}</code><a class="json-file-link" data-json-file-link target="_blank" rel="noopener" title="Unveränderte JSON-Quelldatei öffnen">Datei öffnen ↗</a></div><div class="json-pointer-line"><span>JSON Pointer</span><code>${h(pointerDisplay(d.pointer??''))}</code></div></div>
   <div class="json-controls"><button class="btn small" data-json="locate" title="Die ausgewählte Angabe im JSON finden">Auswahl finden</button><button class="btn small" data-json="parent" disabled>Elternobjekt</button><button class="btn small" data-json="detail" disabled>Zum Detail</button>${hasRefs&&this.onOpenPdf?'<button class="btn small" data-json="pdf">PDF ansehen</button>':''}</div>
   <nav class="json-breadcrumbs" aria-label="Angezeigter JSON-Ausschnitt"></nav>
   <div class="json-tree-scroll" tabindex="0" aria-label="JSON-Datenbaum"><p class="source-loading" role="status">Originaldaten werden geladen …</p></div>
   <div class="json-foot">Farblich markiert: ausgewählte Angabe. Objekte und Listen lassen sich einzeln aufklappen.</div>
  </section>`;
  this.host.onclick=e=>{
   const b=e.target.closest('[data-json]');if(b){
    if(b.dataset.json==='close')this.onClose?.();
    if(b.dataset.json==='locate')this.locateSelection(true);
    if(b.dataset.json==='parent'&&this.root!==undefined){const parts=pointerTokens(this.contextPointer);parts.pop();this.showContext(jsonPointer(parts));}
    if(b.dataset.json==='detail'&&this.root!==undefined)this.showContext(this.initialContext);
    if(b.dataset.json==='pdf')this.onOpenPdf?.(this.descriptor);
   }
   const crumb=e.target.closest('[data-json-context]');if(crumb&&this.root!==undefined)this.showContext(crumb.dataset.jsonContext);
  };
 }
 showContext(pointer){valueAtPointer(this.root,pointer);this.contextPointer=pointer;this.renderTree();this.scheduleLocate();}
 renderTree(){
  const tokens=pointerTokens(this.contextPointer),context=valueAtPointer(this.root,this.contextPointer);
  this.nodeByPointer=new Map();
  this.host.querySelector('[data-json="parent"]').disabled=this.contextPointer==='';
  this.host.querySelector('[data-json="detail"]').disabled=this.contextPointer===this.initialContext;
  this.host.querySelector('.json-breadcrumbs').innerHTML=`<span>Ausschnitt</span><button data-json-context="" title="Dokumentwurzel">Wurzel</button>${tokens.map((token,index)=>`<span aria-hidden="true">/</span><button data-json-context="${h(jsonPointer(tokens.slice(0,index+1)))}" title="${h(jsonPointer(tokens.slice(0,index+1)))}">${h(token||'""')}</button>`).join('')}`;
  const tree=document.createElement('div');tree.className='json-tree';tree.append(this.renderNode(context,null,this.contextPointer,true));
  this.host.querySelector('.json-tree-scroll').replaceChildren(tree);
 }
 renderNode(value,key,pointer,isRoot=false){
  const container=isContainer(value),selected=pointer===this.descriptor.pointer,selectedTokens=pointerTokens(this.descriptor.pointer),tokens=pointerTokens(pointer);
  const ancestor=tokens.length<selectedTokens.length&&tokens.every((token,index)=>token===selectedTokens[index]);
  const element=document.createElement(container?'details':'div');element.className=(container?'json-node':'json-leaf')+(selected?' json-selected':'');element.dataset.jsonPointer=pointer;
  if(selected)element.setAttribute('aria-current','true');this.nodeByPointer.set(pointer,element);
  const row=document.createElement(container?'summary':'div');row.className='json-row';if(!container)row.tabIndex=-1;
  if(key!==null){const name=document.createElement('span');name.className='json-key';name.textContent=JSON.stringify(String(key))+': ';row.append(name);}
  if(container){
   const keys=Object.keys(value),isArray=Array.isArray(value),summary=document.createElement('span');summary.className='json-collection';summary.textContent=isArray?`[ ${keys.length} ${keys.length===1?'Eintrag':'Einträge'} ]`:`{ ${keys.length} ${keys.length===1?'Feld':'Felder'} }`;row.append(summary);
   element.append(row);let loaded=false;
   const populate=()=>{
    if(loaded)return;loaded=true;
    const children=document.createElement('div');children.className='json-children';element.append(children);
    const childNodes=new Map(),selectedKey=ancestor?selectedTokens[tokens.length]:null;let shown=PAGE_SIZE;
    const addPage=()=>{
     const {visible}=visibleChildKeys(value,shown,selectedKey);
     for(const childKey of visible)if(!childNodes.has(childKey))childNodes.set(childKey,this.renderNode(value[childKey],childKey,jsonPointer([...tokens,childKey])));
     const nodes=visible.map(childKey=>childNodes.get(childKey));
     if(visible.length<keys.length){const more=document.createElement('button');more.className='json-more';more.textContent=`Weitere Einträge anzeigen (${visible.length} von ${keys.length})`;more.onclick=()=>{shown+=PAGE_SIZE;addPage();};nodes.push(more);}
     if(!keys.length){const empty=document.createElement('span');empty.className='json-empty';empty.textContent=isArray?'Leere Liste':'Leeres Objekt';nodes.push(empty);}
     children.replaceChildren(...nodes);
    };addPage();
   };
   element.addEventListener('toggle',()=>{if(element.open)populate();});
   if(isRoot||selected||ancestor){element.open=true;populate();}
  }else{
   const text=document.createElement('span');text.className='json-value json-'+(value===null?'null':typeof value);text.textContent=JSON.stringify(value);row.append(text);element.append(row);
  }
  if(selected){const marker=document.createElement('span');marker.className='json-selection-label';marker.textContent='Auswahl';row.append(marker);}
  return element;
 }
 scheduleLocate(){const generation=this.generation;requestAnimationFrame(()=>{if(this.opened&&generation===this.generation)this.locateSelection(false);});}
 locateSelection(focus=false){
  if(this.root===undefined)return;
  let selected=this.nodeByPointer.get(this.descriptor.pointer);
  if(!selected){this.contextPointer=this.initialContext;this.renderTree();selected=this.nodeByPointer.get(this.descriptor.pointer);}
  if(!selected)return;
  const tokens=pointerTokens(this.descriptor.pointer);
  for(let depth=0;depth<=tokens.length;depth++){const parent=this.nodeByPointer.get(jsonPointer(tokens.slice(0,depth)));if(parent?.className.split(' ').includes('json-node'))parent.open=true;}
  const row=selected.querySelector('.json-row')||selected,scroll=this.host.querySelector('.json-tree-scroll');
  const rowRect=row.getBoundingClientRect(),scrollRect=scroll.getBoundingClientRect();
  if(rowRect.top<scrollRect.top+12||rowRect.bottom>scrollRect.bottom-12)scroll.scrollTop+=rowRect.top-scrollRect.top-Math.min(64,scroll.clientHeight*.25);
  if(focus)row.focus({preventScroll:true});
 }
 close(){this.opened=false;this.generation++;this.controller?.abort();this.pending=null;this.nodeByPointer.clear();this.root=undefined;this.host.innerHTML='';}
}
