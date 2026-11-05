import { SourceViewer } from './pdf-viewer.js';
import { JsonViewer } from './json-viewer.js';

const ICONS={close:'<path d="m6 6 12 12M6 18 18 6"/>',expand:'<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',pdf:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6"/>',json:'<path d="M8 3H6v7l-3 2 3 2v7h2m8-18h2v7l3 2-3 2v7h-2"/>'};
const icon=name=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;

/** Owns the dashboard/source divider and the PDF/JSON divider independently. */
export class SourceWorkspace {
 constructor(catalogue,onNavigate,options={}){
  this.data=catalogue;this.options=options;this.onNavigate=onNavigate;this.host=options.host||document.getElementById('source-host');
  this.opened=false;this.measureId=null;this.pdfVisible=true;this.jsonVisible=false;this.paneFraction=.5;this.splitFraction=.58;this.wide=false;
  this.renderShell();
  this.pdf=new SourceViewer(catalogue,(id,target)=>{if(this.wide)this.toggleWide();this.measureId=id;this.onNavigate?.(id,target);},{host:this.pdfSlot,embedded:true,onClose:()=>this.setVisible('pdf',false),onOpenJson:target=>this.openJsonTarget(target),resolveTargets:options.resolveTargets});
  this.json=new JsonViewer(this.jsonSlot,{canonicalFiles:options.canonicalFiles||catalogue.canonicalFiles||[],onClose:()=>this.setVisible('json',false),onOpenPdf:detail=>this.open({measureId:detail.measureId,refs:detail.refs||[],label:detail.label||'',fieldId:detail.fieldId,detail})});
  this.keydown=e=>{if(e.key!=='Escape'||!this.opened)return;const pop=this.pdfSlot.querySelector('.pdf-popover');if(pop)pop.remove();else this.close();};
  document.addEventListener('keydown',this.keydown);this.updateLayout();
 }
 renderShell(){
  this.host.classList.add('source-workspace-host');
  this.host.innerHTML=`<div class="pdf-divider source-dashboard-divider" role="separator" aria-label="Breite von Dashboard und Quellen ändern" aria-orientation="vertical" aria-valuemin="25" aria-valuemax="75" aria-valuenow="50" tabindex="0" title="Ziehen oder Pfeiltasten: Breite ändern · Doppelklick: gleiche Breite"></div>
   <section class="source-workspace" aria-label="Quellenbereich"><header class="source-workspace-bar"><strong>Quellen</strong><div class="source-view-toggles" aria-label="Quellenansichten"><button class="source-view-toggle" data-source-ui="pdf" aria-controls="source-pdf-slot" aria-pressed="true" title="PDF ausblenden">${icon('pdf')}<span>PDF</span></button><button class="source-view-toggle" data-source-ui="json" aria-controls="source-json-slot" aria-pressed="false" title="JSON einblenden">${icon('json')}<span>JSON</span></button></div><span class="spacer"></span><button class="btn icon-only source-wide-toggle" data-source-ui="wide" aria-label="Quellenbereich maximieren" aria-pressed="false" title="Quellenbereich maximieren">${icon('expand')}</button><button class="btn icon-only" data-source-ui="close" aria-label="Quellenbereich schließen" title="Quellenbereich schließen (Escape)">${icon('close')}</button></header>
   <div class="source-stages" data-layout="pdf"><div id="source-pdf-slot" class="source-stage source-pdf-stage"></div><div class="source-splitter" role="separator" aria-label="Höhe von PDF und JSON ändern" aria-orientation="horizontal" aria-valuemin="20" aria-valuemax="80" aria-valuenow="58" tabindex="0" title="Ziehen oder Pfeil hoch/runter: Höhe ändern · Doppelklick: gleiche Höhe"></div><div id="source-json-slot" class="source-stage source-json-stage" hidden></div><div class="source-empty-all" hidden><strong>Beide Ansichten sind ausgeblendet</strong><p>PDF und JSON lassen sich oben unabhängig wieder einblenden. Die ausgewählten Quellen bleiben erhalten.</p><div><button class="btn small" data-source-ui="pdf">PDF einblenden</button><button class="btn small" data-source-ui="json">JSON einblenden</button></div></div></div></section>`;
  this.pdfSlot=this.host.querySelector('#source-pdf-slot');this.jsonSlot=this.host.querySelector('#source-json-slot');this.stages=this.host.querySelector('.source-stages');this.splitter=this.host.querySelector('.source-splitter');
  this.showPlaceholder('pdf');this.showPlaceholder('json');
  this.host.onclick=e=>{const action=e.target.closest('[data-source-ui]')?.dataset.sourceUi;if(action==='pdf'||action==='json')this.setVisible(action,!this[action+'Visible']);if(action==='wide')this.toggleWide();if(action==='close')this.close();};
  this.setupDividers();
 }
 showPlaceholder(kind){
  const slot=kind==='pdf'?this.pdfSlot:this.jsonSlot;
  slot.innerHTML=kind==='pdf'?'<div class="source-pane-empty"><strong>PDF-Quelle</strong><p>Wähle eine belegte Angabe im Dashboard oder öffne eine Original-PDF.</p></div>':'<div class="source-pane-empty"><strong>JSON-Datensatz</strong><p>Öffne den JSON-Button einer Angabe, um deren tatsächliche Quelldatei und den ausgewählten Datensatz zu sehen.</p></div>';
 }
 ensureOpen(){
  if(this.opened)return;
  this.returnFocus=document.activeElement;const scrollTop=window.scrollY;this.opened=true;
  document.body.classList.add('source-open');document.body.classList.remove('source-wide');this.wide=false;this.updateWideButton();this.setPaneFraction(this.paneFraction);
  document.getElementById('app').scrollTop=scrollTop;
 }
 resolveDetail(target){
  if(target?.file&&typeof target.pointer==='string')return target;
  return this.options.resolveJson?.(target)||null;
 }
 async open(args={}){
  this.ensureOpen();this.measureId=args.measureId??null;
  const detail=this.resolveDetail(args.detail||{measureId:this.measureId,fieldId:args.fieldId,annotationIds:args.refs||[],label:args.label||''});
  this.lastPdfArgs={...args,...(detail?{detail}:{})};this.pdfVisible=true;this.updateLayout();
  const tasks=[this.pdf.open(this.lastPdfArgs)];
  if(this.jsonVisible&&detail)tasks.push(this.json.open(detail));
  await Promise.all(tasks);
 }
 async openJsonTarget(target){
  const detail=this.resolveDetail(target);
  if(detail)return this.openJson(detail);
  this.ensureOpen();this.jsonVisible=true;this.updateLayout();this.json.close();this.json.descriptor=null;this.showPlaceholder('json');
  this.jsonSlot.innerHTML='<div class="source-pane-empty"><strong>Kein JSON-Pfad zugeordnet</strong><p>Für diese Angabe ist noch kein kanonischer Dateipfad mit JSON Pointer hinterlegt.</p></div>';
  return false;
 }
 async openJson(descriptor){
  const wasOpen=this.opened;this.ensureOpen();
  if(!wasOpen)this.pdfVisible=false;
  this.jsonVisible=true;if(descriptor.measureId&&this.measureId!==descriptor.measureId)this.setMeasureContext(descriptor.measureId);
  this.updateLayout();return this.json.open(descriptor);
 }
 focusJsonField(descriptor){
  if(!this.opened||!this.jsonVisible)return false;
  return this.json.focusField(descriptor);
 }
 setVisible(kind,visible){
  if(!['pdf','json'].includes(kind))return;
  this.ensureOpen();this[kind+'Visible']=Boolean(visible);this.updateLayout();
  if(!visible)return;
  if(kind==='pdf'){
   if(this.pdf.opened){this.pdf.scheduleReflow();return;}
   const detail=this.json.descriptor;
   const args=detail?.refs?.length?{measureId:detail.measureId,refs:detail.refs,label:detail.label,fieldId:detail.fieldId,detail}:this.lastPdfArgs;
   if(args){this.lastPdfArgs=args;this.measureId=args.measureId??this.measureId;void this.pdf.open(args);}else this.showPlaceholder('pdf');
  }else{
   if(this.json.opened)return;
   const detail=this.json.descriptor||this.resolveDetail(this.lastPdfArgs?.detail||{measureId:this.measureId,fieldId:this.lastPdfArgs?.fieldId,annotationIds:this.lastPdfArgs?.refs||[],label:this.lastPdfArgs?.label||''});
   if(detail)void this.json.open(detail);else this.showPlaceholder('json');
  }
 }
 updateLayout(){
  const signature=String(this.pdfVisible)+'|'+String(this.jsonVisible);
  if(signature===this.layoutSignature)return;
  this.layoutSignature=signature;
  this.pdfSlot.hidden=!this.pdfVisible;this.jsonSlot.hidden=!this.jsonVisible;
  this.pdf?.setVisible?.(this.pdfVisible);
  this.splitter.hidden=!(this.pdfVisible&&this.jsonVisible);
  const layout=this.pdfVisible?(this.jsonVisible?'both':'pdf'):(this.jsonVisible?'json':'empty');this.stages.dataset.layout=layout;
  this.host.querySelector('.source-empty-all').hidden=layout!=='empty';
  for(const kind of ['pdf','json']){const b=this.host.querySelector('.source-view-toggle[data-source-ui="'+kind+'"]');b.setAttribute('aria-pressed',String(this[kind+'Visible']));b.title=kind.toUpperCase()+(this[kind+'Visible']?' ausblenden':' einblenden');b.setAttribute('aria-label',b.title);}
  this.setSplitFraction(this.splitFraction);
 }
 setMeasureContext(id){this.measureId=id;if(this.pdf.opened&&this.pdf.measureId!==id)this.pdf.setMeasureContext(id);}
 setPaneFraction(value){
  const width=window.innerWidth,min=Math.min(.5,Math.max(.25,340/width)),max=Math.max(.5,Math.min(.75,1-340/width));
  this.paneFraction=Math.max(min,Math.min(max,Number.isFinite(value)?value:.5));document.body.style.setProperty('--source-pane-size',`${this.paneFraction*100}%`);
  const divider=this.host.querySelector('.source-dashboard-divider');divider.setAttribute('aria-valuenow',String(Math.round(this.paneFraction*100)));divider.setAttribute('aria-valuemin',String(Math.round(min*100)));divider.setAttribute('aria-valuemax',String(Math.round(max*100)));
 }
 setSplitFraction(value){
  const height=this.stages.clientHeight||700,min=Math.min(.4,Math.max(.2,140/height)),max=Math.max(.6,Math.min(.8,1-130/height));
  this.splitFraction=Math.max(min,Math.min(max,Number.isFinite(value)?value:.5));
  this.stages.style.setProperty('--source-top-fr',`${this.splitFraction}fr`);this.stages.style.setProperty('--source-bottom-fr',`${1-this.splitFraction}fr`);
  this.splitter.setAttribute('aria-valuenow',String(Math.round(this.splitFraction*100)));this.splitter.setAttribute('aria-valuemin',String(Math.round(min*100)));this.splitter.setAttribute('aria-valuemax',String(Math.round(max*100)));
 }
 setupDividers(){
  const attach=(divider,axis,move,reset)=>{
   const bodyClass=axis==='x'?'resizing-panes':'resizing-source-rows';
   divider.onpointerdown=e=>{if(e.button!==0||(axis==='x'&&this.wide))return;e.preventDefault();divider.setPointerCapture(e.pointerId);divider.classList.add('dragging');document.body.classList.add(bodyClass);};
   divider.onpointermove=e=>{if(divider.hasPointerCapture(e.pointerId))move(e);};
   const stop=e=>{if(divider.hasPointerCapture(e.pointerId))divider.releasePointerCapture(e.pointerId);divider.classList.remove('dragging');document.body.classList.remove(bodyClass);};
   divider.onpointerup=stop;divider.onpointercancel=stop;divider.ondblclick=reset;
  };
  const vertical=this.host.querySelector('.source-dashboard-divider');
  attach(vertical,'x',e=>this.setPaneFraction((window.innerWidth-e.clientX)/window.innerWidth),()=>this.setPaneFraction(.5));
  vertical.onkeydown=e=>{if(!['ArrowLeft','ArrowRight','Home'].includes(e.key))return;e.preventDefault();this.setPaneFraction(e.key==='Home'?.5:this.paneFraction+(e.key==='ArrowLeft'?1:-1)*40/window.innerWidth);};
  attach(this.splitter,'y',e=>{const bounds=this.stages.getBoundingClientRect();this.setSplitFraction((e.clientY-bounds.top)/Math.max(1,bounds.height-this.splitter.offsetHeight));},()=>this.setSplitFraction(.5));
  this.splitter.onkeydown=e=>{if(!['ArrowUp','ArrowDown','Home'].includes(e.key))return;e.preventDefault();this.setSplitFraction(e.key==='Home'?.5:this.splitFraction+(e.key==='ArrowDown'?1:-1)*.04);};
  this.resizeObserver=new ResizeObserver(()=>{if(!this.opened)return;this.setPaneFraction(this.paneFraction);this.setSplitFraction(this.splitFraction);});this.resizeObserver.observe(this.stages);
 }
 updateWideButton(){const b=this.host.querySelector('[data-source-ui="wide"]');b.title=this.wide?'Dashboard und Quellen nebeneinander anzeigen':'Quellenbereich maximieren';b.setAttribute('aria-label',b.title);b.setAttribute('aria-pressed',String(this.wide));}
 toggleWide(){
  if(!this.opened)return;const dashboard=document.getElementById('app');if(!this.wide)this.dashboardScroll=dashboard.scrollTop;this.wide=!this.wide;document.body.classList.toggle('source-wide',this.wide);if(!this.wide)dashboard.scrollTop=this.dashboardScroll||0;
  this.updateWideButton();this.setPaneFraction(this.paneFraction);if(this.pdfVisible)this.pdf.scheduleReflow();
 }
 close(){
  if(!this.opened)return;const dashboard=document.getElementById('app'),scrollTop=this.wide?this.dashboardScroll||0:dashboard.scrollTop;
  this.opened=false;this.pdf.close();this.json.close();this.wide=false;this.showPlaceholder('pdf');this.showPlaceholder('json');
  document.body.classList.remove('source-open','source-wide','resizing-panes','resizing-source-rows');this.updateWideButton();window.scrollTo(0,scrollTop);this.returnFocus?.focus?.({preventScroll:true});
 }
}
