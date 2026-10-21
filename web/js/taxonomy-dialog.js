import {escapeHTML as h} from './model.js';
import {taxonomyIndex,layoutTaxonomy,zoomTransform,fitTransform,safeSourceURL} from './taxonomy-model.js';
import {taxonomyLabel,taxonomySearchText,taxonomyLanguageToggle,getTaxonomyLanguage,setTaxonomyLanguage} from './taxonomy-labels.js';
import {sameCodePeers} from './taxonomy-depth-model.js';
import {capriRelationsHTML,sourceEvidenceHTML,RELATION_GRAMMAR} from './taxonomy-atlas-details.js';
import {buildAtlas,occurrenceForDefinition,navigateAtlas,pathForOccurrence,layoutAtlasForest} from './taxonomy-atlas-model.js';
import {DEFAULT_MODEL_MIN_PIXELS,animalAssetPath,animalDisplayPreferences,saveAnimalDisplayPreference} from './animal-illustrations.js';
import {animalIllustrations} from './animal-display.js';
import {ILLUSTRATED_SCHEMES,taxonomyIllustrations,illustrationCreditsHTML,illustrationLegendHTML,overviewCreditsHTML,modelAvailabilityMessage} from './taxonomy-illustrations.js';
import {CONTEXT_MAPPING_LABELS,CONTEXT_SOURCE_REVIEW_LABELS,CONTEXT_TAXONOMY_REVIEW_LABELS,CONTEXT_HUMAN_REVIEW_LABELS} from './classification-context.js';

const modes=[['labels','Codes & Labels'],['descriptions','Mit Beschreibungen'],['all','Alle Informationen']];
const glyph='<svg viewBox="0 0 24 24" class="icon" aria-hidden="true"><path d="M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4M6 16v-4h12v4"/></svg>';
export {glyph as hierarchyGlyph};
const normalise=value=>String(value||'').normalize('NFKD').replace(/\p{M}/gu,'').toLocaleLowerCase('de').trim();
const dimensionKey=scheme=>'deja-mett.taxonomy-dimension.'+scheme;
function readDimension(scheme){
 if(scheme==='jrc_csp')return '2d';
 try{return globalThis.localStorage?.getItem(dimensionKey(scheme))==='2d'?'2d':'3d';}catch{return '3d';}
}

export class TaxonomyDialog{
 constructor(data,{assignments,navigate,resolve,openPdf,openJson,languageChanged,counts}={}){
  this.data=data;this.callbacks={assignments,navigate,resolve,openPdf,openJson,languageChanged,counts};
  this.mode='labels';this.language='de';this.dimension='2d';this.view={k:1,x:0,y:0};this.renderNumber=0;
  this.depth=null;this.depthPromise=null;this.dimensionRequest=0;this.pointers=new Map();this.abort=new AbortController();
  this.animalPreferences=animalDisplayPreferences();
  this.el=document.createElement('dialog');this.el.className='taxonomy-dialog';this.el.setAttribute('aria-labelledby','taxonomy-title');document.body.append(this.el);
  this.el.innerHTML=`
   <header class="taxonomy-header"><div><span class="eyebrow">DEJA METT <span aria-hidden="true">/</span> WISSENSCHAFTLICHER ATLAS</span><h2 id="taxonomy-title"></h2><div class="taxonomy-measure"></div></div><div class="taxonomy-window-actions"><button type="button" data-tax-action="maximize" class="taxonomy-close taxonomy-maximize" aria-label="Maximieren" title="Maximieren" aria-pressed="false">⛶</button><button type="button" data-tax-action="close" class="taxonomy-close" aria-label="Taxonomiefenster schließen">×</button></div></header>
   <div class="taxonomy-toolbar">
    <div class="taxonomy-modes" role="group" aria-label="Informationsumfang">${modes.map(([id,label])=>`<button type="button" data-tax-mode="${id}" aria-pressed="${id==='labels'}">${label}</button>`).join('')}</div>
    <div class="taxonomy-language-container"></div>
    <div class="taxonomy-dimensions" role="group" aria-label="Räumliche Darstellung"><button type="button" data-tax-dimension="2d" aria-pressed="true">2D</button><button type="button" data-tax-dimension="3d" aria-pressed="false">3D</button></div>
    <div class="taxonomy-animal-options" role="group" aria-label="3D-Illustrationen" hidden><button type="button" data-tax-animal="models" aria-pressed="true">3D-Modelle</button><button type="button" data-tax-animal="animations" aria-pressed="true">Animationen an</button><details class="taxonomy-model-tuning"><summary>Modellsichtbarkeit</summary><label><span data-model-cutoff-label>Ausblenden unter</span> <input type="range" min="2" max="100" step="1" data-model-cutoff aria-label="Mindestgröße der Modelle in Pixeln"><output data-model-cutoff-value></output></label><small data-model-cutoff-help>Kleinerer Wert: mehr Modelle, höhere Last.</small><button type="button" data-model-cutoff-reset>Zurücksetzen</button></details></div>
    <label class="taxonomy-find-label"><span class="sr-only">Code oder Label im Diagramm finden</span><input type="search" class="taxonomy-find" placeholder="Code / Label · Deutsch & English …"></label><button type="button" data-tax-action="find">Finden</button><span class="taxonomy-search-status" role="status"></span>
    <div class="taxonomy-zoom"><button type="button" data-tax-action="back" title="Vorherigen Ausschnitt und Pfad wiederherstellen" disabled>↶ Zurück</button><button type="button" data-tax-action="minus" aria-label="Verkleinern">−</button><output>100 %</output><button type="button" data-tax-action="plus" aria-label="Vergrößern">+</button><button type="button" data-tax-action="focus">Aktive Klasse</button><button type="button" data-tax-action="fit">Alles einpassen</button><button type="button" data-tax-action="overview">Überblick</button><button type="button" data-tax-action="reset" title="Kamera wieder von vorn ausrichten">Ansicht zurücksetzen</button></div>
   </div>
   <div class="taxonomy-render-status" role="status" hidden></div>
   <div class="taxonomy-depth-nav" hidden></div>
   <div class="taxonomy-legend"><span class="taxonomy-key selected">Aktive Klasse</span><span class="taxonomy-key assigned">Quellenbezug dieser Maßnahme</span><span class="taxonomy-key occurrence" hidden>Gleiche Definition · weiteres Vorkommen</span><span class="taxonomy-hint"></span></div>
   <div class="taxonomy-workspace"><div class="taxonomy-viewport" tabindex="0" role="region" aria-label="Zoombares Taxonomiediagramm" aria-describedby="taxonomy-controls-help"><div class="taxonomy-stage"><svg class="taxonomy-edges" aria-hidden="true"></svg><div class="taxonomy-nodes"></div></div><div class="atlas-loading" hidden>Atlas wird geöffnet …</div></div><section class="taxonomy-selection" aria-label="Ausgewählte Definition und Quellen" aria-live="polite"></section></div>
   <details class="taxonomy-help"><summary>Bedienung & Orientierung</summary><div id="taxonomy-controls-help"></div></details>
   <details class="taxonomy-provenance"><summary>Herkunft und Lesart des Diagramms</summary><div></div></details>`;
  this.viewport=this.el.querySelector('.taxonomy-viewport');this.stage=this.el.querySelector('.taxonomy-stage');this.footer=this.el.querySelector('.taxonomy-selection');
  this.viewport.addEventListener('click',e=>{if(this.suppressClick){e.preventDefault();e.stopImmediatePropagation();}},true);
  this.el.addEventListener('cancel',()=>this.afterClose());
  this.el.addEventListener('close',()=>{if(this.el.open)return;this.depth?.hide();});
  this.el.addEventListener('click',e=>this.click(e));
  this.el.addEventListener('input',e=>{
   if(!e.target.matches('[data-model-cutoff]'))return;
   this.setModelCutoff(Number(e.target.value));
  });
  this.el.addEventListener('change',e=>{
   if(e.target.matches('[data-tax-layer-select]')){if(this.scheme==='eurostat_animals'&&this.dimension==='2d')this.goAnimalPanel(e.target.value);else this.depth?.goToLayer(e.target.value);this.viewport.focus({preventScroll:true});}
   else if(e.target.matches('[data-tax-quality]')){this.quality=e.target.value;this.depth?.setQuality?.(this.quality);}
   else if(e.target.matches('[data-tax-assigned-select]')){if(e.target.value)this.select(e.target.value,{navigate:false});}
   else if(e.target.matches('.taxonomy-evidence')){const target=this.currentTargets?.[Number(e.target.value)];if(target){this.assignmentField=target.fieldId;this.selection();this.el.querySelector('.taxonomy-evidence')?.focus({preventScroll:true});}}
  });
  this.el.querySelector('.taxonomy-find').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();this.find();}});
  this.viewport.addEventListener('wheel',e=>{
   e.preventDefault();const r=this.viewport.getBoundingClientRect(),pointer={x:e.clientX-r.left,y:e.clientY-r.top};
   const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?r.height:1),factor=Math.exp(-Math.max(-600,Math.min(600,delta))*.0015);
   if(this.dimension==='3d')this.depth?.zoom(factor,pointer);
   else{this.view=zoomTransform(this.view,pointer,factor);this.transform();}
  },{passive:false});
  this.viewport.addEventListener('pointerdown',e=>{
   if(e.pointerType==='touch'){
    this.pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(this.pointers.size===2){
     const [a,b]=[...this.pointers.values()];this.touchGesture={distance:Math.hypot(a.x-b.x,a.y-b.y),x:(a.x+b.x)/2,y:(a.y+b.y)/2};
     this.drag=null;this.suppressClick=true;e.target.setPointerCapture?.(e.pointerId);e.preventDefault();return;
    }
   }
   if(e.target.closest('a,input,select')||(this.dimension==='2d'&&e.button!==0)||![0,1,2].includes(e.button))return;
   if(this.dimension==='3d'&&!this.depth)return;
   const rotate=this.dimension==='3d'&&(e.button!==0||e.altKey||e.shiftKey||(e.pointerType==='touch'&&this.touchRotate));
   this.depth?.interrupt?.();
   if(e.button!==0||rotate)e.preventDefault();
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,view:{...(this.dimension==='3d'?this.depth.camera:this.view)},moved:false,rotate};
   // Capture on the target preserves a genuine node click when no drag occurs.
   e.target.setPointerCapture?.(e.pointerId);this.viewport.classList.add(rotate?'rotating':'grabbing');
  });
  this.viewport.addEventListener('pointermove',e=>{
   if(e.pointerType==='touch'&&this.pointers.has(e.pointerId)){
    this.pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(this.pointers.size===2&&this.touchGesture){
     const [a,b]=[...this.pointers.values()],distance=Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)),x=(a.x+b.x)/2,y=(a.y+b.y)/2,old=this.touchGesture,r=this.viewport.getBoundingClientRect();
     if(this.dimension==='3d'){
      this.depth?.zoom(distance/Math.max(1,old.distance),{x:x-r.left,y:y-r.top});
      this.depth?.drag({...this.depth.camera},x-old.x,y-old.y,false);
     }else{this.view=zoomTransform(this.view,{x:x-r.left,y:y-r.top},distance/Math.max(1,old.distance));this.view.x+=x-old.x;this.view.y+=y-old.y;this.transform();}
     this.touchGesture={distance,x,y};e.preventDefault();return;
    }
   }
   const d=this.drag;if(!d||e.pointerId!==d.id)return;
   const dx=e.clientX-d.x,dy=e.clientY-d.y;if(Math.hypot(dx,dy)>4)d.moved=true;
   if(!d.moved)return;
   if(this.dimension==='3d')this.depth?.drag(d.view,dx,dy,d.rotate);
   else{this.view={...d.view,x:d.view.x+dx,y:d.view.y+dy};this.transform();}
  });
  const end=e=>{
   this.pointers.delete(e.pointerId);
   if(this.touchGesture){if(this.pointers.size<2)this.touchGesture=null;this.suppressClick=true;setTimeout(()=>{this.suppressClick=false;},50);}
   if(!this.drag)return;this.suppressClick=this.drag.moved||this.drag.rotate;this.drag=null;
   this.viewport.classList.remove('grabbing','rotating');
   if(this.suppressClick){this.viewport.focus({preventScroll:true});setTimeout(()=>{this.suppressClick=false;},0);}
  };
  this.viewport.addEventListener('pointerup',end);this.viewport.addEventListener('pointercancel',end);
  this.viewport.addEventListener('contextmenu',e=>{if(this.dimension==='3d')e.preventDefault();});
  this.viewport.addEventListener('keydown',e=>this.keydown(e));
  this.resizeObserver=typeof ResizeObserver!=='undefined'?new ResizeObserver(()=>{
   if(!this.el.open)return;
   if(this.dimension==='3d')this.depth?.resize?.();else if(this.layout)this.focus();
  }):null;
  this.resizeObserver?.observe(this.viewport);
 }

 label(node){return taxonomyLabel(node,this.language);}
 code(node){return this.language==='en'&&node?.kind==='group'&&/^Tabelle \d/.test(node.code||'')?node.code.replace('Tabelle','Table'):node?.code||'';}

 async ensureDepth(){
  if(this.depth)return this.depth;
  if(!this.depthPromise)this.depthPromise=import('./taxonomy-depth-view.js').then(({TaxonomyDepthView})=>{
   if(this.destroyed)throw new Error('Taxonomiefenster bereits geschlossen.');
   return this.depth=new TaxonomyDepthView(this.viewport,{
    nodeHTML:n=>this.nodeHTML(n),label:n=>this.label(n),code:n=>this.code(n),
    isAssigned:id=>this.assigned?.has(typeof id==='string'?id:id?.id),
    getLanguage:()=>this.language,getInformationMode:()=>this.mode,
    count:id=>this.callbacks.counts?.(this.scheme,id),
    onSelect:(id,options)=>{this.select(id,options);this.viewport.focus({preventScroll:true});},onCamera:v=>this.zoomOutput(v.k),
    onState:()=>this.syncDepthState(),onError:error=>this.depthError(error),onPreviewLayout:()=>this.updateAnimalPreviews(),
    onAnimalError:(error,descriptor)=>this.modelError(error,descriptor),
   });
  }).catch(error=>{this.depthPromise=null;throw error;});
  return this.depthPromise;
 }

 syncDepthState(){
  if(this.dimension!=='3d'||!this.el.open||!this.depth?.current)return;
  if(ILLUSTRATED_SCHEMES.includes(this.scheme))this.syncControls();
  const context=this.depth.getSelectionContext?.();
  this.el.querySelector('[data-tax-action="back"]').disabled=!context?.canGoBack;
  this.el.querySelector('[data-tax-action="overview"]').setAttribute('aria-pressed',String(context?.mode==='overview'));
  this.el.dataset.atlasView=context?.mode||'work';
  this.updateDepthNav();this.selection();
 }

 depthError(error){
  if(this.dimension!=='3d')return;
  this.depth?.dispose?.();this.depth=null;this.depthPromise=null;this.depthIndex=null;
  this.setDimension('2d',{persist:false});
  const status=this.el.querySelector('.taxonomy-render-status');status.hidden=false;
  status.textContent='Die 3D-Grafik ist hier nicht verfügbar. Die vollständige 2D-Taxonomie und alle Quellenaktionen bleiben nutzbar.';
  this.lastDepthError=error?.message||String(error);
 }

 modelError(error,descriptor){
  const status=this.el.querySelector('.taxonomy-render-status');status.hidden=false;
  status.textContent=modelAvailabilityMessage(error,descriptor,this.language);
 }

 open({scheme,id,measureId,fieldId,trigger}={}){
  this.index=taxonomyIndex(this.data.taxonomies,scheme);if(!this.index)throw new Error('Taxonomie ist nicht im Katalog vorhanden.');
  this.scheme=scheme;this.language=getTaxonomyLanguage(scheme);this.measureId=measureId||'';
  this.selected=this.index.nodes.has(id)?id:this.index.tree.root;this.assignmentField=fieldId;
  this.trigger=trigger||document.activeElement;this.lastNavigation=null;this.lastFind=null;
  this.assigned=this.callbacks.assignments?.(this.measureId,scheme)||new Map();
  this.el.dataset.taxonomyScheme=scheme;
  this.animalAtlas=scheme==='eurostat_animals'?buildAtlas(this.index):null;this.animalPanelId=null;this.animalOccurrenceId=null;
  this.el.querySelector('.taxonomy-language-container').innerHTML=taxonomyLanguageToggle(scheme,this.language);
  const m=this.data.byId.get(this.measureId);
  this.el.querySelector('.taxonomy-measure').textContent=m?`${m.code||'Ohne Code'} · ${m.title} · ${m.edition||''}`:'Ohne Maßnahmenkontext';
  const source=this.index.source,url=safeSourceURL(source?.url);
  this.el.querySelector('.taxonomy-provenance > div').innerHTML=`<p>${h(this.index.tree.note||'')}</p><p>Die Sprachwahl betrifft die Klassenbezeichnungen. Deutsche Projektübersetzungen und englische Quellenbezeichnungen sind getrennt gespeichert. Längere Originalbeschreibungen werden mit ihrer Quellsprache angezeigt.</p><p>${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source?.title||'Originalquelle')}</a>`:''}${source?.license?' · '+h(source.license):''}</p><p>${h(source?.attribution||source?.origin||'')} ${h(source?.changes||'')}</p>`;
  if(scheme==='eurostat_animals')this.el.querySelector('.taxonomy-provenance > div').innerHTML=`<p>${h(this.index.tree.note||'')}</p><p>Die aktuelle Codeliste enthält offizielle deutsche und englische Originalbezeichnungen. Lokale Suchaliase werden getrennt gespeichert und gelten nicht als automatische fachliche Gleichsetzung. Die Ansichtsbereiche sind redaktionell; ausschließlich die ausgewiesenen Quellbeziehungen erzeugen Kanten.</p><p>${h(this.index.tree.scope_note||'')}</p><p>${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source?.title||'Eurostat-Originalquelle')}</a>`:''} · ${h(this.index.tree.taxonomy_version||this.index.tree.version||'')}</p>`;
  this.el.querySelector('.taxonomy-find').value='';this.el.querySelector('.taxonomy-search-status').textContent='';
  this.depthIndex=null;this.touchRotate=false;this.lastDepthError=null;
  this.el.querySelector('.taxonomy-render-status').hidden=true;
  if(!this.el.open)this.el.showModal();
  this.setDimension(readDimension(scheme),{persist:false});
  this.el.querySelector('[data-tax-action="close"]').focus({preventScroll:true});
 }

 close(){this.el.close();this.afterClose();}
 afterClose(){
  this.previewRequest=(this.previewRequest||0)+1;this.animalPreviews?.dispose();this.animalPreviews=null;
  this.dimensionRequest++;this.depth?.hide();this.drag=null;this.pointers.clear();this.touchGesture=null;this.viewport.classList.remove('grabbing','rotating');
  if(this.lastNavigation)this.callbacks.navigate?.(this.measureId,this.lastNavigation);
  if(this.trigger?.isConnected)this.trigger.focus({preventScroll:true});
 }

 syncControls(){
  this.syncWindowControls();
  this.el.querySelector('#taxonomy-title').textContent=this.label(this.index.tree);
  this.el.querySelector('#taxonomy-title').lang=this.language;
  for(const b of this.el.querySelectorAll('[data-tax-language]'))b.setAttribute('aria-pressed',String(b.dataset.taxLanguage===this.language));
  for(const b of this.el.querySelectorAll('[data-tax-dimension]'))b.setAttribute('aria-pressed',String(b.dataset.taxDimension===this.dimension));
  for(const b of this.el.querySelectorAll('[data-tax-mode]'))b.setAttribute('aria-pressed',String(b.dataset.taxMode===this.mode));
  this.el.querySelector('.taxonomy-dimensions').hidden=this.scheme==='jrc_csp';
  const animalOptions=this.el.querySelector('.taxonomy-animal-options');animalOptions.hidden=!ILLUSTRATED_SCHEMES.includes(this.scheme);
  const en=this.language==='en';animalOptions.setAttribute('aria-label',en?'3D illustrations':'3D-Illustrationen');
  const reduced=!!globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  for(const button of animalOptions.querySelectorAll('button')){
   const key=button.dataset.taxAnimal;button.setAttribute('aria-pressed',String(key==='models'?this.animalPreferences.models:this.animalPreferences.animations&&!reduced));
   if(key==='models'){button.textContent=en?'3D models':'3D-Modelle';button.title=en?'Show illustrative models; class assignments and search results are unchanged.':'Illustrationen anzeigen; Klassenzuordnungen und Suchergebnisse bleiben unverändert.';}
   if(key==='animations'){button.hidden=false;button.disabled=reduced;button.textContent=reduced?(en?'Reduced motion':'Bewegung reduziert'):this.animalPreferences.animations?(en?'Animations on':'Animationen an'):(en?'Animations off':'Animationen aus');button.title=reduced?(en?'Respects your system setting for reduced motion.':'Die Systemeinstellung für reduzierte Bewegung wird berücksichtigt.'):(en?'Toggle verified animations; static models remain visible.':'Geprüfte Animationen ein- oder ausschalten; statische Modelle bleiben sichtbar.');}
  }
  const tuning=animalOptions.querySelector('.taxonomy-model-tuning');tuning.hidden=this.dimension!=='3d';
  tuning.querySelector('summary').textContent=en?'Model visibility':'Modellsichtbarkeit';
  const slider=tuning.querySelector('input');slider.value=this.animalPreferences.minPixels;slider.disabled=!this.animalPreferences.models;
  slider.setAttribute('aria-label',en?'Minimum model size in pixels':'Mindestgröße der Modelle in Pixeln');
  tuning.querySelector('[data-model-cutoff-value]').textContent=this.animalPreferences.minPixels+' px';
  tuning.querySelector('[data-model-cutoff-label]').textContent=en?'Hide below':'Ausblenden unter';
  tuning.querySelector('small').textContent=en?'Lower value: more models, higher load.':'Kleinerer Wert: mehr Modelle, höhere Last.';
  tuning.querySelector('[data-model-cutoff-reset]').textContent=en?'Reset':'Zurücksetzen';
  this.el.querySelector('[data-tax-action="fit"]').textContent=this.dimension==='3d'?'Bereich einpassen':'Alles einpassen';
  for(const action of ['reset','overview','back'])this.el.querySelector(`[data-tax-action="${action}"]`).hidden=this.dimension!=='3d';
  this.el.querySelector('.taxonomy-key.occurrence').hidden=this.dimension!=='3d'||!['capri','eurostat_animals'].includes(this.scheme);
  this.el.querySelector('.taxonomy-hint').textContent=this.dimension==='3d'?'Ziehen: Verschieben · Mausrad: Zoom · Alt + Ziehen: Drehen':'Ziehen: Verschieben · Mausrad: Zoom · Pfeiltasten: Klassen wählen';
  this.el.querySelector('#taxonomy-controls-help').innerHTML=this.dimension==='3d'?`<p><strong>Ziehen</strong> verschiebt die Ansicht. Das <strong>Mausrad</strong> zoomt zum Mauszeiger. <strong>Alt + Ziehen</strong>, <strong>Umschalt + Ziehen</strong> oder die <strong>rechte/mittlere Maustaste</strong> drehen die Szene. <strong>Touch:</strong> ein Finger verschiebt, zwei Finger verschieben und zoomen. Der Schalter „Touch drehen“ aktiviert die Drehung mit einem Finger.</p><p>Im Diagramm: <strong>↑ / ↓</strong> wählen benachbarte Klassen, <strong>← / →</strong> folgen dem aktuellen Eltern- bzw. Kinderpfad. Weitere belegte Eltern werden zur Auswahl angeboten. <strong>Strg + ↑ / ↓</strong> wechselt zyklisch den Bereich. <strong>Home</strong> zeigt die aktive Klasse, <strong>O</strong> den Überblick, <strong>R</strong> setzt die Kamera zurück, <strong>Alt + ←</strong> stellt den vorigen Ausschnitt wieder her. <strong>Esc</strong> schließt das Fenster.</p><p>${this.scheme==='jrc'?'Ein räumliches Kapitel entspricht einem vollständigen JRC-Abschnitt. Die ursprünglichen Hierarchiestufen stehen in Spalten. Der hervorgehobene Pfad folgt ausschließlich den bestehenden Eltern-Kind-Beziehungen.':'Beschriftete Perspektiven ordnen den Atlas und sind keine zusätzlichen CAPRI-Klassen. ∈ steht für Gruppenmitgliedschaft, Σ für einen Aggregatbestandteil, ⇢ für eine dokumentierte Zuordnung und ≋ für bloß gleiche Kürzel. Jede Beziehung hat einen eigenen Quellenbeleg.'}</p><p>Überblick und Arbeitsansicht verwenden dieselben Positionen. Entfernte Beschriftungen werden verdichtet; vollständige Labels und Quellen bleiben in der Auswahl verfügbar. Bei reduzierter Bewegung entfallen Kamerafahrten und Puls.</p>`:'<p><strong>Ziehen</strong> verschiebt das Diagramm, das <strong>Mausrad</strong> zoomt um den Mauszeiger. <strong>↑ / ↓</strong> wählen Geschwisterklassen, <strong>←</strong> den übergeordneten Knoten und <strong>→</strong> ein Kind. Mit <strong>Umschalt + Pfeiltasten</strong> lässt sich die Ansicht verschieben. <strong>Home</strong> zentriert die Auswahl, <strong>Esc</strong> schließt das Fenster.</p>';
  if(this.scheme==='eurostat_animals')this.el.querySelector('#taxonomy-controls-help').innerHTML=`<p><strong>Ziehen</strong> verschiebt die Ansicht, das <strong>Mausrad</strong> zoomt. ${this.dimension==='3d'?'<strong>Alt + Ziehen</strong> oder die rechte Maustaste drehen den Atlas. ':''}<strong>↑ / ↓</strong> folgen der Lesereihenfolge, <strong>← / →</strong> einem belegten Eltern- beziehungsweise Kinderpfad. <strong>Strg + ↑ / ↓</strong> wechseln den Bereich, <strong>Home</strong> zentriert die Auswahl. <strong>Esc</strong> schließt das Fenster.</p><p><strong>↳ Unterklasse</strong>, <strong>∈ Gruppenmitgliedschaft</strong> und <strong>Σ Aggregatbestandteil</strong> sind unterschiedliche Beziehungen. Ansichtsbereiche erzeugen keine zusätzliche Hierarchie. Gleichnamige Kategorien behalten ihren vollständigen Code und ihre Definition. Suche und Sprachwahl gelten für die gesamte Codeliste, auch für Klassen ohne Maßnahmen.</p><p>Die Klasse, Sprache, der Informationsumfang und der Maßnahmenkontext bleiben beim Wechsel zwischen 2D und 3D erhalten. Modelle und Symbolkombinationen veranschaulichen die Klassen. Beispiele, Produktionsformen und Gruppen sind im Inspector erläutert; die Motive sind keine fachliche Evidenz. Animationen lassen sich ausschalten und werden bei reduzierter Bewegung, verborgenem Fenster oder geschlossenem Dialog angehalten.</p>`;
 }

 async updateAnimalPreviews(){
  if(!ILLUSTRATED_SCHEMES.includes(this.scheme)||!this.animalPreferences.models||!this.el.open){
   this.previewRequest=(this.previewRequest||0)+1;this.animalPreviews?.dispose();this.animalPreviews=null;return;
  }
  const previewOptions={...this.animalPreferences,illustrations:this.currentIllustrations||[],language:this.language};
  if(this.animalPreviews){this.animalPreviews.sync(previewOptions);return;}
  if(this.previewLoading||this.previewUnavailable)return;
  const request=this.previewRequest=(this.previewRequest||0)+1;
  this.previewLoading=true;
  try{
   const {AnimalPreviews}=await import('./animal-previews.js');
   if(request!==this.previewRequest||!this.el.open)return;
   this.animalPreviews=new AnimalPreviews(this.el,{onError:(error,descriptor)=>this.modelError(error,descriptor)});this.animalPreviews.sync({...this.animalPreferences,illustrations:this.currentIllustrations||[],language:this.language});
  }catch{this.previewUnavailable=true;/* Static images remain when WebGL is unavailable. */}
  finally{this.previewLoading=false;}
 }

 async setDimension(dimension,{persist=true}={}){
  const request=++this.dimensionRequest;
  if(this.scheme==='eurostat_animals'&&this.dimension==='3d'&&this.depth?.atlas?.scheme==='eurostat_animals'){
   this.animalOccurrenceId=this.depth.selectedOccurrenceId;this.animalPanelId=this.depth.current?.id;
  }
  this.dimension=this.scheme==='jrc_csp'?'2d':dimension==='3d'?'3d':'2d';
  if(persist&&this.scheme!=='jrc_csp')try{globalThis.localStorage?.setItem(dimensionKey(this.scheme),this.dimension);}catch{/* Keep this session's choice. */}
  const depth=this.dimension==='3d';this.viewport.classList.toggle('is-depth',depth);this.el.classList.toggle('atlas-active',depth||this.scheme==='eurostat_animals');this.stage.hidden=depth;
  this.el.querySelector('.taxonomy-depth-nav').hidden=!depth&&this.scheme!=='eurostat_animals';
  this.syncControls();
  const loading=this.el.querySelector('.atlas-loading');loading.hidden=!depth;
  if(depth){
   try{
    const view=await this.ensureDepth();
    if(request!==this.dimensionRequest||!this.el.open)return;
    if(this.depthIndex!==this.index){view.setIndex(this.index,this.selected);this.depthIndex=this.index;}
    const selected=view.show(this.selected);
    if(ILLUSTRATED_SCHEMES.includes(this.scheme))view.setAnimalOptions(this.animalPreferences);
    if(this.scheme==='eurostat_animals'){
     if(this.animalOccurrenceId&&this.selected!==this.index.tree.root)view.select(this.selected,{occurrenceId:this.animalOccurrenceId,history:false,animate:false});
    }
    if(request!==this.dimensionRequest||this.dimension!=='3d')return;
    this.selected=selected||this.selected;this.updateDepthNav();this.selection();this.syncDepthState();
   }catch(error){if(request===this.dimensionRequest)this.depthError(error);}
   finally{if(request===this.dimensionRequest)loading.hidden=true;}
  }else{loading.hidden=true;this.depth?.hide();this.render2D();}
 }

 setLanguage(language){
  this.language=setTaxonomyLanguage(this.scheme,language);this.syncControls();
  this.renderNodes();this.callbacks.languageChanged?.(this.scheme,this.language);
 }

 nodeHTML(n,occurrence=null){
  const label=this.label(n),metadata=this.mode==='all',selected=n.id===this.selected,assigned=this.assigned.has(n.id),parts=[];
  const animal=this.scheme==='eurostat_animals',count=animal?this.callbacks.counts?.(this.scheme,n.id):null;
  const illustrations=animal&&this.animalPreferences.models?animalIllustrations(n.id,this.index):[];
  if(this.mode!=='labels'&&n.description)parts.push(`<div class="tax-description" lang="${h(n.description_language||'en')}"><span class="tax-meta-label" lang="de">Originalbeschreibung · ${n.description_language==='de'?'Deutsch':'Englisch'}${n.description_kind==='source_excerpt'?' · Auszug':''}</span>${h(n.description)}</div>`);
  if(this.mode!=='labels'&&n.kind==='class'&&!n.description)parts.push('<div class="tax-no-description">Kein gesonderter Beschreibungstext in der eingebundenen Quelle.</div>');
  if(metadata){
   if(n.original_label&&n.original_label!==label)parts.push(`<div><span class="tax-meta-label">Originalbezeichnung</span>${h(n.original_label)}</div>`);
   if(n.namespace)parts.push(`<div><span class="tax-meta-label">Namensraum</span>${h(n.namespace)}${n.table!=null?' · Tabelle '+h(n.table):''}</div>`);
   if(n.aliases?.length)parts.push(`<div><span class="tax-meta-label">${animal?'Suchaliase · keine Gleichsetzung':'Aliase · Institut'}</span>${n.aliases.map(a=>h(a)).join(' · ')}</div>`);
   if(n.action_aliases?.length)parts.push(`<div><span class="tax-meta-label">Tätigkeitswörter · Institut</span>${n.action_aliases.map(a=>h(a)).join(' · ')}</div>`);
   if(n.members?.length)parts.push(`<div><span class="tax-meta-label">Dokumentierte Mengenmitglieder</span>${n.members.map(a=>h(a)).join(', ')}</div>`);
   if(n.regio_crosswalk?.length)parts.push(`<div><span class="tax-meta-label">REGIO-Querverweise · keine Unterklassen</span>${n.regio_crosswalk.map(a=>h(a)).join(', ')}</div>`);
   if(n.source_note)parts.push(`<div class="tax-warning">${h(n.source_note)}</div>`);
   if(n.label_note)parts.push(`<div class="tax-warning">${h(n.label_note)}</div>`);
   if(n.pages?.length)parts.push(`<div><span class="tax-meta-label">Physische PDF-Seite</span>${h(n.pages.join(', '))}</div>`);
  }
  return `<button type="button" class="taxonomy-node${selected?' selected':''}${assigned?' assigned':''}${n.kind==='class'?'':' structural'}${n.kind==='unverified_group'?' unverified':''}${count===0?' is-unused':''}" data-tax-node="${h(n.id)}"${occurrence?` data-tax-occurrence="${h(occurrence.id)}" data-tax-definition="${h(n.id)}"`:''} tabindex="${selected?0:-1}" aria-pressed="${selected}" aria-label="${h([this.code(n),label,assigned?'Der Maßnahme zugeordnet':''].filter(Boolean).join(' · '))}"><div class="taxonomy-node-title"><strong>${h(this.code(n))}</strong><span lang="${this.language}">${h(label)}</span>${assigned?'<i aria-label="Zugeordnet">●</i>':''}</div>${Number.isFinite(count)?`<span class="taxonomy-animal-count">${count} ${this.language==='en'?'measures':'Maßnahmen'} · ${this.language==='en'?'direct assignments':'direkt zugeordnet'}</span>`:''}${parts.length?`<div class="taxonomy-node-details">${parts.join('')}</div>`:''}${illustrations.length?`<span class="taxonomy-animal-preview${illustrations.length>1?' is-group'+(illustrations.length>4?' is-large':''):''}" aria-hidden="true">${illustrations.map(model=>`<img src="${h(animalAssetPath(model,{preview:true}))}" alt="" loading="lazy">`).join('')}<small>Illustration</small></span>`:''}</button>`;
 }

 renderNodes(){
  this.renderNumber++;
  if(this.dimension==='3d'){this.depth?.render({rebuild:true});this.updateDepthNav();this.selection();}
  else this.render2D();
 }

 render2D(){
  if(this.scheme==='eurostat_animals')return this.renderAnimal2D();
  this.stage.querySelector('.taxonomy-animal-room-labels')?.remove();
  const root=this.stage.querySelector('.taxonomy-nodes');root.innerHTML=this.index.tree.nodes.map(n=>this.nodeHTML(n)).join('');
  this.heights=new Map([...root.children].map(el=>[el.dataset.taxNode,el.offsetHeight]));
  this.positionNodes();this.selection();this.focus();
 }

 positionNodes(){
  if(this.scheme==='eurostat_animals')return this.positionAnimalNodes();
  const root=this.stage.querySelector('.taxonomy-nodes');this.layout=layoutTaxonomy(this.index,this.heights,{focusId:this.selected});
  for(const el of root.children){const b=this.layout.boxes.get(el.dataset.taxNode);el.style.left=b.x+'px';el.style.top=b.y+'px';}
  this.stage.style.width=this.layout.width+'px';this.stage.style.height=this.layout.height+'px';
  const svg=this.stage.querySelector('.taxonomy-edges');svg.setAttribute('width',this.layout.width);svg.setAttribute('height',this.layout.height);
  svg.innerHTML=[...this.layout.boxes.values()].filter(b=>b.parent_id).map(b=>{
   const a=this.layout.boxes.get(b.parent_id),x=a.x+a.w,y=a.y+a.h/2,x2=b.x,y2=b.y+b.h/2,mid=(x+x2)/2,edge=this.index.nodes.get(b.id).edge_kind;
   return `<path class="${edge==='subclass'?'':'organisational'}" d="M${x} ${y} C${mid} ${y} ${mid} ${y2} ${x2} ${y2}"/>`;
  }).join('');
 }

 renderAnimal2D(){
  const atlas=this.animalAtlas;if(!atlas?.panels.length)return;
  const occurrence=occurrenceForDefinition(atlas,this.selected,this.animalPanelId,this.animalOccurrenceId)||atlas.occurrences.values().next().value;
  this.animalPanelId=occurrence.panelId;this.animalOccurrenceId=occurrence.id;
  const panel=atlas.panelsById.get(this.animalPanelId),root=this.stage.querySelector('.taxonomy-nodes');
  root.innerHTML=panel.occurrenceIds.map(id=>{const occurrence=atlas.occurrences.get(id);return this.nodeHTML(this.index.nodes.get(occurrence.definitionId),occurrence);}).join('');
  const heights=new Map([...root.children].map(el=>[el.dataset.taxOccurrence,Math.max(144,el.offsetHeight,atlas.occurrences.get(el.dataset.taxOccurrence)?.h||0)]));
  const base=atlas.layouts.get(panel.id),copies=panel.occurrenceIds.map(id=>({...atlas.occurrences.get(id),h:heights.get(id)||144}));
  this.layout=layoutAtlasForest(copies,base.edges,panel.rootOccurrenceIds,{width:320,gapX:210,gapY:26,padding:140},this.index);
  this.positionAnimalNodes();this.updateAnimalNav();this.selection();this.focus();
 }

 positionAnimalNodes(){
  if(!this.layout)return;
  for(const element of this.stage.querySelector('.taxonomy-nodes').children){
   const box=this.layout.boxes.get(element.dataset.taxOccurrence);if(!box)continue;
   element.style.left=box.x+'px';element.style.top=box.y+'px';element.style.width=box.w+'px';element.style.minHeight=box.h+'px';
   const selected=element.dataset.taxOccurrence===this.animalOccurrenceId&&element.dataset.taxNode===this.selected;
   element.classList.toggle('selected',selected);element.setAttribute('aria-pressed',String(selected));element.tabIndex=selected?0:-1;
  }
  this.stage.style.width=this.layout.width+'px';this.stage.style.height=this.layout.height+'px';
  const svg=this.stage.querySelector('.taxonomy-edges');svg.setAttribute('width',this.layout.width);svg.setAttribute('height',this.layout.height);
  svg.innerHTML=(this.layout.edges||[]).map(edge=>{
   const a=this.layout.boxes.get(edge.from),b=this.layout.boxes.get(edge.to);if(!a||!b)return '';
   const x=a.x+a.w,y=a.y+a.h/2,x2=b.x,y2=b.y+b.h/2,mid=(x+x2)/2;
   const symbol=RELATION_GRAMMAR[edge.type]?.symbol||'·';
   return `<path class="animal-edge ${h(edge.type)}" d="M${x} ${y} C${mid} ${y} ${mid} ${y2} ${x2} ${y2}"/><text class="animal-edge-symbol" x="${mid}" y="${(y+y2)/2-9}" text-anchor="middle">${h(symbol)}</text>`;
  }).join('');
  let lanes=this.stage.querySelector('.taxonomy-animal-room-labels');if(!lanes){lanes=document.createElement('div');lanes.className='taxonomy-animal-room-labels';this.stage.append(lanes);}
  lanes.innerHTML=this.layout.groups.filter(group=>group.kind==='independent-definitions').map(group=>`<span style="left:${group.x+14}px;top:${group.y}px">${h(group.labels[this.language])}</span>`).join('');
 }

 goAnimalPanel(panelId){
  const panel=this.animalAtlas?.panelsById.get(panelId);if(!panel)return;
  const occurrence=this.animalAtlas.occurrences.get(panel.rootOccurrenceId);this.animalPanelId=panel.id;this.animalOccurrenceId=occurrence.id;
  this.select(occurrence.definitionId,{occurrenceId:occurrence.id,navigate:false});
 }

 updateAnimalNav(){
  const atlas=this.dimension==='3d'?this.depth?.atlas:this.animalAtlas;
  const current=this.dimension==='3d'?this.depth?.current:atlas?.panelsById.get(this.animalPanelId);if(!current)return;
  const label=panel=>panel.labels?.[this.language]||panel.id,layers=atlas.panels,at=layers.indexOf(current);
  this.el.querySelector('.taxonomy-depth-nav').hidden=false;
  this.el.querySelector('.taxonomy-depth-nav').innerHTML=`<div class="taxonomy-depth-context"><span class="taxonomy-depth-badge">EUROSTAT · ANIMALS</span><span>Lokale Ansicht · Klassen und Beziehungen aus Quellen</span><strong lang="${this.language}">${h(label(current))}</strong></div><div class="taxonomy-depth-navigation"><button type="button" data-tax-action="previous-layer" aria-label="Vorheriger Bereich">←</button><label><span class="sr-only">Bereich des Tieratlas</span><select data-tax-layer-select>${layers.map(panel=>`<option value="${h(panel.id)}"${panel.id===current.id?' selected':''}>${h(label(panel))} · ${panel.classCount} Klassen</option>`).join('')}</select></label><output>${at+1} / ${layers.length}</output><button type="button" data-tax-action="next-layer" aria-label="Nächster Bereich">→</button></div><span class="animal-atlas-grammar">↳ Unterklasse · ∈ Gruppe · Σ Aggregat</span>`;
 }

 updateDepthNav(){
  if(this.scheme==='eurostat_animals')return this.updateAnimalNav();
  if(this.dimension!=='3d'||!this.depth?.current)return;
  const {current,layers}=this.depth,root=this.index.nodes.get(current.rootId),at=layers.findIndex(layer=>layer.id===current.id);
  const panelLabel=layer=>layer.labels?.[this.language]||this.label(this.index.nodes.get(layer.rootId))||layer.label||layer.id;
  let options='';
  for(const layer of layers){
   options+=`<option value="${h(layer.id)}" ${layer.id===current.id?'selected':''}>${h(panelLabel(layer))} (${layer.classCount??layer.nodeIds.filter(id=>this.index.nodes.get(id)?.kind==='class').length})</option>`;
  }
  this.el.querySelector('.taxonomy-depth-nav').innerHTML=`<div class="taxonomy-depth-context"><span class="taxonomy-depth-badge">${this.scheme==='jrc'?'SECTION · '+h(this.code(root)):'FACHLICHE PERSPEKTIVE'}</span><span>${this.scheme==='jrc'?'Ursprüngliche Hierarchiestufen':'Ansicht des Atlas · keine zusätzliche CAPRI-Klasse'}</span><strong lang="${this.language}">${h(panelLabel(current))}</strong></div><div class="taxonomy-depth-navigation"><button type="button" data-tax-action="previous-layer" title="Vorheriger Bereich · Strg + Pfeil nach unten" aria-label="Vorheriger Bereich">←</button><label><span class="sr-only">${this.scheme==='jrc'?'JRC-Abschnitt (Section)':'CAPRI-Perspektive'} auswählen</span><select data-tax-layer-select lang="${this.language}">${options}</select></label><output aria-label="Position in der zyklischen Bereichsfolge">${at+1} / ${layers.length} <span aria-hidden="true">↻</span></output><button type="button" data-tax-action="next-layer" title="Nächster Bereich · Strg + Pfeil nach oben" aria-label="Nächster Bereich">→</button></div><div class="atlas-view-options"><button type="button" data-tax-action="touch-rotate" aria-pressed="${!!this.touchRotate}">Touch drehen</button><label><span class="sr-only">Grafikqualität</span><select data-tax-quality aria-label="Grafikqualität"><option value="low" ${this.quality==='low'?'selected':''}>Sparsam</option><option value="balanced" ${!this.quality||this.quality==='balanced'?'selected':''}>Ausgewogen</option><option value="high" ${this.quality==='high'?'selected':''}>Hohe Qualität</option></select></label></div>`;
 }

 selection(){
  const n=this.index?.nodes.get(this.selected);if(!n)return;
  const matches=this.assigned.get(this.selected)||[];this.currentTargets=matches;
  const source=this.data.taxonomies.sources[n.source||this.index.tree.source];let url=safeSourceURL(source?.url);
  if(n.pages?.length&&url.includes('.pdf'))url+='#page='+n.pages[0];
  const depth=this.dimension==='3d',animal=this.scheme==='eurostat_animals';
  const viewAtlas=animal?this.animalAtlas:this.depth?.atlas;
  const context=depth?this.depth?.getSelectionContext?.():animal?{path:pathForOccurrence(viewAtlas,this.animalOccurrenceId),mode:'work',
   otherOccurrences:(viewAtlas.definitionOccurrences.get(this.selected)||[]).filter(id=>id!==this.animalOccurrenceId).map(id=>viewAtlas.occurrences.get(id))}:null;
  const storedGraph=this.index.tree.graph,graph=storedGraph&&!storedGraph.sources?{...storedGraph,sources:this.index.sources}:storedGraph,peers=this.scheme==='capri'?sameCodePeers(this.index,this.selected):[];
  const originNode=this.index.nodes.get(context?.origin?.selected),originPanel=this.depth?.atlas?.panelsById?.get(context?.origin?.panelId);
  const followed=context?.followedRelationId&&(graph?.relations?.find(r=>r.id===context.followedRelationId)||graph?.mappings?.find(r=>r.id===context.followedRelationId));
  const originHTML=followed&&originNode?`<aside class="atlas-origin-trail" aria-label="Herkunft des verfolgten Pfads"><span>${h(RELATION_GRAMMAR[followed.type]?.symbol||'↗')} ${h(RELATION_GRAMMAR[followed.type]?.label||'Dokumentierte Beziehung')} verfolgt</span><strong>Von ${h(originNode.code||this.label(originNode))}${originPanel?' · '+h(originPanel.labels?.[this.language]||originPanel.id):''}</strong><button type="button" data-tax-action="back">↶ Herkunft und Ausschnitt wiederherstellen</button></aside>`:'';
  const path=(context?.path||[]).map(item=>typeof item==='string'?viewAtlas?.occurrences.get(item):item).filter(Boolean);
  const definition=item=>this.index.nodes.get(item.definitionId||item.definition_id||item.id);
  const pathHTML=path.length?`<nav class="atlas-breadcrumb" aria-label="Aktueller fachlicher Pfad">${path.map(item=>{
   const node=definition(item);if(!node)return '';
   return `<button type="button" data-tax-occurrence="${h(item.id||item.occurrenceId)}" data-tax-definition="${h(node.id)}" title="${h(this.label(node))}">${h(node.code||this.label(node))}</button>`;
  }).join('<span aria-hidden="true">›</span>')}</nav>`:'';
  const occurrences=(context?.otherOccurrences||[]).map(item=>typeof item==='string'?viewAtlas?.occurrences.get(item):item).filter(Boolean);
  const otherHTML=occurrences.length?`<details class="atlas-other-occurrences" open><summary>◇ Gleiche Definition · ${occurrences.length} weitere Vorkommen</summary><p>Alle folgenden Karten verweisen auf dieselbe qualifizierte Klassen-ID.</p><div>${occurrences.map(item=>{
   const panel=viewAtlas?.panels?.find(p=>p.id===item.panelId),parent=definition(viewAtlas?.occurrences?.get(item.parentOccurrenceId)||{});
   return `<button type="button" data-tax-occurrence="${h(item.id||item.occurrenceId)}" data-tax-definition="${h(n.id)}">◇ ${h(panel?.labels?.[this.language]||panel?.label||item.panelId)}${parent?' · '+h(parent.code||this.label(parent)):''}</button><button type="button" class="atlas-compare-action" data-tax-compare="${h(n.id)}" data-tax-compare-occurrence="${h(item.id||item.occurrenceId)}">Vorkommen zusammen ansehen</button>`;
  }).join('')}</div></details>`:'';
  const peerHTML=peers.length?`<details class="taxonomy-peers"><summary>≋ Gleiches Kürzel · eigenständige Definitionen (${peers.length})</summary><p>Namensgleichheit behauptet keine Gleichwertigkeit. Maßnahmenzuordnungen gelten ausschließlich für ihre qualifizierte Klasse.</p><div>${peers.map(peer=>`<button type="button" data-tax-peer="${h(peer.id)}" title="${h(peer.id)}"><small>${h(peer.namespace)} · Tabelle ${h(peer.table)}</small><span lang="${this.language}"><b>${h(peer.code)}</b> · ${h(this.label(peer))}</span>${this.assigned.has(peer.id)?'<i aria-label="Dieser Maßnahme zugeordnet">●</i>':''}</button>${depth?`<button type="button" class="atlas-compare-action" data-tax-compare="${h(peer.id)}" data-tax-relation="${h(graph?.relations?.find(r=>r.type==='same_code'&&((r.from===n.id&&r.to===peer.id)||(r.to===n.id&&r.from===peer.id)))?.id||'')}">Definitionen vergleichen · ≋ Namensgleichheit</button>`:''}`).join('')}</div></details>`:'';
  const assignedOptions=[...this.assigned.keys()].filter(id=>id!==this.selected&&this.index.nodes.has(id));
  const assignedHTML=assignedOptions.length?`<label class="atlas-assigned-picker"><span>Weitere erfasste Klassenbezüge</span><select data-tax-assigned-select><option value="">${assignedOptions.length} weitere Zuordnungen …</option>${assignedOptions.map(id=>{const node=this.index.nodes.get(id);return `<option value="${h(id)}">● ${h(node.code+' · '+this.label(node))}${node.namespace?' · '+h(node.namespace):''}</option>`;}).join('')}</select></label>`:'';
  const description=this.mode!=='labels'?n.description?`<div class="atlas-description" lang="${h(n.description_language||'en')}"><span class="tax-meta-label">Originalbeschreibung · ${n.description_language==='de'?'Deutsch':'Englisch'}</span><p>${h(n.description)}</p></div>`:'<p class="tax-no-description">Kein gesonderter Beschreibungstext in der eingebundenen Quelle.</p>':'';
  const all=this.mode==='all'?`<div class="atlas-definition-metadata">${n.original_label?`<p><span class="tax-meta-label">Originalbezeichnung</span>${h(n.original_label)}</p>`:''}${n.aliases?.length?`<p><span class="tax-meta-label">${animal?"Suchaliase · keine Gleichsetzung":"Aliase · Institut"}</span>${h(n.aliases.join(' · '))}</p>`:''}${n.action_aliases?.length?`<p><span class="tax-meta-label">Tätigkeitswörter · Institut</span>${h(n.action_aliases.join(' · '))}</p>`:''}${n.members?.length?`<p><span class="tax-meta-label">Dokumentierte Mengenmitglieder</span>${h(n.members.join(', '))}</p>`:''}${n.regio_crosswalk?.length?`<p><span class="tax-meta-label">REGIO-Querverweise</span>${h(n.regio_crosswalk.join(', '))}</p>`:''}${n.pages?.length?`<p><span class="tax-meta-label">Physische PDF-Seiten</span>${h(n.pages.join(', '))}</p>`:''}</div>`:'';
  const notes=(graph?.notes||[]).filter(note=>(note.definition_ids||note.definitions||[]).includes?.(n.id));
  const notesHTML=notes.map(note=>`<aside class="atlas-source-note"><strong>Quellenhinweis</strong><p>${h(note.text||note.note||note.message||'')}</p>${sourceEvidenceHTML(graph,note)}</aside>`).join('');
  const previousScroll=this.footer.scrollTop,sameSelection=this.footer.dataset.selectedId===this.selected;
  const openDetails=[...this.footer.querySelectorAll("details")].map(details=>details.open);
  const definitionEvidence=this.scheme==='capri'&&n.table&&graph?.sources?.['annex-table'+n.table]?sourceEvidenceHTML(graph,{source_refs:['annex-table'+n.table],source_locator:`Table ${n.table}: ${n.namespace||''} / ${n.code}`}):'';
  this.footer.innerHTML=`<div class="atlas-inspector-kicker">${context?.mode==='overview'?'Auswahl im Atlas':'Aktive Auswahl'}${context?.mode==='compare'?' · Vergleich':''}</div>${pathHTML}<div class="taxonomy-selected-title"><strong lang="${this.language}"><span class="atlas-selected-symbol" aria-hidden="true">◆</span> ${h([this.code(n),this.label(n)].filter(Boolean).join(' · '))}</strong>${n.namespace?`<code class="taxonomy-namespace">${h(n.namespace)}</code>`:''}<span>${n.kind==='unverified_group'?'Ungeprüfter Zwischenknoten':n.kind==='class'?'Klasse':'Struktur- oder Abschnittsknoten'}</span></div><code class="atlas-qualified-id" title="Stabile qualifizierte Definition">${h(n.id)}</code>${description}${all}${n.source_note?`<p class="tax-warning">${h(n.source_note)}</p>`:''}${n.label_note?`<p class="tax-warning">${h(n.label_note)}</p>`:''}${notesHTML}<section class="atlas-assignment"><h3>Aussagen zur Maßnahme</h3><p>${matches.length?`${matches.length} erfasste Aussage${matches.length===1?'':'n'} in dieser Maßnahme`:n.kind==='class'?'Keine Aussage dieser Maßnahme erfasst.':'Dieser Strukturknoten ist keine Maßnahmenzuordnung.'}</p><div class="taxonomy-evidence-controls">${matches.length?`<label><span>Beleg</span><select class="taxonomy-evidence">${matches.map((d,i)=>`<option value="${i}" ${d.fieldId===this.assignmentField?'selected':''}>${h(d.label||d.fieldId)}</option>`).join('')}</select></label><button type="button" data-tax-action="requirement">Zur Auflage</button><button type="button" data-tax-action="pdf">PDF-Beleg</button><button type="button" data-tax-action="json">{ } JSON</button>`:''}</div>${assignedHTML}</section><section class="atlas-definition-source"><h3>Quelle der Taxonomiedefinition</h3>${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source?.title||'Originaldokumentation')} ↗</a>`:''}${n.pages?.length?`<small>PDF-Seite ${h(n.pages.join(', '))}</small>`:''}${definitionEvidence}</section>${otherHTML}${['capri','eurostat_animals'].includes(this.scheme)?`<section class="atlas-relationship-section"><h3>Belegte Beziehungen</h3>${capriRelationsHTML(this.index,this.selected,{label:node=>this.label(node),interactive:depth||animal})}</section>`:''}${peerHTML}`;
  const statementTarget=matches.find(item=>item.fieldId===this.assignmentField)||matches[0];
  const statementContext=statementTarget?.context||statementTarget?.animalContext||{},statementText=statementTarget?.contextText;
  if(statementTarget&&statementText){
   const review=statementContext.review||{};
   const status=[CONTEXT_MAPPING_LABELS[statementContext.mapping_status],CONTEXT_SOURCE_REVIEW_LABELS[review.source],CONTEXT_TAXONOMY_REVIEW_LABELS[review.taxonomy],CONTEXT_HUMAN_REVIEW_LABELS[review.human]].filter(Boolean);
   this.footer.querySelector('.atlas-assignment').insertAdjacentHTML('beforeend',`<aside class="animal-assertion-context classification-assertion-context"><strong>${h(statementContext.mention||'Kontext der ausgewählten Aussage')}</strong><p>${h(statementText)}</p><p>${h(status.join(' · '))}</p>${statementContext.qualification?`<p>${h(statementContext.qualification)}</p>`:''}</aside>`);
  }
  if(animal){
   const count=this.callbacks.counts?.(this.scheme,n.id);
   if(n.kind==='class'&&Number.isFinite(count))this.footer.querySelector('.taxonomy-selected-title').insertAdjacentHTML('afterend',`<p class="animal-class-total">${count} ${this.language==='en'?'measures with direct class assignment':'Maßnahmen mit direkter Klassenzuordnung'} · ${h(this.index.tree.taxonomy_version||this.index.tree.version||'')}</p>`);
   if(n.definition_note||n.mapping_rule||n.required_evidence?.length){
    const names={sheep:'Schaf',goat:'Ziege',female:'weiblich',male:'männlich',breeding:'Zucht',bovine:'Rind',cattle:'Rind',dairy:'Milchproduktion',age:'Altersgruppe',production:'Produktionszweck',sex:'Geschlecht',Bos_taurus:'Hausrind (Bos taurus)',age_12_months_or_less:'höchstens 12 Monate alt',age_at_least_1_year_and_less_than_2_years:'mindestens 1 und unter 2 Jahre alt',age_less_than_1_year:'unter 1 Jahr alt',age_less_than_8_months:'unter 8 Monate alt',bovine_animals:'Rinder einschließlich Büffel',domestic_chicken:'Haushuhn',domestic_swine:'Hausschwein',has_calved:'hat bereits gekalbt',hive_reporting_unit:'Zähleinheit Bienenstock',laying_production:'Eiererzeugung',live_weight_at_least_50_kg:'mindestens 50 kg Lebendgewicht',managed_honey_bee_colonies:'gehaltene Honigbienenvölker',mated_for_first_time:'erstmals gedeckt',principally_dairy_production:'überwiegend Milcherzeugung',put_to_ram:'dem Zuchtbock zugeführt',suckler_production:'Mutterkuhhaltung',has_kidded:'hat bereits gezickelt',put_to_ram_or_has_lambed:'dem Zuchtbock zugeführt oder bereits abgelammt',breeding_including_previously_lambed_or_cull_ewes:'Zuchtgruppe einschließlich bereits abgelammter oder ausgemusterter Mutterschafe'};
    this.footer.querySelector('.atlas-assignment').insertAdjacentHTML('beforebegin',`<aside class="animal-definition-rule">${n.definition_note?`<strong>Definition und Abgrenzung</strong><p>${h(n.definition_note)}</p>`:''}${n.mapping_rule?`<strong>Lokale Zuordnungsregel</strong><p>${h(n.mapping_rule)}</p>`:''}${n.required_evidence?.length?`<strong>Gemeinsam zu belegende Merkmale</strong><p>${h(n.required_evidence.map(value=>names[value]||value).join(' + '))}</p>`:''}</aside>`);
   }
   if(this.index.tree.scope_note)this.footer.insertAdjacentHTML('beforeend',`<aside class="animal-scope-note"><strong>Geltungsbereich der Codeliste</strong><p>${h(this.index.tree.scope_note)}</p></aside>`);
   if(n.id==='eurostat:animals:A0011')this.footer.insertAdjacentHTML('beforeend','<p class="animal-illustration-note">Sammelgruppe. Einzelne Arten werden ausschließlich über belegte Mitgliedschaften gezeigt. Programmspezifische Raufutterfresserdefinitionen stehen am jeweiligen Maßnahmenbeleg.</p>');
  }
  this.currentIllustrations=taxonomyIllustrations(n.id,this.index);
  if(this.currentIllustrations.length&&this.animalPreferences.models){
   const models=this.currentIllustrations.slice(0,4),caption=(this.language==='en'?'Illustration for ':'Illustration zu ')+this.label(n);
   const waiting=this.language==='en'?'Loading 3D illustration …':'3D-Illustration wird geladen …';
   this.footer.querySelector('.taxonomy-selected-title').insertAdjacentHTML('afterend',`<div class="animal-inspector-models taxonomy-inspector-models" role="img" aria-label="${h(caption)}">${models.map(model=>`<span class="animal-model-slot${model.recipe?' is-composition':''}" data-animal-preview="${h(model.asset)}">${model.recipe?`<span class="taxonomy-model-loading">${h(waiting)}</span>`:`<img src="${h(animalAssetPath(model,{preview:true}))}" alt="">`}</span>`).join('')}</div>`);
   this.footer.querySelector('.taxonomy-inspector-models').insertAdjacentHTML('afterend',illustrationLegendHTML(n.id,this.index,this.language));
  }
  this.footer.insertAdjacentHTML('beforeend',illustrationCreditsHTML(n.id,this.index,this.language));
  if(depth&&context?.panel?.id)this.footer.insertAdjacentHTML('beforeend',overviewCreditsHTML(context.panel.id,this.index,this.language));
  if(originHTML)this.footer.insertAdjacentHTML('afterbegin',originHTML);
  this.footer.dataset.selectedId=this.selected;
  if(sameSelection)[...this.footer.querySelectorAll("details")].forEach((details,i)=>{if(openDetails[i]!==undefined)details.open=openDetails[i];});
  this.footer.scrollTop=sameSelection?previousScroll:0;
  this.updateAnimalPreviews();
 }

 select(id,{navigate=true,center=true,occurrenceId,animate=true,history=true}={}){
  if(!this.index.nodes.has(id))return;
  this.selected=id;
  if(this.dimension==='3d'){this.selected=this.depth?.select(id,{center,occurrenceId,animate,history})||id;this.updateDepthNav();}
  else if(this.scheme==='eurostat_animals'){
   const occurrence=occurrenceForDefinition(this.animalAtlas,id,this.animalPanelId,occurrenceId);
   if(occurrence){
    const changedPanel=this.animalPanelId!==occurrence.panelId;this.animalPanelId=occurrence.panelId;this.animalOccurrenceId=occurrence.id;
    if(changedPanel)this.renderAnimal2D();else{this.positionAnimalNodes();if(center)this.focus();}
   }
  }
  else{
   for(const el of this.stage.querySelectorAll('[data-tax-node]')){const yes=el.dataset.taxNode===id;el.classList.toggle('selected',yes);el.setAttribute('aria-pressed',String(yes));el.tabIndex=yes?0:-1;}
   this.positionNodes();if(center)this.focus();
  }
  this.selection();if(navigate&&this.currentTargets.length)this.navigateTarget(this.currentTargets[0]);
 }
 navigateTarget(target){const detail=target.dashboardTarget||target;this.lastNavigation=detail;this.callbacks.navigate?.(this.measureId,detail);}
 focus(){
  if(this.dimension==='3d'){this.depth?.focus({animate:true});return;}
  const box=this.layout?.boxes.get(this.scheme==='eurostat_animals'?this.animalOccurrenceId:this.selected);if(!box)return;
  const rect=this.viewport.getBoundingClientRect(),k=Math.min(.9,Math.max(.4,(rect.height-40)/box.h));
  this.view={k,x:rect.width/2-(box.x+box.w/2)*k,y:rect.height/2-(box.y+box.h/2)*k};this.transform();
 }
 fit(){if(this.dimension==='3d'){this.depth?.fit();return;}const r=this.viewport.getBoundingClientRect();this.view=fitTransform({x:0,y:0,w:this.layout.width,h:this.layout.height},{w:r.width,h:r.height});this.transform();}
 zoom(factor){if(this.dimension==='3d'){this.depth?.zoom(factor);return;}const r=this.viewport.getBoundingClientRect();this.view=zoomTransform(this.view,{x:r.width/2,y:r.height/2},factor);this.transform();}
 zoomOutput(k){this.el.querySelector('.taxonomy-zoom output').textContent=(k<.01?(k*100).toFixed(1).replace('.',','):Math.round(k*100))+' %';}
 transform(){const {k,x,y}=this.view;this.stage.style.transform=`translate(${x}px, ${y}px) scale(${k})`;this.zoomOutput(k);}

 syncWindowControls(){
  const button=this.el.querySelector('[data-tax-action="maximize"]'),maximized=this.el.classList.contains('is-maximized');
  const label=this.language==='en'?(maximized?'Restore window':'Maximize'):(maximized?'Fenster verkleinern':'Maximieren');
  button.setAttribute('aria-pressed',String(maximized));button.setAttribute('aria-label',label);button.title=label;
  button.textContent=maximized?'❐':'⛶';
 }
 toggleMaximized(){
  this.el.classList.toggle('is-maximized');this.syncWindowControls();
  // ResizeObserver updates the camera aspect without reframing the user's view.
 }
 setModelCutoff(value){
  this.animalPreferences.minPixels=value;saveAnimalDisplayPreference('minPixels',value);
  this.depth?.setAnimalOptions(this.animalPreferences);this.syncControls();
 }
 keydown(e){
  if(e.target.closest('input,select,textarea,a'))return;
  if(this.dimension==='3d'&&e.altKey&&e.key==='ArrowLeft'){e.preventDefault();this.depth?.back();return;}
  if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
   e.preventDefault();
   if(this.dimension==='3d'){
    if((e.ctrlKey||e.metaKey)&&['ArrowUp','ArrowDown'].includes(e.key))this.depth?.cycle(e.key==='ArrowUp'?1:-1);
    else if(this.depth?.navigate(e.key)?.parentChooser)return;
   }else if(e.shiftKey){this.view.x+=e.key==='ArrowLeft'?70:e.key==='ArrowRight'?-70:0;this.view.y+=e.key==='ArrowUp'?70:e.key==='ArrowDown'?-70:0;this.transform();}
   else if(this.scheme==='eurostat_animals'){
    if((e.ctrlKey||e.metaKey)&&['ArrowUp','ArrowDown'].includes(e.key)){
     const panels=this.animalAtlas.panels,at=panels.findIndex(panel=>panel.id===this.animalPanelId);
     this.goAnimalPanel(panels[(at+(e.key==='ArrowUp'?1:-1)+panels.length)%panels.length].id);
    }else{
     const next=navigateAtlas(this.animalAtlas,this.animalOccurrenceId,e.key),occurrence=this.animalAtlas.occurrences.get(next.occurrenceId);
     if(occurrence)this.select(occurrence.definitionId,{occurrenceId:occurrence.id,navigate:false});
    }
   }
   else{
    const node=this.index.nodes.get(this.selected),kids=this.index.children.get(this.selected)||[],siblings=this.index.children.get(node.parent_id)||[],at=siblings.indexOf(this.selected);
    const next=e.key==='ArrowLeft'?node.parent_id:e.key==='ArrowRight'?kids[0]:siblings[at+(e.key==='ArrowUp'?-1:1)];
    if(next)this.select(next);
   }
   this.viewport.focus({preventScroll:true});
  }else if(['+','=','-'].includes(e.key)){e.preventDefault();this.zoom(e.key==='-'?.8:1.25);}
  else if(e.key==='Home'){e.preventDefault();this.focus();}
  else if(this.dimension==='3d'&&e.key.toLowerCase()==='r'&&!e.ctrlKey&&!e.metaKey){e.preventDefault();this.depth?.focus({reset:true,animate:true});}
  else if(this.dimension==='3d'&&e.key.toLowerCase()==='o'&&!e.ctrlKey&&!e.metaKey){e.preventDefault();this.depth?.overview();}
 }

 find(){
  const q=normalise(this.el.querySelector('.taxonomy-find').value);if(!q)return;
  const nodes=[...this.index.nodes.values()],exact=nodes.filter(n=>normalise(n.code)===q||normalise(n.id)===q);
  const matches=exact.length?exact:nodes.filter(n=>normalise(taxonomySearchText(n)).includes(q));
  const status=this.el.querySelector('.taxonomy-search-status');
  if(!matches.length){status.textContent='Keine passende Klasse';this.lastFind=null;return;}
  const at=this.lastFind?.q===q?(this.lastFind.at+1)%matches.length:0;
  this.lastFind={q,at};this.select(matches[at].id,{navigate:false});
  status.textContent=matches.length>1?`${at+1} / ${matches.length} · erneut Finden für nächsten Treffer`:'1 Treffer';
 }

 click(e){
  if(this.suppressClick){e.preventDefault();return;}
  if(e.target.closest('[data-model-cutoff-reset]')){this.setModelCutoff(DEFAULT_MODEL_MIN_PIXELS);return;}
  const animalOption=e.target.closest('[data-tax-animal]');if(animalOption){
   const name=animalOption.dataset.taxAnimal;this.animalPreferences[name]=!this.animalPreferences[name];saveAnimalDisplayPreference(name,this.animalPreferences[name]);
   this.depth?.setAnimalOptions(this.animalPreferences);this.syncControls();if(this.dimension==='2d')this.render2D();else this.selection();return;
  }
  const language=e.target.closest('[data-tax-language]');if(language){this.setLanguage(language.dataset.taxLanguage);return;}
  const dimension=e.target.closest('[data-tax-dimension]');if(dimension){this.setDimension(dimension.dataset.taxDimension);return;}
  const mode=e.target.closest('[data-tax-mode]');if(mode){this.mode=mode.dataset.taxMode;this.syncControls();this.renderNodes();return;}
  const occurrence=e.target.closest('[data-tax-occurrence]');if(occurrence){this.select(occurrence.dataset.taxDefinition,{occurrenceId:occurrence.dataset.taxOccurrence,navigate:false});this.viewport.focus({preventScroll:true});return;}
  const compare=e.target.closest('[data-tax-compare]');if(compare){const show=()=>this.depth?.compare(compare.dataset.taxCompare,{relationId:compare.dataset.taxRelation,occurrenceId:compare.dataset.taxCompareOccurrence});if(this.dimension==='2d')this.setDimension('3d').then(show);else show();return;}
  const follow=e.target.closest('[data-tax-follow]');if(follow){if(this.dimension==='2d')this.select(follow.dataset.taxFollow,{navigate:false});else this.depth?.followRelation(follow.dataset.taxRelation,follow.dataset.taxFollow);this.viewport.focus({preventScroll:true});return;}
  const peer=e.target.closest('[data-tax-peer]');if(peer){this.select(peer.dataset.taxPeer,{navigate:false});this.viewport.focus({preventScroll:true});return;}
  const node=e.target.closest('[data-tax-node]');if(node){this.select(node.dataset.taxNode);this.viewport.focus({preventScroll:true});return;}
  if(e.target===this.viewport)this.viewport.focus({preventScroll:true});
  const action=e.target.closest('[data-tax-action]')?.dataset.taxAction;
  if(action==='close')this.close();else if(action==='maximize')this.toggleMaximized();else if(action==='focus')this.focus();else if(action==='fit')this.fit();else if(action==='plus')this.zoom(1.25);else if(action==='minus')this.zoom(.8);else if(action==='find')this.find();
  else if(action==='reset')this.depth?.focus({reset:true,animate:true});
  else if(action==='overview')this.depth?.overview();
  else if(action==='back')this.depth?.back();
  else if(action==='touch-rotate'){this.touchRotate=!this.touchRotate;e.target.closest('button').setAttribute('aria-pressed',String(this.touchRotate));}
  else if(action==='previous-layer'||action==='next-layer'){
   const direction=action==='next-layer'?1:-1;
   if(this.scheme==='eurostat_animals'&&this.dimension==='2d'){const panels=this.animalAtlas.panels,at=panels.findIndex(panel=>panel.id===this.animalPanelId);this.goAnimalPanel(panels[(at+direction+panels.length)%panels.length].id);}
   else this.depth?.cycle(direction);this.viewport.focus({preventScroll:true});
  }
  else if(['requirement','pdf','json'].includes(action)){
   const target=this.currentTargets[Number(this.el.querySelector('.taxonomy-evidence')?.value)||0];if(!target)return;
   if(action==='requirement')this.navigateTarget(target);
   else if(action==='pdf'){this.callbacks.openPdf?.(target);this.close();}
   else{this.callbacks.openJson?.(target);this.close();}
  }
 }

 destroy(){
  this.previewRequest=(this.previewRequest||0)+1;this.animalPreviews?.dispose();this.animalPreviews=null;
  this.destroyed=true;this.dimensionRequest++;this.resizeObserver?.disconnect();this.abort.abort();
  this.depth?.dispose?.();this.depth=null;this.pointers.clear();this.el.remove();
 }
}
