import {escapeHTML as h} from './model.js';
import {taxonomyIndex,layoutTaxonomy,zoomTransform,fitTransform,safeSourceURL} from './taxonomy-model.js';
import {taxonomyLabel,taxonomySearchText,taxonomyLanguageToggle,getTaxonomyLanguage,setTaxonomyLanguage} from './taxonomy-labels.js';
import {sameCodePeers} from './taxonomy-depth-model.js';
import {TaxonomyDepthView} from './taxonomy-depth-view.js';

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
 constructor(data,{assignments,navigate,resolve,openPdf,openJson,languageChanged}={}){
  this.data=data;this.callbacks={assignments,navigate,resolve,openPdf,openJson,languageChanged};
  this.mode='labels';this.language='de';this.dimension='2d';this.view={k:1,x:0,y:0};this.renderNumber=0;
  this.el=document.createElement('dialog');this.el.className='taxonomy-dialog';this.el.setAttribute('aria-labelledby','taxonomy-title');document.body.append(this.el);
  this.el.innerHTML=`
   <header class="taxonomy-header"><div><span class="eyebrow">Taxonomie erkunden</span><h2 id="taxonomy-title"></h2><div class="taxonomy-measure"></div></div><button type="button" data-tax-action="close" class="taxonomy-close" aria-label="Taxonomiefenster schließen">×</button></header>
   <div class="taxonomy-toolbar">
    <div class="taxonomy-modes" role="group" aria-label="Informationsumfang">${modes.map(([id,label])=>`<button type="button" data-tax-mode="${id}" aria-pressed="${id==='labels'}">${label}</button>`).join('')}</div>
    <div class="taxonomy-language-container"></div>
    <div class="taxonomy-dimensions" role="group" aria-label="Räumliche Darstellung"><button type="button" data-tax-dimension="2d" aria-pressed="true">2D</button><button type="button" data-tax-dimension="3d" aria-pressed="false">3D</button></div>
    <label class="taxonomy-find-label"><span class="sr-only">Code oder Label im Diagramm finden</span><input type="search" class="taxonomy-find" placeholder="Code / Label · Deutsch & English …"></label><button type="button" data-tax-action="find">Finden</button><span class="taxonomy-search-status" role="status"></span>
    <div class="taxonomy-zoom"><button type="button" data-tax-action="minus" aria-label="Verkleinern">−</button><output>100 %</output><button type="button" data-tax-action="plus" aria-label="Vergrößern">+</button><button type="button" data-tax-action="focus">Aktive Klasse</button><button type="button" data-tax-action="fit">Alles einpassen</button><button type="button" data-tax-action="reset" title="Kamera wieder von vorn ausrichten">Ansicht zurücksetzen</button></div>
   </div>
   <div class="taxonomy-depth-nav" hidden></div>
   <div class="taxonomy-legend"><span class="taxonomy-key selected">Aktive Klasse</span><span class="taxonomy-key assigned">Dieser Maßnahme ebenfalls zugeordnet</span><span class="taxonomy-hint"></span></div>
   <div class="taxonomy-viewport" tabindex="0" role="region" aria-label="Zoombares Taxonomiediagramm" aria-describedby="taxonomy-controls-help"><div class="taxonomy-stage"><svg class="taxonomy-edges" aria-hidden="true"></svg><div class="taxonomy-nodes"></div></div></div>
   <details class="taxonomy-help"><summary>Bedienung & Orientierung</summary><div id="taxonomy-controls-help"></div></details>
   <section class="taxonomy-selection" aria-live="polite"></section>
   <details class="taxonomy-provenance"><summary>Herkunft und Lesart des Diagramms</summary><div></div></details>`;
  this.viewport=this.el.querySelector('.taxonomy-viewport');this.stage=this.el.querySelector('.taxonomy-stage');this.footer=this.el.querySelector('.taxonomy-selection');
  this.depth=new TaxonomyDepthView(this.viewport,{nodeHTML:n=>this.nodeHTML(n),label:n=>this.label(n),code:n=>this.code(n),onSelect:(id,options)=>this.select(id,options),onCamera:v=>this.zoomOutput(v.k)});
  this.el.addEventListener('cancel',()=>this.afterClose());
  this.el.addEventListener('click',e=>this.click(e));
  this.el.addEventListener('change',e=>{
   if(e.target.matches('[data-tax-layer-select]')){this.depth.goToLayer(e.target.value);this.viewport.focus({preventScroll:true});}
   else if(e.target.matches('.taxonomy-evidence')){const target=this.currentTargets?.[Number(e.target.value)];if(target)this.assignmentField=target.fieldId;}
  });
  this.el.querySelector('.taxonomy-find').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();this.find();}});
  this.viewport.addEventListener('wheel',e=>{
   e.preventDefault();const r=this.viewport.getBoundingClientRect(),pointer={x:e.clientX-r.left,y:e.clientY-r.top};
   const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?r.height:1),factor=Math.exp(-Math.max(-600,Math.min(600,delta))*.0015);
   if(this.dimension==='3d')this.depth.zoom(factor,pointer);
   else{this.view=zoomTransform(this.view,pointer,factor);this.transform();}
  },{passive:false});
  this.viewport.addEventListener('pointerdown',e=>{
   if(e.target.closest('a,input,select')||(this.dimension==='2d'&&e.button!==0)||![0,1,2].includes(e.button))return;
   const rotate=this.dimension==='3d'&&(e.button!==0||e.altKey||e.shiftKey);
   if(e.button!==0||rotate)e.preventDefault();
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,view:{...(this.dimension==='3d'?this.depth.camera:this.view)},moved:false,rotate};
   // Capture on the target preserves a genuine node click when no drag occurs.
   e.target.setPointerCapture?.(e.pointerId);this.viewport.classList.add(rotate?'rotating':'grabbing');
  });
  this.viewport.addEventListener('pointermove',e=>{
   const d=this.drag;if(!d||e.pointerId!==d.id)return;
   const dx=e.clientX-d.x,dy=e.clientY-d.y;if(Math.hypot(dx,dy)>4)d.moved=true;
   if(!d.moved)return;
   if(this.dimension==='3d')this.depth.drag(d.view,dx,dy,d.rotate);
   else{this.view={...d.view,x:d.view.x+dx,y:d.view.y+dy};this.transform();}
  });
  const end=()=>{
   if(!this.drag)return;this.suppressClick=this.drag.moved||this.drag.rotate;this.drag=null;
   this.viewport.classList.remove('grabbing','rotating');
   if(this.suppressClick){this.viewport.focus({preventScroll:true});setTimeout(()=>{this.suppressClick=false;},0);}
  };
  this.viewport.addEventListener('pointerup',end);this.viewport.addEventListener('pointercancel',end);
  this.viewport.addEventListener('contextmenu',e=>{if(this.dimension==='3d')e.preventDefault();});
  this.viewport.addEventListener('keydown',e=>this.keydown(e));
  this.resizeObserver=typeof ResizeObserver!=='undefined'?new ResizeObserver(()=>{
   if(!this.el.open)return;
   if(this.dimension==='3d')this.depth.focus();else if(this.layout)this.focus();
  }):null;
  this.resizeObserver?.observe(this.viewport);
 }

 label(node){return taxonomyLabel(node,this.language);}
 code(node){return this.language==='en'&&node.kind==='group'&&/^Tabelle \d/.test(node.code||'')?node.code.replace('Tabelle','Table'):node.code||'';}

 open({scheme,id,measureId,fieldId,trigger}={}){
  this.index=taxonomyIndex(this.data.taxonomies,scheme);if(!this.index)throw new Error('Taxonomie ist nicht im Katalog vorhanden.');
  this.scheme=scheme;this.language=getTaxonomyLanguage(scheme);this.measureId=measureId||'';
  this.selected=this.index.nodes.has(id)?id:this.index.tree.root;this.assignmentField=fieldId;
  this.trigger=trigger||document.activeElement;this.lastNavigation=null;this.lastFind=null;
  this.assigned=this.callbacks.assignments?.(this.measureId,scheme)||new Map();
  this.el.querySelector('.taxonomy-language-container').innerHTML=taxonomyLanguageToggle(scheme,this.language);
  const m=this.data.byId.get(this.measureId);
  this.el.querySelector('.taxonomy-measure').textContent=m?`${m.code||'Ohne Code'} · ${m.title} · ${m.edition||''}`:'Ohne Maßnahmenkontext';
  const source=this.index.source,url=safeSourceURL(source?.url);
  this.el.querySelector('.taxonomy-provenance > div').innerHTML=`<p>${h(this.index.tree.note||'')}</p><p>Die Sprachwahl betrifft die Klassenbezeichnungen. Deutsche Projektübersetzungen und englische Quellenbezeichnungen sind getrennt gespeichert. Längere Originalbeschreibungen werden mit ihrer Quellsprache angezeigt.</p><p>${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source?.title||'Originalquelle')}</a>`:''}${source?.license?' · '+h(source.license):''}</p><p>${h(source?.attribution||source?.origin||'')} ${h(source?.changes||'')}</p>`;
  this.el.querySelector('.taxonomy-find').value='';this.el.querySelector('.taxonomy-search-status').textContent='';
  this.depth.setIndex(this.index,this.selected);
  if(!this.el.open)this.el.showModal();
  this.setDimension(readDimension(scheme),{persist:false});
  this.el.querySelector('[data-tax-action="close"]').focus({preventScroll:true});
 }

 close(){this.el.close();this.afterClose();}
 afterClose(){
  this.depth.hide();this.drag=null;this.viewport.classList.remove('grabbing','rotating');
  if(this.lastNavigation)this.callbacks.navigate?.(this.measureId,this.lastNavigation);
  if(this.trigger?.isConnected)this.trigger.focus({preventScroll:true});
 }

 syncControls(){
  this.el.querySelector('#taxonomy-title').textContent=this.label(this.index.tree);
  this.el.querySelector('#taxonomy-title').lang=this.language;
  for(const b of this.el.querySelectorAll('[data-tax-language]'))b.setAttribute('aria-pressed',String(b.dataset.taxLanguage===this.language));
  for(const b of this.el.querySelectorAll('[data-tax-dimension]'))b.setAttribute('aria-pressed',String(b.dataset.taxDimension===this.dimension));
  for(const b of this.el.querySelectorAll('[data-tax-mode]'))b.setAttribute('aria-pressed',String(b.dataset.taxMode===this.mode));
  this.el.querySelector('.taxonomy-dimensions').hidden=this.scheme==='jrc_csp';
  this.el.querySelector('[data-tax-action="fit"]').textContent=this.dimension==='3d'?'Ebene einpassen':'Alles einpassen';
  this.el.querySelector('[data-tax-action="reset"]').hidden=this.dimension!=='3d';
  this.el.querySelector('.taxonomy-hint').textContent=this.dimension==='3d'?'Ziehen: Verschieben · Mausrad: Zoom · Alt + Ziehen: Drehen · Strg + ↑/↓: Ebene wechseln':'Ziehen: Verschieben · Mausrad: Zoom · Pfeiltasten: Klassen wählen';
  this.el.querySelector('#taxonomy-controls-help').innerHTML=this.dimension==='3d'?`<p><strong>Linke Maustaste + Ziehen</strong> verschiebt die Ansicht, das <strong>Mausrad</strong> zoomt. <strong>Alt + Ziehen</strong>, <strong>Umschalt + Ziehen</strong> oder Ziehen mit der <strong>rechten/mittleren Maustaste</strong> dreht die Ansicht.</p><p>Nach einem Klick ins Diagramm: <strong>↑ / ↓</strong> wählen benachbarte Klassen, <strong>← / →</strong> führen zum übergeordneten Knoten bzw. zu einem Kind. Bei CAPRI folgen die Pfeile zunächst den Karten im Raster. <strong>Strg + ↑ / ↓</strong> wechselt zyklisch zur nächsten/vorherigen Ebene. <strong>Home</strong> zentriert die Auswahl, <strong>R</strong> setzt die Kamera zurück, <strong>Esc</strong> schließt das Fenster.</p><p>${this.scheme==='jrc'?'Eine Tiefenebene enthält einen vollständigen Abschnitt (Section), etwa Bodenbewirtschaftung SX. Seine Klassen der Stufen 1, 2 und 3 stehen in drei Spalten auf dieser Ebene. Die nächsten Ebenen werden im Hintergrund ausgeblendet.':'Jede Tiefenebene zeigt eine eigene CAPRI-Tabelle bzw. einen Namensraum. Umrahmungen zeigen die dokumentierten Gruppen. Bei mehrfach vorkommenden Kürzeln führen die Verweise unter dem Diagramm zu den jeweiligen Definitionen.'}</p>`:'<p><strong>Ziehen</strong> verschiebt das Diagramm, das <strong>Mausrad</strong> zoomt um den Mauszeiger. <strong>↑ / ↓</strong> wählen Geschwisterklassen, <strong>←</strong> den übergeordneten Knoten und <strong>→</strong> ein Kind. Mit <strong>Umschalt + Pfeiltasten</strong> lässt sich die Ansicht verschieben. <strong>Home</strong> zentriert die Auswahl, <strong>Esc</strong> schließt das Fenster.</p>';
 }

 setDimension(dimension,{persist=true}={}){
  this.dimension=this.scheme==='jrc_csp'?'2d':dimension==='3d'?'3d':'2d';
  if(persist&&this.scheme!=='jrc_csp')try{globalThis.localStorage?.setItem(dimensionKey(this.scheme),this.dimension);}catch{/* Keep this session's choice. */}
  const depth=this.dimension==='3d';this.viewport.classList.toggle('is-depth',depth);this.stage.hidden=depth;
  this.el.querySelector('.taxonomy-depth-nav').hidden=!depth;
  if(depth){this.selected=this.depth.show(this.selected)||this.selected;this.updateDepthNav();this.selection();}
  else{this.depth.hide();this.render2D();}
  this.syncControls();
 }

 setLanguage(language){
  this.language=setTaxonomyLanguage(this.scheme,language);this.syncControls();
  this.renderNodes();this.callbacks.languageChanged?.(this.scheme,this.language);
 }

 nodeHTML(n){
  const label=this.label(n),metadata=this.mode==='all',selected=n.id===this.selected,assigned=this.assigned.has(n.id),parts=[];
  if(this.mode!=='labels'&&n.description)parts.push(`<div class="tax-description" lang="${h(n.description_language||'en')}"><span class="tax-meta-label" lang="de">Originalbeschreibung · ${n.description_language==='de'?'Deutsch':'Englisch'}${n.description_kind==='source_excerpt'?' · Auszug':''}</span>${h(n.description)}</div>`);
  if(this.mode!=='labels'&&n.kind==='class'&&!n.description)parts.push('<div class="tax-no-description">Kein gesonderter Beschreibungstext in der eingebundenen Quelle.</div>');
  if(metadata){
   if(n.original_label&&n.original_label!==label)parts.push(`<div><span class="tax-meta-label">Originalbezeichnung</span>${h(n.original_label)}</div>`);
   if(n.namespace)parts.push(`<div><span class="tax-meta-label">Namensraum</span>${h(n.namespace)} · Tabelle ${h(n.table)}</div>`);
   if(n.aliases?.length)parts.push(`<div><span class="tax-meta-label">Aliase · Institut</span>${n.aliases.map(a=>h(a)).join(' · ')}</div>`);
   if(n.action_aliases?.length)parts.push(`<div><span class="tax-meta-label">Tätigkeitswörter · Institut</span>${n.action_aliases.map(a=>h(a)).join(' · ')}</div>`);
   if(n.members?.length)parts.push(`<div><span class="tax-meta-label">Dokumentierte Mengenmitglieder</span>${n.members.map(a=>h(a)).join(', ')}</div>`);
   if(n.regio_crosswalk?.length)parts.push(`<div><span class="tax-meta-label">REGIO-Querverweise · keine Unterklassen</span>${n.regio_crosswalk.map(a=>h(a)).join(', ')}</div>`);
   if(n.source_note)parts.push(`<div class="tax-warning">${h(n.source_note)}</div>`);
   if(n.label_note)parts.push(`<div class="tax-warning">${h(n.label_note)}</div>`);
   if(n.pages?.length)parts.push(`<div><span class="tax-meta-label">Physische PDF-Seite</span>${h(n.pages.join(', '))}</div>`);
  }
  return `<button type="button" class="taxonomy-node${selected?' selected':''}${assigned?' assigned':''}${n.kind==='class'?'':' structural'}${n.kind==='unverified_group'?' unverified':''}" data-tax-node="${h(n.id)}" tabindex="${selected?0:-1}" aria-pressed="${selected}" aria-label="${h([this.code(n),label,assigned?'Der Maßnahme zugeordnet':''].filter(Boolean).join(' · '))}"><div class="taxonomy-node-title"><strong>${h(this.code(n))}</strong><span lang="${this.language}">${h(label)}</span>${assigned?'<i aria-label="Zugeordnet">●</i>':''}</div>${parts.length?`<div class="taxonomy-node-details">${parts.join('')}</div>`:''}</button>`;
 }

 renderNodes(){
  this.renderNumber++;
  if(this.dimension==='3d'){this.depth.render({rebuild:true});this.depth.focus();this.updateDepthNav();this.selection();}
  else this.render2D();
 }

 render2D(){
  const root=this.stage.querySelector('.taxonomy-nodes');root.innerHTML=this.index.tree.nodes.map(n=>this.nodeHTML(n)).join('');
  this.heights=new Map([...root.children].map(el=>[el.dataset.taxNode,el.offsetHeight]));
  this.positionNodes();this.selection();this.focus();
 }

 positionNodes(){
  const root=this.stage.querySelector('.taxonomy-nodes');this.layout=layoutTaxonomy(this.index,this.heights,{focusId:this.selected});
  for(const el of root.children){const b=this.layout.boxes.get(el.dataset.taxNode);el.style.left=b.x+'px';el.style.top=b.y+'px';}
  this.stage.style.width=this.layout.width+'px';this.stage.style.height=this.layout.height+'px';
  const svg=this.stage.querySelector('.taxonomy-edges');svg.setAttribute('width',this.layout.width);svg.setAttribute('height',this.layout.height);
  svg.innerHTML=[...this.layout.boxes.values()].filter(b=>b.parent_id).map(b=>{
   const a=this.layout.boxes.get(b.parent_id),x=a.x+a.w,y=a.y+a.h/2,x2=b.x,y2=b.y+b.h/2,mid=(x+x2)/2,edge=this.index.nodes.get(b.id).edge_kind;
   return `<path class="${edge==='subclass'?'':'organisational'}" d="M${x} ${y} C${mid} ${y} ${mid} ${y2} ${x2} ${y2}"/>`;
  }).join('');
 }

 updateDepthNav(){
  if(this.dimension!=='3d'||!this.depth.current)return;
  const {current,layers}=this.depth,section=this.index.nodes.get(current.sectionId),root=this.index.nodes.get(current.rootId),at=layers.findIndex(layer=>layer.id===current.id);
  let options='';
  for(const layer of layers){
   const node=this.index.nodes.get(layer.rootId);
   options+=`<option value="${h(layer.id)}" ${layer.id===current.id?'selected':''}>${h([this.code(node),this.label(node),layer.namespace].filter(Boolean).join(' · '))} (${layer.nodeIds.filter(id=>this.index.nodes.get(id)?.kind==='class').length})</option>`;
  }
  this.el.querySelector('.taxonomy-depth-nav').innerHTML=`<div class="taxonomy-depth-context"><span class="taxonomy-depth-badge">${this.scheme==='jrc'?'SECTION':'CAPRI · TABELLE '+h(current.table||'')}</span><span lang="${this.language}">${h(this.scheme==='jrc'?'Tier 1 · Tier 2 · Tier 3':current.namespace||'')}</span><strong lang="${this.language}">${h([this.code(root),this.label(root)].filter(Boolean).join(' · '))}</strong></div><div class="taxonomy-depth-navigation"><button type="button" data-tax-action="previous-layer" title="Vorherige Ebene · Strg + Pfeil nach unten" aria-label="Vorherige Tiefenebene">↓</button><label><span class="sr-only">${this.scheme==='jrc'?'JRC-Abschnitt (Section)':'CAPRI-Tabelle'} auswählen</span><select data-tax-layer-select lang="${this.language}">${options}</select></label><output aria-label="Position in der zyklischen Ebenenfolge">${at+1} / ${layers.length} <span aria-hidden="true">↻</span></output><button type="button" data-tax-action="next-layer" title="Nächste Ebene · Strg + Pfeil nach oben" aria-label="Nächste Tiefenebene">↑</button></div>`;
 }

 selection(){
  const n=this.index.nodes.get(this.selected);if(!n)return;
  const matches=this.assigned.get(this.selected)||[];this.currentTargets=matches;
  const source=this.data.taxonomies.sources[n.source||this.index.tree.source];let url=safeSourceURL(source?.url);if(n.pages?.length&&url.includes('.pdf'))url+='#page='+n.pages[0];
  const peers=this.scheme==='capri'?sameCodePeers(this.index,this.selected):[];
  const peerHTML=peers.length?`<div class="taxonomy-peers"><span>Dasselbe Kürzel in anderen Tabellen <small>· Jede Verknüpfung zeigt die dortige Definition.</small></span><div>${peers.map(peer=>`<button type="button" data-tax-peer="${h(peer.id)}" title="${h(peer.id)}"><small>${h(this.label(this.index.nodes.get('capri:table:'+peer.namespace))||peer.namespace)}</small><span lang="${this.language}"><b>${h(peer.code)}</b> · ${h(this.label(peer))}</span>${this.assigned.has(peer.id)?'<i aria-label="Dieser Maßnahme zugeordnet">●</i>':''}</button>`).join('')}</div></div>`:'';
  this.footer.innerHTML=`<div class="taxonomy-selected-title"><strong lang="${this.language}">${h([this.code(n),this.label(n)].filter(Boolean).join(' · '))}</strong>${n.namespace?`<code class="taxonomy-namespace">${h(n.namespace)}</code>`:''}<span>${matches.length?`${matches.length} belegte Zuordnung${matches.length===1?'':'en'} in dieser Maßnahme`:n.kind==='class'?'Dieser Maßnahme nicht zugeordnet':'Ordnungs-/Abschnittsknoten'}</span></div><div class="taxonomy-evidence-controls">${matches.length?`<label><span>Beleg</span><select class="taxonomy-evidence">${matches.map((d,i)=>`<option value="${i}" ${d.fieldId===this.assignmentField?'selected':''}>${h(d.label||d.fieldId)}</option>`).join('')}</select></label><button type="button" data-tax-action="requirement">Zur Auflage</button><button type="button" data-tax-action="pdf">PDF</button><button type="button" data-tax-action="json">{ } JSON</button>`:''}${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">Originaldokumentation ↗</a>`:''}</div>${peerHTML}${n.source_note?`<p class="tax-warning">${h(n.source_note)}</p>`:''}${n.label_note?`<p class="tax-warning">${h(n.label_note)}</p>`:''}`;
 }

 select(id,{navigate=true,center=true}={}){
  if(!this.index.nodes.has(id))return;
  this.selected=id;
  if(this.dimension==='3d'){this.selected=this.depth.select(id,{center})||id;this.updateDepthNav();}
  else{
   for(const el of this.stage.querySelectorAll('[data-tax-node]')){const yes=el.dataset.taxNode===id;el.classList.toggle('selected',yes);el.setAttribute('aria-pressed',String(yes));el.tabIndex=yes?0:-1;}
   this.positionNodes();if(center)this.focus();
  }
  this.selection();if(navigate&&this.currentTargets.length)this.navigateTarget(this.currentTargets[0]);
 }
 navigateTarget(target){const detail=target.dashboardTarget||target;this.lastNavigation=detail;this.callbacks.navigate?.(this.measureId,detail);}
 focus(){
  if(this.dimension==='3d'){this.depth.focus();return;}
  const box=this.layout?.boxes.get(this.selected);if(!box)return;
  const rect=this.viewport.getBoundingClientRect(),k=Math.min(.9,Math.max(.4,(rect.height-40)/box.h));
  this.view={k,x:rect.width/2-(box.x+box.w/2)*k,y:rect.height/2-(box.y+box.h/2)*k};this.transform();
 }
 fit(){if(this.dimension==='3d'){this.depth.fit();return;}const r=this.viewport.getBoundingClientRect();this.view=fitTransform({x:0,y:0,w:this.layout.width,h:this.layout.height},{w:r.width,h:r.height});this.transform();}
 zoom(factor){if(this.dimension==='3d'){this.depth.zoom(factor);return;}const r=this.viewport.getBoundingClientRect();this.view=zoomTransform(this.view,{x:r.width/2,y:r.height/2},factor);this.transform();}
 zoomOutput(k){this.el.querySelector('.taxonomy-zoom output').textContent=(k<.01?(k*100).toFixed(1).replace('.',','):Math.round(k*100))+' %';}
 transform(){const {k,x,y}=this.view;this.stage.style.transform=`translate(${x}px, ${y}px) scale(${k})`;this.zoomOutput(k);}

 keydown(e){
  if(e.target.closest('input,select,textarea,a'))return;
  if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
   e.preventDefault();
   if(this.dimension==='3d'){
    if((e.ctrlKey||e.metaKey)&&['ArrowUp','ArrowDown'].includes(e.key))this.depth.cycle(e.key==='ArrowUp'?1:-1);
    else this.depth.navigate(e.key);
   }else if(e.shiftKey){this.view.x+=e.key==='ArrowLeft'?70:e.key==='ArrowRight'?-70:0;this.view.y+=e.key==='ArrowUp'?70:e.key==='ArrowDown'?-70:0;this.transform();}
   else{
    const node=this.index.nodes.get(this.selected),kids=this.index.children.get(this.selected)||[],siblings=this.index.children.get(node.parent_id)||[],at=siblings.indexOf(this.selected);
    const next=e.key==='ArrowLeft'?node.parent_id:e.key==='ArrowRight'?kids[0]:siblings[at+(e.key==='ArrowUp'?-1:1)];
    if(next)this.select(next);
   }
   this.viewport.focus({preventScroll:true});
  }else if(['+','=','-'].includes(e.key)){e.preventDefault();this.zoom(e.key==='-'?.8:1.25);}
  else if(e.key==='Home'){e.preventDefault();this.focus();}
  else if(this.dimension==='3d'&&e.key.toLowerCase()==='r'&&!e.ctrlKey&&!e.metaKey){e.preventDefault();this.depth.focus({reset:true});}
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
  const language=e.target.closest('[data-tax-language]');if(language){this.setLanguage(language.dataset.taxLanguage);return;}
  const dimension=e.target.closest('[data-tax-dimension]');if(dimension){this.setDimension(dimension.dataset.taxDimension);return;}
  const mode=e.target.closest('[data-tax-mode]');if(mode){this.mode=mode.dataset.taxMode;this.syncControls();this.renderNodes();return;}
  const peer=e.target.closest('[data-tax-peer]');if(peer){this.select(peer.dataset.taxPeer,{navigate:false});this.viewport.focus({preventScroll:true});return;}
  const node=e.target.closest('[data-tax-node]');if(node){this.select(node.dataset.taxNode);this.viewport.focus({preventScroll:true});return;}
  if(e.target===this.viewport)this.viewport.focus({preventScroll:true});
  const action=e.target.closest('[data-tax-action]')?.dataset.taxAction;
  if(action==='close')this.close();else if(action==='focus')this.focus();else if(action==='fit')this.fit();else if(action==='plus')this.zoom(1.25);else if(action==='minus')this.zoom(.8);else if(action==='find')this.find();
  else if(action==='reset')this.depth.focus({reset:true});
  else if(action==='previous-layer'||action==='next-layer'){this.depth.cycle(action==='next-layer'?1:-1);this.viewport.focus({preventScroll:true});}
  else if(['requirement','pdf','json'].includes(action)){
   const target=this.currentTargets[Number(this.el.querySelector('.taxonomy-evidence')?.value)||0];if(!target)return;
   if(action==='requirement')this.navigateTarget(target);
   else if(action==='pdf'){this.callbacks.openPdf?.(target);this.close();}
   else{this.callbacks.openJson?.(target);this.close();}
  }
 }
}
