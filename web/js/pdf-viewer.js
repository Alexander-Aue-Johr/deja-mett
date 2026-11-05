import {pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL} from './pdf-representation.js';
import { getDocument, GlobalWorkerOptions } from '../vendor/pdfjs/pdf.min.mjs';
import { escapeHTML as h, relationCategory } from './model.js';
import { PdfHighlightIndex, groupPageAnnotations, HIGHLIGHT_PRIORITY } from './pdf-highlight-index.js';
GlobalWorkerOptions.workerSrc = new URL('../vendor/pdfjs/pdf.worker.min.mjs', import.meta.url).href;
const ICON={x:'<path d="m6 6 12 12M6 18 18 6"/>',minus:'<path d="M5 12h14"/>',plus:'<path d="M5 12h14M12 5v14"/>',expand:'<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',file:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6"/>'};
const icon=k=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${ICON[k]||ICON.file}</svg>`;
const labels={selected:'Ausgewählte Angabe',current:'Aktuelle Maßnahme',compatible:'Kombinierbare Maßnahme',extends:'Ergänzt / ändert aktuelle Maßnahme',base:'Wird durch aktuelle Maßnahme ergänzt / geändert',other:'Andere Maßnahme'};
const priority=HIGHLIGHT_PRIORITY;
export class SourceViewer {
 constructor(catalogue,onNavigate,options={}){this.data=catalogue;this.onNavigate=onNavigate;this.options=options;this.embedded=Boolean(options.embedded);this.onOpenJson=options.onOpenJson;this.host=options.host||document.getElementById('source-host');this.pdfCache=new Map();this.highlightIndex=new PdfHighlightIndex(catalogue);this.enabled=new Set(Object.keys(labels));this.generation=0;this.zoom=1;this.selectedIds=[];this.pageNo=1;this.wide=false;this.returnFocus=null;this.paneFraction=.5;this.lastViewportScroll=0;this.targetNavigation=0;this.highlightGroups=[];this.pageHighlights=new Map();this.pageRequests=new Map();this.activePulses=new Map();this.guideNodes=new Map();this.guideRaf=null;this.targetRegions=[];this.keydown=e=>{if(e.key==='Escape'&&this.opened){if(this.host.querySelector('.pdf-popover'))this.host.querySelector('.pdf-popover').remove();else this.close();}};if(!this.embedded)document.addEventListener('keydown',this.keydown);}
 async open({measureId=null,refs=[],documentId=null,page=null,label='',fieldId=null,detail=null}){
  const wasOpen=this.opened;this.returnFocus=wasOpen?this.returnFocus:document.activeElement;if(!wasOpen)this.lastViewportScroll=window.scrollY;
  const request=++this.targetNavigation,nextRefs=refs.filter(id=>this.data.annotationById.has(id));
  const changed=measureId!==this.measureId||nextRefs.length!==this.selectedIds.length||nextRefs.some((id,i)=>id!==this.selectedIds[i]);
  if(changed){this.cancelPulses();this.selectedIds=nextRefs;}this.measureId=measureId;this.targetIndex=0;
  const first=this.data.annotationById.get(this.selectedIds[0]),nextDocumentId=documentId||first?.doc||this.data.documents[0]?.id,targetPage=page||first?.page||1;
  this.label=label;this.detail=detail||{measureId,fieldId,annotationIds:this.selectedIds.slice(),label};this.opened=true;
  if(!wasOpen){
   this.documentId=nextDocumentId;this.pageNo=targetPage;this.zoom=1;this.wide=false;this.pdfDocument=null;
   if(!this.embedded){document.body.classList.add('source-open');document.body.classList.remove('source-wide');this.setPaneFraction(this.paneFraction);}
   this.renderShell();if(!this.embedded)document.getElementById('app').scrollTop=this.lastViewportScroll;
  }else{this.updateSelectionControls(nextDocumentId);this.host.querySelector('.pdf-popover')?.remove();if(changed&&this.documentId===nextDocumentId)this.refreshHighlights();}
  // loadDocument reuses both a finished PDF and a pending request. An identical
  // source click keeps the shell, canvases, zoom and overlay buttons intact.
  const loaded=await this.loadDocument(nextDocumentId,targetPage,false);
  if(!loaded||!this.opened||request!==this.targetNavigation)return false;
  this.atlas?.setSelection?.(this.measureId,this.selectedIds.slice());
  if(this.selectedIds.some(id=>this.data.annotationById.get(id)?.doc===nextDocumentId))this.gotoSelected();else this.goPage(targetPage);
  return true;
 }
 updateSelectionControls(documentId=this.documentId){
  const measure=this.data.byId.get(this.measureId),subtitle=this.host.querySelector('.pdf-head small'),text=measure?`${measure.code||''} · ${measure.title}`:'Original-PDF mit zugeordneten Fundstellen';
  if(subtitle&&subtitle.textContent!==text)subtitle.textContent=text;
  const selected=this.host.querySelector('.pdf-selected'),quote=this.host.querySelector('.pdf-selected .quote'),label=this.label||this.data.annotationById.get(this.selectedIds[0])?.quote||'';
  if(selected)selected.hidden=!this.selectedIds.length;if(quote&&quote.textContent!==label)quote.textContent=label;
  const docs=this.selectedIds.length?[...new Set(this.selectedIds.map(id=>this.data.annotationById.get(id).doc))]:this.data.documents.map(d=>d.id);
  if(!docs.includes(documentId))docs.push(documentId);
  let selector=this.host.querySelector('#pdf-document');
  if(docs.length>1&&!selector){selector=document.createElement('select');selector.id='pdf-document';selector.setAttribute('aria-label','Quelldokument');this.host.querySelector('#pdf-original')?.before(selector);}
  if(selector){
   const signature=docs.join(' ');if(selector.dataset.documents!==signature){selector.innerHTML=docs.map(id=>`<option value="${h(id)}">${h(this.data.byDoc.get(id)?.short_title||id)}</option>`).join('');selector.dataset.documents=signature;}
   selector.hidden=docs.length<2;if(selector.value!==documentId)selector.value=documentId;
  }
 }
 /** Open the spatial overview without taking ownership of the cached PDF. */
 async showAtlas() {
  if (!this.opened || !this.pdfDocument) return false;
  this.closeAtlas();
  const request = this.atlasRequest;
  const documentId = this.documentId;
  const pdf = this.pdfDocument;
  const button = this.host.querySelector('[data-pdf="atlas"]');
  if (button) button.disabled = true;
  this.host.querySelector('.pdf-atlas-error')?.remove();
  let atlas = null;
  try {
   const load = this.options.loadAtlas || (() => import('./pdf-atlas.js'));
   const {PdfAtlas} = await load();
   if (request !== this.atlasRequest || !this.opened
       || this.documentId !== documentId || this.pdfDocument !== pdf) return false;
   atlas = new PdfAtlas(this.data, {
    onClose: () => {
     if (this.atlas !== atlas) return;
     this.atlas = null;
     this.atlasRequest++;
     if (button) button.disabled = false;
    },
    onOpenPage: page => {
     if (this.atlas !== atlas) return;
     this.closeAtlas();
     this.goPage(page);
    },
    onOpenRegion: ({page, annotationIds, box}) => {
     if (this.atlas !== atlas) return;
     this.closeAtlas();
     const annotation = annotationIds.map(id => this.data.annotationById.get(id))
      .find(item => item?.doc === documentId && item.page === page);
     if (annotation) this.goAnnotation(annotation, box || annotation.boxes?.[0]);
     else this.goPage(page);
     this.showAnnotation(annotationIds);
    },
    onOpenMeasure: measure => {
     if (this.atlas !== atlas) return;
     this.closeAtlas();
     this.navigateOwner({
      measure_id: measure.id,
      annotationIds: measure.annotationIds,
      label: measure.title,
     });
    },
   });
   this.atlas = atlas;
   await atlas.open({
    documentId, pdf, pageNumber: this.pageNo,
    measureId: this.measureId, annotationIds: this.selectedIds.slice(),
   });
   if (request !== this.atlasRequest || !this.opened || this.documentId !== documentId) {
    atlas.dispose();
    return false;
   }
   return true;
  } catch (error) {
   atlas?.dispose();
   if (this.atlas === atlas) this.atlas = null;
   if (request === this.atlasRequest && this.opened) {
    const notice = document.createElement('p');
    notice.className = 'pdf-atlas-error';
    notice.setAttribute('role', 'alert');
    notice.textContent = 'Die 3D-Übersicht konnte nicht geöffnet werden: '
     + error.message + ' Die PDF-Leseansicht bleibt verfügbar.';
    this.panel.append(notice);
   }
   return false;
  } finally {
   // An old import must not enable the launcher of a newer pending request.
   if (button && request === this.atlasRequest) button.disabled = false;
  }
 }

 closeAtlas() {
  this.atlasRequest = (this.atlasRequest || 0) + 1;
  const atlas = this.atlas;
  this.atlas = null;
  atlas?.dispose();
  const button = this.host.querySelector('[data-pdf="atlas"]');
  if (button) button.disabled = false;
 }

 /** A hidden source pane must not leave a modal or graphics work alive. */
 setVisible(visible) {
  if (!visible) this.closeAtlas();
 }
 renderShell(){
  this.resizeObserver?.disconnect();clearTimeout(this.resizeTimer);
  const m=this.data.byId.get(this.measureId),doc=this.data.byDoc.get(this.documentId);
  const docs=this.selectedIds.length?[...new Set(this.selectedIds.map(id=>this.data.annotationById.get(id).doc))]:this.data.documents.map(d=>d.id);
  if(!docs.includes(this.documentId))docs.push(this.documentId);
  this.clearTargetGuides();this.host.innerHTML=`${this.embedded?'':`<div class="pdf-divider" role="separator" aria-label="Breite von Dashboard und PDF ändern" aria-orientation="vertical" aria-valuemin="25" aria-valuemax="75" aria-valuenow="${Math.round(this.paneFraction*100)}" tabindex="0" title="Ziehen oder Pfeiltasten: Breite ändern · Doppelklick: gleiche Breite"></div>`}
   <section class="pdf-panel${this.wide?' wide':''}" role="region" aria-labelledby="pdf-heading">
    <div class="pdf-head"><div class="pdf-head-main"><strong id="pdf-heading">${h(doc.title)}</strong><small>${m?h(m.code||'')+' · '+h(m.title):'Original-PDF mit zugeordneten Fundstellen'}</small></div>
     ${this.embedded?'':`<button class="btn icon-only wide-toggle" data-pdf="wide" title="PDF allein anzeigen" aria-label="PDF allein anzeigen" aria-pressed="false">${icon('expand')}</button>`}
     <button class="btn small" data-pdf="atlas" title="PDF-Seiten und Maßnahmen räumlich erkunden">3D-Übersicht</button>
     <button class="btn icon-only" data-pdf="close" title="${this.embedded?'PDF ausblenden':'PDF schließen (Escape)'}" aria-label="${this.embedded?'PDF ausblenden':'PDF schließen'}">${icon('x')}</button></div>
    <div class="pdf-controls"><label>Seite <input id="pdf-page-input" aria-label="PDF-Seite" type="number" min="1" max="${doc.page_count}" value="${this.pageNo}"> / <span id="pdf-page-count">${doc.page_count}</span></label><button class="btn icon-only small" data-pdf="zoom-out" aria-label="Verkleinern">${icon('minus')}</button><span id="pdf-zoom">100 %</span><button class="btn icon-only small" data-pdf="zoom-in" aria-label="Vergrößern">${icon('plus')}</button><button class="btn small" data-pdf="fit">Einpassen</button><span class="spacer"></span>${docs.length>1?`<select id="pdf-document" aria-label="Quelldokument">${docs.map(id=>`<option value="${h(id)}" ${id===this.documentId?'selected':''}>${h(this.data.byDoc.get(id)?.short_title||id)}</option>`).join('')}</select>`:''}<a class="btn small" id="pdf-original" href="${h((doc.representation||doc.pdf_files)?pdfResourceURL(doc,document.baseURI).href:doc.url)}#page=${this.pageNo}" target="_blank" rel="noopener">${h(pdfRepresentationLabel(doc))}</a></div>
    <p class="pdf-representation-note" ${pdfRepresentationNote(doc)?'':'hidden'}>${h(pdfRepresentationNote(doc))}</p>
    <details class="pdf-legend-wrap" ${this.embedded||window.matchMedia('(max-width: 800px)').matches?'':'open'}><summary>Markierungen & Farben</summary><div class="pdf-legend">${Object.entries(labels).map(([key,label])=>`<label><input type="checkbox" data-category="${key}" ${this.enabled.has(key)?'checked':''}><i class="swatch ${key}"></i>${label}</label>`).join('')}</div></details>
    <div class="pdf-selected" ${this.selectedIds.length?'':'hidden'}><div class="quote" tabindex="0" aria-label="Vollständige ausgewählte Angabe">${h(this.label||this.data.annotationById.get(this.selectedIds[0])?.quote||'')}</div><button class="btn small" data-pdf="target">Zur Fundstelle</button><button class="btn small" data-pdf="next-target" title="Nächste Fundstelle dieser Angabe">Weitere Fundstelle</button>${this.onOpenJson?'<button class="btn small pdf-detail-json" data-pdf="json" title="Diesen Datensatz im JSON ansehen">JSON ansehen</button>':''}</div>
    <div class="pdf-viewport"><div class="pdf-scroll" tabindex="0" aria-label="PDF-Seiten"><div class="pdf-pages"><div class="empty">PDF wird geladen …</div></div></div><div class="pdf-target-overlay" aria-label="Weitere Fundstellen der ausgewählten Angabe"></div></div>
    <div class="pdf-foot">Nicht markierte Bereiche sind noch keiner Maßnahme zugeordnet. Eine Markierung kann mehrere Zuordnungen haben; Anklicken zeigt sie. Farben beschreiben dokumentierte Beziehungen.</div>
   </section>`;
  this.scroll=this.host.querySelector('.pdf-scroll');this.panel=this.host.querySelector('.pdf-panel');this.targetOverlay=this.host.querySelector('.pdf-target-overlay');
  this.host.onclick=e=>{
   const b=e.target.closest('[data-pdf]');if(b){const a=b.dataset.pdf;
    if(a==='close'){if(this.options.onClose)this.options.onClose();else this.close();}
    if(a==='wide')this.toggleWide();if(a==='zoom-in')this.changeZoom(Math.min(2.5,this.zoom+.2));if(a==='zoom-out')this.changeZoom(Math.max(.5,this.zoom-.2));if(a==='fit')this.changeZoom(1);
    if(a==='atlas')void this.showAtlas();
    if(a==='guide-jump'){const target=this.selectedTargetRegions()[Number(b.dataset.targetIndex)];if(target){this.targetNavigation++;const index=this.selectedIds.indexOf(target.annotation.id);if(index>=0)this.targetIndex=index;this.goAnnotation(target.annotation,target.boxes[0]);}}
    if(a==='target'){this.targetNavigation++;this.gotoSelected();}if(a==='next-target')this.nextTarget();if(a==='json')this.onOpenJson?.(this.detail);
   }
   const box=e.target.closest('[data-annotations]');if(box)this.showAnnotation(box.dataset.annotations.split(' '));
   const open=e.target.closest('[data-open-measure]');if(open)this.navigateOwner(this.popoverOwners?.[Number(open.dataset.ownerIndex)]||{measure_id:open.dataset.openMeasure,annotationIds:[]});
   const json=e.target.closest('[data-open-json-owner]');if(json){const owner=this.popoverOwners?.[Number(json.dataset.openJsonOwner)];if(owner)this.openOwnerJson(owner);}
   if(e.target.closest('.close-pop'))this.host.querySelector('.pdf-popover')?.remove();
  };
  this.host.onchange=e=>{if(e.target.matches('[data-category]')){const c=e.target.dataset.category;e.target.checked?this.enabled.add(c):this.enabled.delete(c);this.applyVisibility();}if(e.target.id==='pdf-page-input'){this.targetNavigation++;this.goPage(Number(e.target.value));}if(e.target.id==='pdf-document'){this.targetNavigation++;this.loadDocument(e.target.value,1,true);}};
  let scrollRaf=null;this.scroll.onscroll=()=>{if(scrollRaf)return;scrollRaf=requestAnimationFrame(()=>{scrollRaf=null;this.updateCurrentPage();this.scheduleGuideUpdate();});};
  this.setupPaneResize();
  this.host.querySelector('[data-pdf="close"]').focus({preventScroll:true});
 }
 async pdf(id){if(this.pdfCache.has(id))return this.pdfCache.get(id);const doc=this.data.byDoc.get(id);const promise=getDocument({url:pdfResourceURL(doc,document.baseURI).href,cMapUrl:new URL('vendor/pdfjs/cmaps/',document.baseURI).href,cMapPacked:true,useSystemFonts:true,wasmUrl:new URL('vendor/pdfjs/wasm/',document.baseURI).href,isEvalSupported:false,enableXfa:false}).promise;this.pdfCache.set(id,promise);try{return await promise;}catch(error){this.pdfCache.delete(id);throw error;}}
 async loadDocument(id,page=1,jump=false){
  const request=this.targetNavigation;
  let loaded=Boolean(this.pdfDocument&&this.documentId===id);
  if(!loaded){
   this.closeAtlas();
   if(this.loadingDocument?.id!==id||this.loadingDocument.generation!==this.generation){
    const gen=++this.generation;this.cancelRenders();this.cancelPulses();this.observer?.disconnect();this.pdfDocument=null;this.highlightGroups=[];this.pageHighlights=new Map();this.pageHolders=null;this.clearTargetGuides();this.host.querySelector('.pdf-popover')?.remove();
    this.host.querySelector('.pdf-pages').innerHTML='<div class="empty">PDF wird geladen …</div>';
    const d=this.data.byDoc.get(id);this.documentId=id;this.pageNo=Math.max(1,Math.min(d.page_count,page));
    this.host.querySelector('#pdf-heading').textContent=d.title;this.host.querySelector('#pdf-original').href=((d.representation||d.pdf_files)?pdfResourceURL(d,document.baseURI).href:d.url)+'#page='+this.pageNo;this.host.querySelector('#pdf-original').textContent=pdfRepresentationLabel(d);
    const note=this.host.querySelector('.pdf-representation-note');if(note){note.textContent=pdfRepresentationNote(d);note.hidden=!pdfRepresentationNote(d);}
    this.host.querySelector('#pdf-page-count').textContent=d.page_count;this.host.querySelector('#pdf-page-input').max=d.page_count;
    this.docAnnotations=this.highlightIndex.document(id);this.prepareHighlightDocument();
    const loading={id,generation:gen,promise:null};this.loadingDocument=loading;
    loading.promise=(async()=>{
     try{const pdf=await this.pdf(id);if(gen!==this.generation||!this.opened)return false;this.pdfDocument=pdf;this.buildPages();return true;}
     catch(error){if(gen===this.generation&&this.opened)this.host.querySelector('.pdf-pages').innerHTML=`<div class="error-banner"><h2>PDF konnte nicht geladen werden</h2><p>${h(error.message)}</p><p>Prüfe, ob die verknüpfte Originaldatei im vollständigen Projekt vorhanden ist. Öffne das Projekt über START.bat oder start.py.</p><button class="btn" data-pdf="close">Schließen</button></div>`;return false;}
     finally{if(this.loadingDocument===loading)this.loadingDocument=null;}
    })();
   }
   loaded=await this.loadingDocument.promise;
  }
  if(!loaded||!this.opened||this.documentId!==id)return false;
  if(request===this.targetNavigation&&jump){if(this.selectedIds.some(k=>this.data.annotationById.get(k)?.doc===id))this.gotoSelected();else this.goPage(page);}
  return true;
 }
 buildPages(){
  this.cancelRenders();this.cancelPulses();this.observer?.disconnect();const d=this.data.byDoc.get(this.documentId);const style=getComputedStyle(this.scroll),available=Math.max(120,this.scroll.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight));this.lastRenderWidth=this.scroll.clientWidth;this.renders=new Map();this.renderedPages=new Set();this.nearPages=new Set();this.pageHighlights=new Map();this.highlightGroups=[];this.canvasUse=new Map();
  this.host.querySelector('.pdf-pages').innerHTML=d.pages.map(p=>{const scale=Math.min(1.8,available/p.width)*this.zoom;return `<div class="pdf-page" id="pdf-page-${p.number}" data-page="${p.number}" data-scale="${scale}" style="width:${p.width*scale}px;height:${p.height*scale}px"><span class="page-placeholder">Seite ${p.number}</span><span class="page-number">${p.number}</span></div>`;}).join('');
  this.pageHolders=new Map([...this.host.querySelectorAll('.pdf-page')].map(holder=>[Number(holder.dataset.page),holder]));
  // Position before observing: opening page 47 must not first decorate/render
  // page 1 because its placeholder briefly occupied the visible viewport.
  const initial=this.pageHolder(this.pageNo);if(initial)this.scroll.scrollTop=initial.offsetTop-18;
  const gen=this.generation;
  this.observer=new IntersectionObserver(entries=>{
   if(gen!==this.generation||!this.opened)return;
   for(const entry of entries){const no=Number(entry.target.dataset.page);if(entry.isIntersecting)this.nearPages.add(no);else this.nearPages.delete(no);}
   for(const no of [...this.pageHighlights.keys()])if(!this.nearPages.has(no)&&no!==this.pageNo)this.removePageHighlights(no);
   for(const no of this.nearPages){this.ensurePageHighlights(no);void this.renderPage(no);}
   this.trimCanvasCache();
  }, {root:this.scroll,rootMargin:'700px 0px'});
  for(const holder of this.pageHolders.values())this.observer.observe(holder);
  this.host.querySelector('#pdf-zoom').textContent=Math.round(this.zoom*100)+' %';this.scheduleGuideUpdate();
 }
 pageHolder(no){return this.pageHolders?.get(no)||this.host.querySelector('#pdf-page-'+no);}
 cancelRenders(){if(this.pageRequests)for(const request of this.pageRequests.values())request.cancelled=true;if(this.renders)for(const r of this.renders.values())try{r.cancel();}catch{}this.renders=new Map();this.pageRequests=new Map();}
 async renderPage(no){
  if(!this.pdfDocument||!this.opened)return;const holder=this.pageHolder(no);if(!holder)return;
  this.ensurePageHighlights(no);if(this.canvasUse){this.canvasUse.delete(no);this.canvasUse.set(no,true);}
  if(this.renderedPages.has(no))return;if(this.pageRequests.has(no))return this.pageRequests.get(no).promise;
  const gen=this.generation,pdf=this.pdfDocument,request={generation:gen,holder,cancelled:false,promise:null};this.pageRequests.set(no,request);
  const current=()=>!request.cancelled&&gen===this.generation&&this.opened&&holder.isConnected&&this.pageRequests.get(no)===request&&this.pdfDocument===pdf;
  request.promise=(async()=>{
   let canvas=null;
   try{
    const page=await pdf.getPage(no);if(!current())return;
    const scale=Number(holder.dataset.scale),viewport=page.getViewport({scale}),ratio=Math.min(window.devicePixelRatio||1,2);
    canvas=document.createElement('canvas');canvas.width=Math.ceil(viewport.width*ratio);canvas.height=Math.ceil(viewport.height*ratio);canvas.setAttribute('aria-label',`Original-PDF, Seite ${no}`);canvas.setAttribute('role','img');holder.prepend(canvas);
    const task=page.render({canvasContext:canvas.getContext('2d',{alpha:false}),viewport,transform:ratio!==1?[ratio,0,0,ratio,0,0]:null,background:'#fff'});this.renders.set(no,task);await task.promise;
    if(current()){holder.classList.add('rendered');this.renderedPages.add(no);this.renders.delete(no);this.trimCanvasCache();}
   }catch(error){
    if(!current()||error.name==='RenderingCancelledException')return;
    canvas?.remove();this.renderedPages.delete(no);this.renders.delete(no);const placeholder=holder.querySelector('.page-placeholder');if(placeholder)placeholder.textContent='Seite konnte nicht gerendert werden.';console.error('PDF page render',no,error);
   }finally{if(this.pageRequests.get(no)===request)this.pageRequests.delete(no);}
  })();
  return request.promise;
 }
 trimCanvasCache(){
  if(!this.canvasUse||this.renderedPages.size<=8)return;
  for(const no of this.canvasUse.keys()){
   if(this.renderedPages.size<=8)break;if(this.nearPages?.has(no)||no===this.pageNo||this.pageRequests.has(no))continue;
   const holder=this.pageHolder(no);holder?.querySelector('canvas')?.remove();holder?.classList.remove('rendered');this.renderedPages.delete(no);this.canvasUse.delete(no);
  }
 }
 selectedSet(){if(this.selectedSetSource!==this.selectedIds){this.selectedSetSource=this.selectedIds;this.selectedIdSet=new Set(this.selectedIds);}return this.selectedIdSet;}
 category(a){if(this.selectedSet().has(a.id))return 'selected';if(this.categoryContextId!==this.measureId){this.categoryContextId=this.measureId;this.categoryContext=this.highlightIndex.context(this.measureId);}return this.categoryContext?.category(a)||'other';}
 prepareHighlightDocument(){
  if(this.indexedDocAnnotations===this.docAnnotations)return;
  for(const no of this.pageHighlights.keys())this.removePageHighlights(no);
  this.indexedDocAnnotations=this.docAnnotations;this.pageAnnotations=new Map();this.localPageGroups=new Map();
  for(const annotation of this.docAnnotations||[]){if(annotation.historical_only)continue;if(!this.pageAnnotations.has(annotation.page))this.pageAnnotations.set(annotation.page,[]);this.pageAnnotations.get(annotation.page).push(annotation);}
 }
 pageGeometry(no){
  this.prepareHighlightDocument();
  if(this.docAnnotations===this.highlightIndex.document(this.documentId))return this.highlightIndex.pageGroups(this.documentId,no);
  if(!this.localPageGroups.has(no))this.localPageGroups.set(no,groupPageAnnotations(this.pageAnnotations.get(no)||[],this.data));
  return this.localPageGroups.get(no);
 }
 ensurePageHighlights(no){
  if(!this.docAnnotations)return;this.prepareHighlightDocument();if(this.pageHighlights.has(no))return;
  const holder=this.pageHolder(no),page=this.data.byDoc.get(this.documentId)?.pages[no-1];if(!holder||!page)return;
  const groups=this.pageGeometry(no).map(geometry=>{
   const [x0,y0,x1,y1]=geometry.box,button=document.createElement('button');
   const group={...geometry,members:geometry.annotations.map(annotation=>({annotation,category:this.category(annotation)})),button};
   button.dataset.annotations=geometry.annotationIds;
   button.style.cssText=`left:${100*x0/page.width}%;top:${100*y0/page.height}%;width:${100*(x1-x0)/page.width}%;height:${100*(y1-y0)/page.height}%`;
   holder.append(button);return group;
  });
  this.pageHighlights.set(no,groups);this.highlightGroups.push(...groups);this.applyVisibility(groups);
  for(const group of groups)this.pulseGroup(group);
 }
 removePageHighlights(no){
  const groups=this.pageHighlights.get(no);if(!groups)return;
  for(const group of groups){this.activePulses.get(group.button)?.cancel?.();this.activePulses.delete(group.button);group.button.remove();}
  this.pageHighlights.delete(no);this.highlightGroups=this.highlightGroups.filter(group=>group.page!==no);
 }
 refreshHighlights(){
  this.prepareHighlightDocument();
  // Only materialised pages need category updates. The immutable geometry index
  // and existing buttons survive selection/context changes.
  for(const group of this.highlightGroups)for(const member of group.members)member.category=this.category(member.annotation);
  const pages=this.nearPages?[...this.nearPages]:[...this.host.querySelectorAll('.pdf-page')].map(holder=>Number(holder.dataset.page));
  for(const no of pages)this.ensurePageHighlights(no);
  this.applyVisibility();this.scheduleGuideUpdate();
 }
 applyVisibility(groups=this.highlightGroups){
  if(!this.enabled.has('selected')&&this.pulseIds)this.cancelPulses();
  for(const group of groups||[]){
   let primary=null,active=null;
   for(const member of group.members){if(!primary||priority[member.category]<priority[primary.category])primary=member;if(this.enabled.has(member.category)&&(!active||priority[member.category]<priority[active.category]))active=member;}
   primary=active||primary;if(!primary)continue;
   const button=group.button,className='pdf-box '+primary.category;
   if(button.className!==className)button.className=className;
   if(button.dataset.annotation!==primary.annotation.id)button.dataset.annotation=primary.annotation.id;
   if(button.dataset.color!==primary.category)button.dataset.color=primary.category;
   if(button.hidden===Boolean(active))button.hidden=!active;
   const title=`${labels[primary.category]} · ${group.names}${group.members.length>1?' · '+group.members.length+' zugeordnete Angaben':''}\n${String(primary.annotation.quote||'').slice(0,180)}`;
   if(button.title!==title){button.title=title;button.setAttribute('aria-label',title);}
  }
  this.scheduleGuideUpdate();
 }


 // The highlights already have precise PDF coordinates. These indicators
 // intentionally do not rely on mounted page overlays or rendered canvases.
 selectedTargetRegions(){
  if(this.guideSelection===this.selectedIds&&this.guideDocument===this.documentId)return this.targetRegions;
  this.guideSelection=this.selectedIds;this.guideDocument=this.documentId;
  const byGeometry=new Map(),regions=[];
  for(const id of this.selectedIds){
   const a=this.data.annotationById.get(id);
   if(!a||a.doc!==this.documentId||a.historical_only||!a.boxes?.length)continue;
   const boxes=a.boxes.filter(b=>Array.isArray(b)&&b.length===4&&b.every(Number.isFinite)&&b[2]>b[0]&&b[3]>b[1]);
   if(!boxes.length)continue;
   // Exact duplicates denote the same *physical* highlight, not two arrows.
   const key=a.page+'|'+boxes.map(b=>b.join(',')).join(';');
   const existing=byGeometry.get(key);
   if(existing){existing.ids.push(a.id);continue;}
   const target={annotation:a,ids:[a.id],boxes,page:a.page,index:regions.length};
   byGeometry.set(key,target);regions.push(target);
  }
  this.targetRegions=regions;return regions;
 }
 layoutTargetGuides(){
  if(!this.opened||!this.pdfDocument||!this.enabled.has('selected')||!this.pageHolders||!this.scroll)return [];
  const width=this.scroll.clientWidth,height=this.scroll.clientHeight;
  if(width<65||height<65)return [];
  const edge=21,sourceCount=this.selectedTargetRegions().length,onscreen=[],offscreen=[];
  const scrollX=this.scroll.scrollLeft||0,scrollY=this.scroll.scrollTop||0;
  for(const target of this.targetRegions){
   const holder=this.pageHolder(target.page),page=this.data.byDoc.get(this.documentId)?.pages[target.page-1];
   if(!holder||!page)continue;
   const scaleX=holder.clientWidth/page.width,scaleY=holder.clientHeight/page.height;
   const rects=target.boxes.map(b=>({
    left:(holder.offsetLeft||0)+b[0]*scaleX-scrollX,top:holder.offsetTop+b[1]*scaleY-scrollY,
    right:(holder.offsetLeft||0)+b[2]*scaleX-scrollX,bottom:holder.offsetTop+b[3]*scaleY-scrollY
   }));
   const visible=rects.find(r=>r.right>0&&r.left<width&&r.bottom>0&&r.top<height);
   if(visible){
    // A label appears as soon as any part of the source text enters view.
    const x=Math.max(5,Math.min(width-145,visible.left));
    const above=visible.top>=29;
    const y=Math.max(5,Math.min(height-27,above?visible.top-25:visible.bottom+4));
    onscreen.push({kind:'label',x,y,targetIndices:[target.index],ids:[...target.ids],page:target.page,order:target.index+1});
    continue;
   }
   const dx=r=>Math.max(0,r.left-width,-r.right),dy=r=>Math.max(0,r.top-height,-r.bottom);
   const rect=rects.reduce((best,r)=>dx(r)**2+dy(r)**2<dx(best)**2+dy(best)**2?r:best);
   const x=(rect.left+rect.right)/2,y=(rect.top+rect.bottom)/2;
   const rx=x-width/2,ry=y-height/2,halfX=Math.max(1,width/2-edge),halfY=Math.max(1,height/2-edge);
   const factor=Math.min(halfX/(Math.abs(rx)||1e-9),halfY/(Math.abs(ry)||1e-9));
   const projectedX=Math.max(edge,Math.min(width-edge,width/2+rx*factor));
   const projectedY=Math.max(edge,Math.min(height-edge,height/2+ry*factor));
   const horizontal=Math.abs(rx)/halfX>=Math.abs(ry)/halfY;
   offscreen.push({kind:'edge',x:projectedX,y:projectedY,side:horizontal?(rx<0?'left':'right'):(ry<0?'top':'bottom'),angle:Math.atan2(ry,rx)+Math.PI/2,distance:dx(rect)**2+dy(rect)**2,targetIndices:[target.index],ids:[...target.ids],page:target.page,order:target.index+1});
  }
  // Nearby arrows represent one small clickable stack, avoiding dozens of
  // overlapping controls when many sources lie above or below the current page.
  offscreen.sort((a,b)=>a.distance-b.distance);
  const edges=[];
  for(const guide of offscreen){
   const match=edges.find(g=>g.side===guide.side&&Math.hypot(g.x-guide.x,g.y-guide.y)<39);
   if(match){match.targetIndices.push(...guide.targetIndices);match.ids.push(...guide.ids);}
   else edges.push(guide);
  }
  // The same principle keeps adjacent line references from hiding the PDF.
  const labels=[];
  for(const guide of onscreen){
   const match=labels.find(g=>g.page===guide.page&&Math.abs(g.x-guide.x)<145&&Math.abs(g.y-guide.y)<28);
   if(match){match.targetIndices.push(...guide.targetIndices);match.ids.push(...guide.ids);}
   else labels.push(guide);
  }
  return [...edges,...labels].map(guide=>({...guide,total:sourceCount}));
 }
 scheduleGuideUpdate(){
  if(this.guideRaf!=null||!this.targetOverlay)return;
  this.guideRaf=requestAnimationFrame(()=>{this.guideRaf=null;this.updateTargetGuides();});
 }
 clearTargetGuides(){
  if(this.guideRaf!=null&&typeof cancelAnimationFrame==='function')cancelAnimationFrame(this.guideRaf);
  this.guideRaf=null;
  for(const button of this.guideNodes?.values()||[])button.remove();
  this.guideNodes?.clear();
 }
 updateTargetGuides(){
  const layer=this.targetOverlay;if(!layer)return;
  const guides=this.layoutTargetGuides(),used=new Set();
  for(const guide of guides){
   const key=guide.kind+':'+guide.targetIndices.join(','),count=guide.targetIndices.length;
   used.add(key);
   let button=this.guideNodes.get(key);
   if(!button){button=document.createElement('button');button.type='button';this.guideNodes.set(key,button);layer.append(button);}
   const isEdge=guide.kind==='edge',className='pdf-target-guide '+(isEdge?'pdf-target-guide-edge':'pdf-target-guide-label');
   if(button.className!==className)button.className=className;
   const name=count===1?`Fundstelle ${guide.order} von ${guide.total}`:`${count} Fundstellen`;
   const pages=[...new Set(guide.targetIndices.map(i=>this.targetRegions[i]?.page).filter(Boolean))];
   const pageLabel=pages.length===1?'Seite '+pages[0]:'Seiten '+pages.join(', ');
   const quote=count===1?String(this.targetRegions[guide.targetIndices[0]]?.annotation.quote||'').trim().slice(0,160):'';
   const desc=isEdge?`${name}, ${pageLabel}, außerhalb des Sichtbereichs. Zur ${count>1?'nächstgelegenen ':''}Fundstelle springen.`:`${name}, ${pageLabel}. Fundstellendetails öffnen.`;
   const fullTitle=quote?desc+'\n'+quote:desc;
   if(button.title!==fullTitle){button.title=fullTitle;button.setAttribute('aria-label',fullTitle);}
   const action=isEdge?'guide-jump':'guide-info';
   if(button.dataset.pdf!==action)button.dataset.pdf=action;
   if(button.dataset.targetIndex!==String(guide.targetIndices[0]))button.dataset.targetIndex=String(guide.targetIndices[0]);
   if(!isEdge&&button.dataset.annotations!==guide.ids.join(' '))button.dataset.annotations=guide.ids.join(' ');
   if(isEdge)delete button.dataset.annotations;
   const markup=isEdge?`<svg viewBox="0 0 24 24" aria-hidden="true" class="pdf-target-arrow"><path d="M12 20V4m-6 6 6-6 6 6"/></svg>${count>1?`<span class="pdf-target-count">${count}</span>`:''}`:`<span class="pdf-target-label-dot" aria-hidden="true"></span>${count===1?`Fundstelle ${guide.order}`:`${count} Fundstellen`} <span class="pdf-target-label-page">S. ${guide.page}</span>`;
   if(button.dataset.markup!==markup){button.innerHTML=markup;button.dataset.markup=markup;}
   button.style.left=guide.x+'px';button.style.top=guide.y+'px';
   if(isEdge)button.style.setProperty('--pdf-target-angle',guide.angle+'rad');
  }
  for(const [key,button] of this.guideNodes)if(!used.has(key)){button.remove();this.guideNodes.delete(key);}
 }

 goPage(no){const d=this.data.byDoc.get(this.documentId);this.pageNo=Math.max(1,Math.min(d.page_count,Number.isFinite(no)?Math.round(no):1));const holder=this.pageHolder(this.pageNo);if(holder){this.scroll.scrollTop=holder.offsetTop-18;this.ensurePageHighlights(this.pageNo);this.renderPage(this.pageNo);}this.updatePageControl();this.scheduleGuideUpdate();}
 gotoSelected(){const a=this.selectedIds.map(id=>this.data.annotationById.get(id)).find(a=>a.doc===this.documentId);if(!a)return;this.goAnnotation(a);}
 goAnnotation(a,box=a?.boxes?.[0]){
  if(!this.opened||a?.doc!==this.documentId||!box)return;const holder=this.pageHolder(a.page);if(!holder)return;
  const p=this.data.byDoc.get(a.doc).pages[a.page-1];if(!p)return;this.pageNo=a.page;
  // Move in both axes. At high zoom a vertical jump alone can leave the
  // selected text beyond the left/right edge of the PDF viewport.
  const left=(holder.offsetLeft||0)+Math.min(box[0],box[2])/p.width*holder.clientWidth;
  const right=(holder.offsetLeft||0)+Math.max(box[0],box[2])/p.width*holder.clientWidth;
  const inset=Math.min(40,this.scroll.clientWidth*.12),start=this.scroll.scrollLeft||0;
  if(left<start+inset||right>start+this.scroll.clientWidth-inset)
   this.scroll.scrollLeft=Math.max(0,(left+right)/2-this.scroll.clientWidth/2);
  this.scroll.scrollTop=holder.offsetTop+(Math.min(box[1],box[3])/p.height)*holder.clientHeight-Math.min(110,this.scroll.clientHeight*.22);
  this.ensurePageHighlights(a.page);this.renderPage(a.page);this.updatePageControl();this.pulseSelection(a);this.scheduleGuideUpdate();
 }
 cancelPulses(){for(const animation of this.activePulses.values())animation?.cancel?.();this.activePulses.clear();this.pulseIds=null;this.pulseUntil=0;}
 pulseSelection(annotation){
  this.cancelPulses();if(!this.enabled.has('selected')||window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  this.pulseIds=this.selectedSet().has(annotation.id)?new Set(this.selectedIds):new Set([annotation.id]);this.pulseUntil=Date.now()+1300;
  // A logical source can have a repeated prefix, many text lines and several
  // physical references. Every currently visible rectangle pulses together;
  // lazily mounted pieces share the same expiry instead of restarting it.
  for(const group of this.highlightGroups)this.pulseGroup(group);
 }
 pulseGroup(group){
  const remaining=(this.pulseUntil||0)-Date.now(),button=group.button;
  if(remaining<=0||button.hidden||!this.enabled.has('selected')||!this.pulseIds||!group.members.some(member=>this.pulseIds.has(member.annotation.id)))return;
  this.activePulses.get(button)?.cancel?.();
  const animation=button.animate?.([{outline:`${4*Math.min(1,remaining/1300)}px solid #dc8c00`},{outline:'0px solid transparent'}],{duration:remaining});
  if(animation){this.activePulses.set(button,animation);animation.onfinish=()=>{if(this.activePulses.get(button)===animation)this.activePulses.delete(button);};}
 }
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
  return {page:Number(current.dataset.page),fraction:(y-current.offsetTop)/Math.max(1,current.clientHeight),inset,xFraction:(this.scroll.scrollLeft+this.scroll.clientWidth/2-(current.offsetLeft||0))/Math.max(1,current.clientWidth)};
 }
 restoreView(anchor){
  if(!anchor)return;const holder=this.pageHolder(anchor.page);if(!holder)return;
  this.pageNo=anchor.page;this.scroll.scrollTop=holder.offsetTop+anchor.fraction*holder.clientHeight-anchor.inset;if(Number.isFinite(anchor.xFraction))this.scroll.scrollLeft=Math.max(0,(holder.offsetLeft||0)+anchor.xFraction*holder.clientWidth-this.scroll.clientWidth/2);this.renderPage(anchor.page);this.updatePageControl();this.scheduleGuideUpdate();
 }
 updateCurrentPage(){if(!this.opened)return;const anchor=this.captureView();if(anchor){this.pageNo=anchor.page;this.updatePageControl();}}

 updatePageControl(){const input=this.host.querySelector('#pdf-page-input');if(input&&document.activeElement!==input)input.value=this.pageNo;const a=this.host.querySelector('#pdf-original');if(a){const doc=this.data.byDoc.get(this.documentId);a.href=((doc.representation||doc.pdf_files)?pdfResourceURL(doc,document.baseURI).href:doc.url)+'#page='+this.pageNo;}}
 changeZoom(z){if(z===this.zoom)return;this.zoom=z;if(!this.pdfDocument)return;clearTimeout(this.resizeTimer);const anchor=this.captureView();this.generation++;this.buildPages();if(anchor)this.restoreView(anchor);else this.goPage(this.pageNo);}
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
   ${annotations.length>1?`<p class="inline-note">${annotations.length} Angaben gehören zu diesem Bereich. Alle zugehörigen Belege und Detailzuordnungen sind hier erreichbar.</p>`:''}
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
  this.resizeObserver=new ResizeObserver(()=>{this.scheduleGuideUpdate();if(!this.embedded)this.setPaneFraction(this.paneFraction);if(this.opened&&this.pdfDocument&&this.scroll.clientWidth>0&&Math.abs(this.scroll.clientWidth-(this.lastRenderWidth||0))>2)this.scheduleReflow();});this.resizeObserver.observe(this.scroll);if(!this.embedded)this.setPaneFraction(this.paneFraction);
 }
 setMeasureContext(id){
  if(!this.opened||this.measureId===id)return;this.targetNavigation++;this.cancelPulses();this.measureId=id;this.selectedIds=[];this.targetIndex=0;this.label='';
  const measure=this.data.byId.get(id),label=this.host.querySelector('.pdf-head small'),selected=this.host.querySelector('.pdf-selected');
  if(label)label.textContent=measure?`${measure.code||''} · ${measure.title}`:'';if(selected)selected.hidden=true;
  this.host.querySelector('.pdf-popover')?.remove();this.refreshHighlights();
  this.atlas?.setSelection?.(id,[]);
 }
 scheduleReflow(){clearTimeout(this.resizeTimer);this.resizeTimer=setTimeout(()=>{if(!this.opened||!this.pdfDocument||(this.embedded&&this.scroll.clientWidth===0)||this.lastRenderWidth!=null&&Math.abs(this.scroll.clientWidth-this.lastRenderWidth)<=2)return;const anchor=this.captureView();this.generation++;this.buildPages();if(anchor)this.restoreView(anchor);else this.goPage(this.pageNo);},100);}

 close(){const dashboard=document.getElementById('app'),scrollTop=this.wide?this.dashboardScroll||0:dashboard.scrollTop;this.closeAtlas();this.opened=false;this.targetNavigation++;this.generation++;this.observer?.disconnect();this.resizeObserver?.disconnect();clearTimeout(this.resizeTimer);this.cancelRenders();this.cancelPulses();this.clearTargetGuides();this.targetOverlay=null;this.loadingDocument=null;this.pdfDocument=null;this.highlightGroups=[];this.pageHighlights=new Map();this.pageHolders=null;this.nearPages=null;this.host.innerHTML='';if(!this.embedded){document.body.classList.remove('source-open','source-wide','resizing-panes');window.scrollTo(0,scrollTop);this.returnFocus?.focus?.({preventScroll:true});}}

}
