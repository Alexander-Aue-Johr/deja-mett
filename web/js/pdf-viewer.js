import { getDocument, GlobalWorkerOptions } from '../vendor/pdfjs/pdf.min.mjs';
import { escapeHTML as h, relationCategory } from './model.js';
GlobalWorkerOptions.workerSrc = new URL('../vendor/pdfjs/pdf.worker.min.mjs', import.meta.url).href;
const ICON={x:'<path d="m6 6 12 12M6 18 18 6"/>',minus:'<path d="M5 12h14"/>',plus:'<path d="M5 12h14M12 5v14"/>',expand:'<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',file:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6"/>'};
const icon=k=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${ICON[k]||ICON.file}</svg>`;
const labels={selected:'Ausgewählte Angabe',current:'Aktuelle Maßnahme',compatible:'Kombinierbare Maßnahme',extends:'Ergänzt / ändert aktuelle Maßnahme',base:'Wird durch aktuelle Maßnahme ergänzt / geändert',other:'Andere Maßnahme'};
const priority={selected:0,current:1,extends:2,base:3,compatible:4,other:5};
export class SourceViewer {
 constructor(catalogue,onNavigate,options={}){this.data=catalogue;this.onNavigate=onNavigate;this.options=options;this.embedded=Boolean(options.embedded);this.onOpenJson=options.onOpenJson;this.host=options.host||document.getElementById('source-host');this.pdfCache=new Map();this.enabled=new Set(Object.keys(labels));this.generation=0;this.zoom=1;this.selectedIds=[];this.pageNo=1;this.wide=false;this.returnFocus=null;this.paneFraction=.5;this.lastViewportScroll=0;this.targetNavigation=0;this.highlightGroups=[];this.keydown=e=>{if(e.key==='Escape'&&this.opened){if(this.host.querySelector('.pdf-popover'))this.host.querySelector('.pdf-popover').remove();else this.close();}};if(!this.embedded)document.addEventListener('keydown',this.keydown);}
 async open({measureId=null,refs=[],documentId=null,page=null,label='',fieldId=null,detail=null}){
  const wasOpen=this.opened;this.returnFocus=wasOpen?this.returnFocus:document.activeElement;if(!wasOpen)this.lastViewportScroll=window.scrollY;
  this.targetNavigation++;this.measureId=measureId;this.selectedIds=refs.filter(id=>this.data.annotationById.has(id));this.targetIndex=0;
  const first=this.data.annotationById.get(this.selectedIds[0]);this.documentId=documentId||first?.doc||this.data.documents[0]?.id;
  this.label=label;this.detail=detail||{measureId,fieldId,annotationIds:this.selectedIds.slice(),label};this.pageNo=page||first?.page||1;this.opened=true;this.zoom=1;this.wide=false;this.pdfDocument=null;
  if(!this.embedded){document.body.classList.add('source-open');document.body.classList.remove('source-wide');this.setPaneFraction(this.paneFraction);}
  this.renderShell();if(!wasOpen&&!this.embedded)document.getElementById('app').scrollTop=this.lastViewportScroll;await this.loadDocument(this.documentId,this.pageNo,true);
 }
 renderShell(){
  this.resizeObserver?.disconnect();clearTimeout(this.resizeTimer);
  const m=this.data.byId.get(this.measureId),doc=this.data.byDoc.get(this.documentId);
  const docs=this.selectedIds.length?[...new Set(this.selectedIds.map(id=>this.data.annotationById.get(id).doc))]:this.data.documents.map(d=>d.id);
  if(!docs.includes(this.documentId))docs.push(this.documentId);
  this.host.innerHTML=`${this.embedded?'':`<div class="pdf-divider" role="separator" aria-label="Breite von Dashboard und PDF ändern" aria-orientation="vertical" aria-valuemin="25" aria-valuemax="75" aria-valuenow="${Math.round(this.paneFraction*100)}" tabindex="0" title="Ziehen oder Pfeiltasten: Breite ändern · Doppelklick: gleiche Breite"></div>`}
   <section class="pdf-panel${this.wide?' wide':''}" role="region" aria-labelledby="pdf-heading">
    <div class="pdf-head"><div class="pdf-head-main"><strong id="pdf-heading">${h(doc.title)}</strong><small>${m?h(m.code||'')+' · '+h(m.title):'Original-PDF mit zugeordneten Fundstellen'}</small></div>
     ${this.embedded?'':`<button class="btn icon-only wide-toggle" data-pdf="wide" title="PDF allein anzeigen" aria-label="PDF allein anzeigen" aria-pressed="false">${icon('expand')}</button>`}
     <button class="btn icon-only" data-pdf="close" title="${this.embedded?'PDF ausblenden':'PDF schließen (Escape)'}" aria-label="${this.embedded?'PDF ausblenden':'PDF schließen'}">${icon('x')}</button></div>
    <div class="pdf-controls"><label>Seite <input id="pdf-page-input" aria-label="PDF-Seite" type="number" min="1" max="${doc.page_count}" value="${this.pageNo}"> / <span id="pdf-page-count">${doc.page_count}</span></label><button class="btn icon-only small" data-pdf="zoom-out" aria-label="Verkleinern">${icon('minus')}</button><span id="pdf-zoom">100 %</span><button class="btn icon-only small" data-pdf="zoom-in" aria-label="Vergrößern">${icon('plus')}</button><button class="btn small" data-pdf="fit">Einpassen</button><span class="spacer"></span>${docs.length>1?`<select id="pdf-document" aria-label="Quelldokument">${docs.map(id=>`<option value="${h(id)}" ${id===this.documentId?'selected':''}>${h(this.data.byDoc.get(id)?.short_title||id)}</option>`).join('')}</select>`:''}<a class="btn small" id="pdf-original" href="${h(doc.url)}#page=${this.pageNo}" target="_blank" rel="noopener">Original-PDF</a></div>
    <details class="pdf-legend-wrap" ${this.embedded||window.matchMedia('(max-width: 800px)').matches?'':'open'}><summary>Markierungen & Farben</summary><div class="pdf-legend">${Object.entries(labels).map(([key,label])=>`<label><input type="checkbox" data-category="${key}" ${this.enabled.has(key)?'checked':''}><i class="swatch ${key}"></i>${label}</label>`).join('')}</div></details>
    <div class="pdf-selected" ${this.selectedIds.length?'':'hidden'}><div class="quote" tabindex="0" aria-label="Vollständige ausgewählte Angabe">${h(this.label||this.data.annotationById.get(this.selectedIds[0])?.quote||'')}</div><button class="btn small" data-pdf="target">Zur Fundstelle</button><button class="btn small" data-pdf="next-target" title="Nächste Fundstelle dieser Angabe">Weitere Fundstelle</button>${this.onOpenJson?'<button class="btn small pdf-detail-json" data-pdf="json" title="Diesen Datensatz im JSON ansehen">JSON ansehen</button>':''}</div>
    <div class="pdf-scroll" tabindex="0" aria-label="PDF-Seiten"><div class="pdf-pages"><div class="empty">PDF wird geladen …</div></div></div>
    <div class="pdf-foot">Nicht markierte Bereiche sind noch keiner Maßnahme zugeordnet. Eine Markierung kann mehrere Zuordnungen haben; Anklicken zeigt sie. Farben beschreiben dokumentierte Beziehungen.</div>
   </section>`;
  this.scroll=this.host.querySelector('.pdf-scroll');this.panel=this.host.querySelector('.pdf-panel');
  this.host.onclick=e=>{
   const b=e.target.closest('[data-pdf]');if(b){const a=b.dataset.pdf;
    if(a==='close'){if(this.options.onClose)this.options.onClose();else this.close();}
    if(a==='wide')this.toggleWide();if(a==='zoom-in')this.changeZoom(Math.min(2.5,this.zoom+.2));if(a==='zoom-out')this.changeZoom(Math.max(.5,this.zoom-.2));if(a==='fit')this.changeZoom(1);
    if(a==='target'){this.targetNavigation++;this.gotoSelected();}if(a==='next-target')this.nextTarget();if(a==='json')this.onOpenJson?.(this.detail);
   }
   const box=e.target.closest('[data-annotations]');if(box)this.showAnnotation(box.dataset.annotations.split(' '));
   const open=e.target.closest('[data-open-measure]');if(open)this.navigateOwner(this.popoverOwners?.[Number(open.dataset.ownerIndex)]||{measure_id:open.dataset.openMeasure,annotationIds:[]});
   const json=e.target.closest('[data-open-json-owner]');if(json){const owner=this.popoverOwners?.[Number(json.dataset.openJsonOwner)];if(owner)this.openOwnerJson(owner);}
   if(e.target.closest('.close-pop'))this.host.querySelector('.pdf-popover')?.remove();
  };
  this.host.onchange=e=>{if(e.target.matches('[data-category]')){const c=e.target.dataset.category;e.target.checked?this.enabled.add(c):this.enabled.delete(c);this.applyVisibility();}if(e.target.id==='pdf-page-input'){this.targetNavigation++;this.goPage(Number(e.target.value));}if(e.target.id==='pdf-document'){this.targetNavigation++;this.documentId=e.target.value;this.loadDocument(this.documentId,1,true);}};
  let scrollRaf=null;this.scroll.onscroll=()=>{if(scrollRaf)return;scrollRaf=requestAnimationFrame(()=>{scrollRaf=null;this.updateCurrentPage();});};
  this.setupPaneResize();
  this.host.querySelector('[data-pdf="close"]').focus({preventScroll:true});
 }
 async pdf(id){if(this.pdfCache.has(id))return this.pdfCache.get(id);const doc=this.data.byDoc.get(id);const promise=getDocument({url:new URL(doc.url,document.baseURI).href,cMapUrl:new URL('vendor/pdfjs/cmaps/',document.baseURI).href,cMapPacked:true,standardFontDataUrl:new URL('vendor/pdfjs/standard_fonts/',document.baseURI).href,wasmUrl:new URL('vendor/pdfjs/wasm/',document.baseURI).href,isEvalSupported:false,enableXfa:false}).promise;this.pdfCache.set(id,promise);try{return await promise;}catch(error){this.pdfCache.delete(id);throw error;}}
 async loadDocument(id,page=1,jump=false){
  const gen=++this.generation;this.cancelRenders();this.observer?.disconnect();this.pdfDocument=null;this.highlightGroups=[];this.host.querySelector('.pdf-popover')?.remove();
  this.host.querySelector('.pdf-pages').innerHTML='<div class="empty">PDF wird geladen …</div>';
  const d=this.data.byDoc.get(id);this.documentId=id;this.pageNo=Math.max(1,Math.min(d.page_count,page));
  this.host.querySelector('#pdf-heading').textContent=d.title;this.host.querySelector('#pdf-original').href=d.url+'#page='+this.pageNo;
  this.host.querySelector('#pdf-page-count').textContent=d.page_count;this.host.querySelector('#pdf-page-input').max=d.page_count;
  this.docAnnotations=this.data.annotations.filter(a=>a.doc===id&&!a.historical_only);this.pageAnnotations=new Map();for(const a of this.docAnnotations){if(!this.pageAnnotations.has(a.page))this.pageAnnotations.set(a.page,[]);this.pageAnnotations.get(a.page).push(a);}
  try{const loaded=await this.pdf(id);if(gen!==this.generation||!this.opened)return false;this.pdfDocument=loaded;this.buildPages();if(jump&&this.selectedIds.some(k=>this.data.annotationById.get(k)?.doc===id))this.gotoSelected();else this.goPage(this.pageNo);return true;}
  catch(error){if(gen===this.generation)this.host.querySelector('.pdf-pages').innerHTML=`<div class="error-banner"><h2>PDF konnte nicht geladen werden</h2><p>${h(error.message)}</p><p>Das vollständige Projekt über START.bat oder start.py öffnen. Das Original ist im Ordner web/pdf enthalten.</p><button class="btn" data-pdf="close">Schließen</button></div>`;return false;}
 }
 buildPages(){
  this.cancelRenders();this.observer?.disconnect();const d=this.data.byDoc.get(this.documentId);const style=getComputedStyle(this.scroll),available=Math.max(120,this.scroll.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight));this.lastRenderWidth=this.scroll.clientWidth;this.renders=new Map();this.renderedPages=new Set();
  this.host.querySelector('.pdf-pages').innerHTML=d.pages.map(p=>{const scale=Math.min(1.8,available/p.width)*this.zoom;return `<div class="pdf-page" id="pdf-page-${p.number}" data-page="${p.number}" data-scale="${scale}" style="width:${p.width*scale}px;height:${p.height*scale}px"><span class="page-placeholder">Seite ${p.number}</span><span class="page-number">${p.number}</span></div>`;}).join('');
  this.observer=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){this.renderPage(Number(entry.target.dataset.page));}}, {root:this.scroll,rootMargin:'700px 0px'});
  for(const p of this.host.querySelectorAll('.pdf-page'))this.observer.observe(p);
  this.host.querySelector('#pdf-zoom').textContent=Math.round(this.zoom*100)+' %';this.refreshHighlights();
 }
 cancelRenders(){if(this.renders)for(const r of this.renders.values())try{r.cancel();}catch{}this.renders=new Map();}
 async renderPage(no){
  if(!this.pdfDocument||this.renderedPages.has(no)||this.renders.has(no)||!this.opened)return;const gen=this.generation;const holder=this.host.querySelector('#pdf-page-'+no);if(!holder)return;this.renderedPages.add(no);
  try{const page=await this.pdfDocument.getPage(no);if(gen!==this.generation||!holder.isConnected)return;const scale=Number(holder.dataset.scale);const viewport=page.getViewport({scale});const ratio=Math.min(window.devicePixelRatio||1,2);const canvas=document.createElement('canvas');canvas.width=Math.ceil(viewport.width*ratio);canvas.height=Math.ceil(viewport.height*ratio);canvas.setAttribute('aria-label',`Original-PDF, Seite ${no}`);canvas.setAttribute('role','img');holder.prepend(canvas);const task=page.render({canvasContext:canvas.getContext('2d',{alpha:false}),viewport,transform:ratio!==1?[ratio,0,0,ratio,0,0]:null,background:'#fff'});this.renders.set(no,task);await task.promise;if(gen===this.generation){holder.classList.add('rendered');this.renders.delete(no);} }
  catch(error){if(gen!==this.generation||!holder.isConnected||error.name==='RenderingCancelledException')return;this.renderedPages.delete(no);this.renders.delete(no);if(holder.isConnected)holder.querySelector('.page-placeholder').textContent='Seite konnte nicht gerendert werden.';console.error('PDF page render',no,error);}
 }
 category(a){if(this.selectedIds.includes(a.id))return 'selected';if(!this.measureId)return 'other';return (a.owners||[]).map(o=>relationCategory(this.data,this.measureId,o.measure_id)).sort((a,b)=>priority[a]-priority[b])[0]||'other';}
 refreshHighlights(){
  for(const box of this.host.querySelectorAll('.pdf-box'))box.remove();this.highlightGroups=[];if(!this.docAnnotations)return;
  const doc=this.data.byDoc.get(this.documentId),groups=new Map();
  // A fact anchor can reuse a parent's exact line rectangle. Keep one visual
  // surface per geometry and retain every annotation behind that surface.
  for(const annotation of this.docAnnotations){
   const category=this.category(annotation);
   for(const box of annotation.boxes||[]){
    const key=JSON.stringify([annotation.doc,annotation.page,...box]);
    if(!groups.has(key))groups.set(key,{page:annotation.page,box,members:new Map()});
    groups.get(key).members.set(annotation.id,{annotation,category});
   }
  }
  for(const group of groups.values()){
   const holder=this.host.querySelector('#pdf-page-'+group.page),page=doc.pages[group.page-1];if(!holder||!page)continue;
   const [x0,y0,x1,y1]=group.box,button=document.createElement('button');
   group.members=[...group.members.values()];group.button=button;
   button.dataset.annotations=group.members.map(m=>m.annotation.id).join(' ');
   button.style.cssText=`left:${100*x0/page.width}%;top:${100*y0/page.height}%;width:${100*(x1-x0)/page.width}%;height:${100*(y1-y0)/page.height}%`;
   holder.append(button);this.highlightGroups.push(group);
  }
  this.applyVisibility();
 }
 applyVisibility(){
  for(const group of this.highlightGroups||[]){
   const ranked=group.members.slice().sort((a,b)=>priority[a.category]-priority[b.category]);
   const active=ranked.find(m=>this.enabled.has(m.category)),primary=active||ranked[0],button=group.button;if(!primary)continue;
   const names=[...new Set(group.members.flatMap(m=>(m.annotation.owners||[]).map(o=>this.data.byId.get(o.measure_id)?.code||this.data.byId.get(o.measure_id)?.title||o.label||'')))].filter(Boolean);
   button.className='pdf-box '+primary.category;button.dataset.annotation=primary.annotation.id;button.dataset.color=primary.category;button.hidden=!active;
   button.title=`${labels[primary.category]} · ${names.slice(0,7).join(', ')}${names.length>7?' …':''}${group.members.length>1?' · '+group.members.length+' zugeordnete Angaben':''}\n${String(primary.annotation.quote||'').slice(0,180)}`;
   button.setAttribute('aria-label',button.title);
  }
 }

 goPage(no){const d=this.data.byDoc.get(this.documentId);this.pageNo=Math.max(1,Math.min(d.page_count,Number.isFinite(no)?Math.round(no):1));const holder=this.host.querySelector('#pdf-page-'+this.pageNo);if(holder){this.scroll.scrollTop=holder.offsetTop-18;this.renderPage(this.pageNo);}this.updatePageControl();}
 gotoSelected(){const a=this.selectedIds.map(id=>this.data.annotationById.get(id)).find(a=>a.doc===this.documentId);if(!a)return;this.goAnnotation(a);}
 goAnnotation(a){if(!this.opened||a?.doc!==this.documentId||!a.boxes?.length)return;const holder=this.host.querySelector('#pdf-page-'+a.page);if(!holder)return;const p=this.data.byDoc.get(a.doc).pages[a.page-1];this.pageNo=a.page;this.renderPage(a.page);this.scroll.scrollTop=holder.offsetTop+(a.boxes[0][1]/p.height)*holder.clientHeight-Math.min(110,this.scroll.clientHeight*.22);this.updatePageControl();const target=this.host.querySelector(`[data-annotations~="${CSS.escape(a.id)}"]`);if(target&&!target.hidden&&this.enabled.has('selected')&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches)target.animate([{outline:'4px solid #dc8c00'},{outline:'0px solid transparent'}],{duration:1300});}
 async nextTarget(){
  if(!this.selectedIds.length)return;
  const sourceSet=this.selectedIds,request=++this.targetNavigation;
  this.targetIndex=((this.targetIndex||0)+1)%sourceSet.length;
  const a=this.data.annotationById.get(sourceSet[this.targetIndex]);if(!a)return;
  if(a.doc!==this.documentId||!this.pdfDocument){const loaded=await this.loadDocument(a.doc,a.page);if(loaded===false)return;}
  if(!this.opened||request!==this.targetNavigation||sourceSet!==this.selectedIds||a.doc!==this.documentId)return;
  const sel=this.host.querySelector('#pdf-document');if(sel)sel.value=a.doc;this.goAnnotation(a);
 }
 captureView(){
  const pages=[...this.host.querySelectorAll('.pdf-page')];if(!pages.length)return null;
  const inset=Math.min(80,this.scroll.clientHeight*.2),y=this.scroll.scrollTop+inset;
  let current=pages[0];for(const holder of pages){if(holder.offsetTop>y)break;current=holder;}
  return {page:Number(current.dataset.page),fraction:(y-current.offsetTop)/Math.max(1,current.clientHeight),inset};
 }
 restoreView(anchor){
  if(!anchor)return;const holder=this.host.querySelector('#pdf-page-'+anchor.page);if(!holder)return;
  this.pageNo=anchor.page;this.scroll.scrollTop=holder.offsetTop+anchor.fraction*holder.clientHeight-anchor.inset;this.renderPage(anchor.page);this.updatePageControl();
 }
 updateCurrentPage(){if(!this.opened)return;const anchor=this.captureView();if(anchor){this.pageNo=anchor.page;this.updatePageControl();}}

 updatePageControl(){const input=this.host.querySelector('#pdf-page-input');if(input&&document.activeElement!==input)input.value=this.pageNo;const a=this.host.querySelector('#pdf-original');if(a)a.href=this.data.byDoc.get(this.documentId).url+'#page='+this.pageNo;}
 changeZoom(z){this.zoom=z;if(!this.pdfDocument)return;const anchor=this.captureView();this.generation++;this.buildPages();if(anchor)this.restoreView(anchor);else this.goPage(this.pageNo);}
 ownerTarget(owner){return {measureId:owner.measure_id,fieldId:owner.field_id||null,annotationIds:[...(owner.annotationIds||[])],kind:owner.kind||'',label:owner.label||''};}
 openOwnerJson(owner){if(owner)this.onOpenJson?.(this.ownerTarget(owner));}
 navigateOwner(owner){
  if(!owner?.measure_id)return;if(this.wide)this.toggleWide();
  const target=this.ownerTarget(owner);this.host.querySelector('.pdf-popover')?.remove();
  if(this.measureId!==owner.measure_id)this.setMeasureContext(owner.measure_id);
  this.onNavigate?.(owner.measure_id,target);
 }
 showAnnotation(ids){
  const annotations=[...new Set(Array.isArray(ids)?ids:[ids])].map(id=>this.data.annotationById.get(id)).filter(Boolean);if(!annotations.length)return;
  this.host.querySelector('.pdf-popover')?.remove();const owners=new Map(),quotes=new Map();
  for(const a of annotations){
   for(const owner of a.owners||[]){
    const key=JSON.stringify([owner.measure_id,owner.field_id||'',owner.kind||'']);
    if(!owners.has(key))owners.set(key,{...owner,annotationIds:[]});
    const current=owners.get(key);if(!current.annotationIds.includes(a.id))current.annotationIds.push(a.id);
   }
   const quote=String(a.quote||'');if(!quotes.has(quote))quotes.set(quote,[]);quotes.get(quote).push(a);
  }
  const measureIds=[...new Set([...owners.values()].map(o=>o.measure_id))],annotationIds=annotations.map(a=>a.id),resolved=[];
  for(const measureId of measureIds){
   const targets=this.options.resolveTargets?.({measureId,annotationIds});
   if(Array.isArray(targets)&&targets.length){
    const distinct=new Map();
    for(const t of targets){
     const key=JSON.stringify([t.fieldId||'',t.kind||'']);if(distinct.has(key))continue;
     const matched=annotationIds.filter(id=>(t.refs||annotationIds).includes(id));
     distinct.set(key,{measure_id:measureId,field_id:t.fieldId||'',kind:t.kind||'',label:t.label||t.fieldId||'Datensatz',annotationIds:matched.length?matched:annotationIds.slice()});
    }
    resolved.push(...distinct.values());
   }else resolved.push(...[...owners.values()].filter(o=>o.measure_id===measureId));
  }
  this.popoverOwners=resolved;
  const kindLabels={title:'Titel',code:'Maßnahmencode',summary:'Kurzbeschreibung',payment:'Prämie',requirement:'Auflage',source_context:'Quellenkontext',fact:'Einzelangabe',structured_fact:'Einzelangabe',rule:'Logische Regel',structured_rule:'Logische Regel',classification:'Klassifikation',relation:'Beziehung',document:'Dokument'};
  const pop=document.createElement('div');pop.className='pdf-popover';
  pop.innerHTML=`<button class="close-pop" aria-label="Fundstellendetails schließen">${icon('x')}</button><h3>Fundstelle auf Seite ${annotations[0].page}</h3>
   ${annotations.length>1?`<p class="inline-note">${annotations.length} Angaben teilen dieses Rechteck. Alle zugehörigen Belege und Detailzuordnungen sind hier erreichbar.</p>`:''}
   ${[...quotes].map(([quote,as])=>`<div class="annotation-quote" data-source-annotation-ids="${h(as.map(a=>a.id).join(' '))}">${as.some(a=>this.selectedIds.includes(a.id))?'<span class="tag note">Ausgewählte Angabe</span>':''}<p>${h(quote)}</p></div>`).join('')}
   <div class="annotation-owner-list">${measureIds.map(measureId=>{
    const m=this.data.byId.get(measureId),category=m?relationCategory(this.data,this.measureId,m.id):'other';
    return `<section class="annotation-owner-group"><h4><i class="swatch ${h(category)}"></i><span>${h(m?.code||'')} · ${h(m?.title||measureId)}</span></h4>${resolved.map((o,index)=>({o,index})).filter(({o})=>o.measure_id===measureId).map(({o,index})=>`<div class="owner annotation-owner-field"><div class="annotation-owner-text"><span class="annotation-owner-kind">${h(kindLabels[o.kind]||o.kind||'Angabe')}</span><button class="link-button" data-open-measure="${h(o.measure_id)}" data-owner-index="${index}" data-field-id="${h(o.field_id||'')}" title="Diese Angabe im Dashboard anzeigen">${h(o.label||o.field_id||'Maßnahme öffnen')}</button>${o.field_id?`<code class="annotation-owner-id">${h(o.field_id)}</code>`:''}</div>${this.onOpenJson?`<button class="btn small" data-open-json-owner="${index}" aria-label="JSON für ${h(o.label||o.field_id||'diese Angabe')} ansehen">JSON</button>`:''}</div>`).join('')}</section>`;
   }).join('')}</div>${resolved.length?'':'<p class="inline-note">Für diese Fundstelle ist noch keine Detailzuordnung hinterlegt.</p>'}`;
  this.panel.append(pop);pop.querySelector?.('.close-pop')?.focus?.({preventScroll:true});
 }

 setPaneFraction(value){
  const width=window.innerWidth,min=Math.max(.25,340/width),max=Math.min(.75,1-340/width);
  this.paneFraction=Math.max(Math.min(min,.5),Math.min(Math.max(max,.5),value));
  document.body.style.setProperty('--source-pane-size',`${this.paneFraction*100}%`);
  const divider=this.host.querySelector('.pdf-divider');if(divider){divider.setAttribute('aria-valuenow',String(Math.round(this.paneFraction*100)));divider.setAttribute('aria-valuemin',String(Math.round(Math.min(min,.5)*100)));divider.setAttribute('aria-valuemax',String(Math.round(Math.max(max,.5)*100)));}
 }
 toggleWide(){
  const dashboard=document.getElementById('app');if(!this.wide)this.dashboardScroll=dashboard.scrollTop;this.wide=!this.wide;document.body.classList.toggle('source-wide',this.wide);if(!this.wide)dashboard.scrollTop=this.dashboardScroll||0;this.panel.classList.toggle('wide',this.wide);
  const b=this.host.querySelector('[data-pdf="wide"]');b.title=this.wide?'Dashboard und PDF nebeneinander anzeigen':'PDF allein anzeigen';b.setAttribute('aria-label',b.title);b.setAttribute('aria-pressed',String(this.wide));
  if(!this.wide)this.setPaneFraction(this.paneFraction);this.scheduleReflow();
 }
 setupPaneResize(){
  const divider=this.embedded?null:this.host.querySelector('.pdf-divider');
  if(divider){divider.onpointerdown=e=>{if(e.button!==0||this.wide)return;e.preventDefault();divider.setPointerCapture(e.pointerId);divider.classList.add('dragging');document.body.classList.add('resizing-panes');};
  divider.onpointermove=e=>{if(divider.hasPointerCapture(e.pointerId))this.setPaneFraction((window.innerWidth-e.clientX)/window.innerWidth);};
  const stop=e=>{if(divider.hasPointerCapture(e.pointerId))divider.releasePointerCapture(e.pointerId);divider.classList.remove('dragging');document.body.classList.remove('resizing-panes');};
  divider.onpointerup=stop;divider.onpointercancel=stop;
  divider.ondblclick=()=>this.setPaneFraction(.5);
  divider.onkeydown=e=>{if(!['ArrowLeft','ArrowRight','Home'].includes(e.key))return;e.preventDefault();this.setPaneFraction(e.key==='Home'?.5:this.paneFraction+(e.key==='ArrowLeft'?1:-1)*40/window.innerWidth);};
  }
  this.resizeObserver=new ResizeObserver(()=>{if(!this.embedded)this.setPaneFraction(this.paneFraction);if(this.opened&&this.pdfDocument&&this.scroll.clientWidth>0&&Math.abs(this.scroll.clientWidth-(this.lastRenderWidth||0))>2)this.scheduleReflow();});this.resizeObserver.observe(this.scroll);if(!this.embedded)this.setPaneFraction(this.paneFraction);
 }
 setMeasureContext(id){
  if(!this.opened)return;this.targetNavigation++;this.measureId=id;this.selectedIds=[];this.targetIndex=0;this.label='';
  const measure=this.data.byId.get(id),label=this.host.querySelector('.pdf-head small'),selected=this.host.querySelector('.pdf-selected');
  if(label)label.textContent=measure?`${measure.code||''} · ${measure.title}`:'';if(selected)selected.hidden=true;
  this.host.querySelector('.pdf-popover')?.remove();this.refreshHighlights();
 }
 scheduleReflow(){clearTimeout(this.resizeTimer);this.resizeTimer=setTimeout(()=>{if(!this.opened||!this.pdfDocument||(this.embedded&&this.scroll.clientWidth===0))return;const anchor=this.captureView();this.generation++;this.buildPages();if(anchor)this.restoreView(anchor);else this.goPage(this.pageNo);},100);}

 close(){const dashboard=document.getElementById('app'),scrollTop=this.wide?this.dashboardScroll||0:dashboard.scrollTop;this.opened=false;this.targetNavigation++;this.generation++;this.observer?.disconnect();this.resizeObserver?.disconnect();clearTimeout(this.resizeTimer);this.cancelRenders();this.pdfDocument=null;this.highlightGroups=[];this.host.innerHTML='';if(!this.embedded){document.body.classList.remove('source-open','source-wide','resizing-panes');window.scrollTo(0,scrollTop);this.returnFocus?.focus?.({preventScroll:true});}}

}
