import {escapeHTML as h} from './model.js';
import {taxonomyIndex,layoutTaxonomy,zoomTransform,fitTransform,safeSourceURL} from './taxonomy-model.js';
const modes=[['labels','Codes & Labels'],['descriptions','Mit Beschreibungen'],['all','Alle Informationen']];
const glyph='<svg viewBox="0 0 24 24" class="icon" aria-hidden="true"><path d="M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4M6 16v-4h12v4"/></svg>';
export {glyph as hierarchyGlyph};
export class TaxonomyDialog{
 constructor(data,{assignments,navigate,resolve,openPdf,openJson}={}){
  this.data=data;this.callbacks={assignments,navigate,resolve,openPdf,openJson};this.mode='labels';this.view={k:1,x:0,y:0};this.renderNumber=0;
  this.el=document.createElement('dialog');this.el.className='taxonomy-dialog';this.el.setAttribute('aria-labelledby','taxonomy-title');document.body.append(this.el);
  this.el.innerHTML=`<header class="taxonomy-header"><div><span class="eyebrow">Taxonomie erkunden</span><h2 id="taxonomy-title"></h2><div class="taxonomy-measure"></div></div><button type="button" data-tax-action="close" class="taxonomy-close" aria-label="Taxonomiefenster schließen">×</button></header><div class="taxonomy-toolbar"><div class="taxonomy-modes" role="group" aria-label="Informationsumfang">${modes.map(([id,label])=>`<button data-tax-mode="${id}" aria-pressed="${id==='labels'}">${label}</button>`).join('')}</div><label class="taxonomy-find-label"><span class="sr-only">Code oder Label im Diagramm finden</span><input type="search" class="taxonomy-find" placeholder="Code / Label im Diagramm …"></label><button data-tax-action="find">Finden</button><div class="taxonomy-zoom"><button data-tax-action="minus" aria-label="Verkleinern">−</button><output>100 %</output><button data-tax-action="plus" aria-label="Vergrößern">+</button><button data-tax-action="focus">Aktive Klasse</button><button data-tax-action="fit">Alles einpassen</button></div></div><div class="taxonomy-legend"><span class="taxonomy-key selected">Aktiv · pulsierend</span><span class="taxonomy-key assigned">Dieser Maßnahme ebenfalls zugeordnet</span><span class="taxonomy-hint">Mausrad: Zoom · Ziehen: Verschieben · Pfeiltasten: Verschieben · Esc: Schließen</span></div><div class="taxonomy-viewport" tabindex="0" role="region" aria-label="Zoombares Taxonomiediagramm"><div class="taxonomy-stage"><svg class="taxonomy-edges" aria-hidden="true"></svg><div class="taxonomy-nodes"></div></div></div><section class="taxonomy-selection" aria-live="polite"></section><details class="taxonomy-provenance"><summary>Herkunft und Lesart des Diagramms</summary><div></div></details>`;
  this.viewport=this.el.querySelector('.taxonomy-viewport');this.stage=this.el.querySelector('.taxonomy-stage');this.footer=this.el.querySelector('.taxonomy-selection');
  this.el.addEventListener('cancel',()=>this.afterClose());
  this.el.addEventListener('click',e=>this.click(e));
  this.el.querySelector('.taxonomy-find').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();this.find();}});
  this.viewport.addEventListener('wheel',e=>{e.preventDefault();const r=this.viewport.getBoundingClientRect();this.view=zoomTransform(this.view,{x:e.clientX-r.left,y:e.clientY-r.top},Math.exp(-e.deltaY*.0015));this.transform();},{passive:false});
  this.viewport.addEventListener('pointerdown',e=>{
   if(e.button!==0||e.target.closest('a,input,select'))return;
   this.drag={id:e.pointerId,x:e.clientX,y:e.clientY,vx:this.view.x,vy:this.view.y,moved:false};
   // Keep capture on the original target: a non-drag click still activates a node.
   e.target.setPointerCapture?.(e.pointerId);this.viewport.classList.add('grabbing');
  });
  this.viewport.addEventListener('pointermove',e=>{const d=this.drag;if(!d||e.pointerId!==d.id)return;const dx=e.clientX-d.x,dy=e.clientY-d.y;if(Math.hypot(dx,dy)>4)d.moved=true;if(d.moved){this.view.x=d.vx+dx;this.view.y=d.vy+dy;this.transform();}});
  const end=e=>{if(!this.drag)return;this.suppressClick=this.drag.moved;this.drag=null;this.viewport.classList.remove('grabbing');if(this.suppressClick)setTimeout(()=>{this.suppressClick=false;},0);};
  this.viewport.addEventListener('pointerup',end);this.viewport.addEventListener('pointercancel',end);
  this.viewport.addEventListener('keydown',e=>{
   if(e.target!==this.viewport)return;
   if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();this.view.x+=e.key==='ArrowLeft'?70:e.key==='ArrowRight'?-70:0;this.view.y+=e.key==='ArrowUp'?70:e.key==='ArrowDown'?-70:0;this.transform();}
   if(['+','=','-'].includes(e.key)){e.preventDefault();this.zoom(e.key==='-'?.8:1.25);}
  });
  if(typeof ResizeObserver!=='undefined')new ResizeObserver(()=>{if(this.el.open&&this.layout)this.focus();}).observe(this.viewport);
 }
 open({scheme,id,measureId,fieldId,trigger}={}){
  this.index=taxonomyIndex(this.data.taxonomies,scheme);if(!this.index)throw new Error('Taxonomie ist nicht im Katalog vorhanden.');
  this.scheme=scheme;this.measureId=measureId||'';this.selected=this.index.nodes.has(id)?id:this.index.tree.root;this.assignmentField=fieldId;this.trigger=trigger||document.activeElement;this.lastNavigation=null;
  this.assigned=this.callbacks.assignments?.(this.measureId,scheme)||new Map();
  this.el.querySelector('#taxonomy-title').textContent=this.index.tree.label;
  const m=this.data.byId.get(this.measureId);this.el.querySelector('.taxonomy-measure').textContent=m?`${m.code||'Ohne Code'} · ${m.title} · ${m.edition||''}`:'Ohne Maßnahmenkontext';
  const source=this.index.source,url=safeSourceURL(source?.url);
  this.el.querySelector('.taxonomy-provenance > div').innerHTML=`<p>${h(this.index.tree.note||'')}</p><p>${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(source?.title||'Originalquelle')}</a>`:''}${source?.license?' · '+h(source.license):''}</p><p>${h(source?.attribution||source?.origin||'')} ${h(source?.changes||'')}</p>`;
  this.el.querySelector('.taxonomy-find').value='';if(!this.el.open)this.el.showModal();
  this.renderNodes();this.el.querySelector('[data-tax-action="close"]').focus({preventScroll:true});
 }
 close(){this.el.close();this.afterClose();}
 afterClose(){if(this.lastNavigation)this.callbacks.navigate?.(this.measureId,this.lastNavigation);if(this.trigger?.isConnected)this.trigger.focus({preventScroll:true});}
 renderNodes(){
  this.renderNumber++;const root=this.el.querySelector('.taxonomy-nodes');
  root.innerHTML=this.index.tree.nodes.map(n=>{
   const metadata=this.mode==='all';const selected=n.id===this.selected,assigned=this.assigned.has(n.id);
   const parts=[];
   if(this.mode!=='labels'&&n.description)parts.push(`<div class="tax-description" lang="${h(n.description_language||'en')}"><span class="tax-meta-label">Originalbeschreibung · ${n.description_kind==='source_excerpt'?'Auszug':''}</span>${h(n.description)}</div>`);
   if(this.mode!=='labels'&&n.kind==='class'&&!n.description)parts.push('<div class="tax-no-description">Kein gesonderter Beschreibungstext in der eingebundenen Quelle.</div>');
   if(metadata){
    if(n.original_label&&n.original_label!==n.label)parts.push(`<div><span class="tax-meta-label">Originalbezeichnung</span>${h(n.original_label)}</div>`);
    if(n.namespace)parts.push(`<div><span class="tax-meta-label">Namensraum</span>${h(n.namespace)} · Tabelle ${h(n.table)}</div>`);
    if(n.aliases?.length)parts.push(`<div><span class="tax-meta-label">Aliase · Institut</span>${n.aliases.map(a=>h(a)).join(' · ')}</div>`);
    if(n.action_aliases?.length)parts.push(`<div><span class="tax-meta-label">Tätigkeitswörter · Institut</span>${n.action_aliases.map(a=>h(a)).join(' · ')}</div>`);
    if(n.members?.length)parts.push(`<div><span class="tax-meta-label">Dokumentierte Mengenmitglieder</span>${n.members.map(a=>h(a)).join(', ')}</div>`);
    if(n.regio_crosswalk?.length)parts.push(`<div><span class="tax-meta-label">REGIO-Querverweise · keine Unterklassen</span>${n.regio_crosswalk.map(a=>h(a)).join(', ')}</div>`);
    if(n.source_note)parts.push(`<div class="tax-warning">${h(n.source_note)}</div>`);
    if(n.pages?.length)parts.push(`<div><span class="tax-meta-label">Physische PDF-Seite</span>${h(n.pages.join(', '))}</div>`);
   }
   return `<button type="button" class="taxonomy-node${selected?' selected':''}${assigned?' assigned':''}${n.kind==='class'?'':' structural'}${n.kind==='unverified_group'?' unverified':''}" data-tax-node="${h(n.id)}" aria-pressed="${selected}" aria-label="${h([n.code,n.label,assigned?'Der Maßnahme zugeordnet':''].filter(Boolean).join(' · '))}"><div class="taxonomy-node-title"><strong>${h(n.code)}</strong><span>${h(n.label)}</span>${assigned?'<i aria-label="Zugeordnet">●</i>':''}</div>${parts.length?`<div class="taxonomy-node-details">${parts.join('')}</div>`:''}</button>`;
  }).join('');
  // One read phase, one write phase; cached geometry during zoom/pan.
  this.heights=new Map([...root.children].map(el=>[el.dataset.taxNode,el.offsetHeight]));
  this.positionNodes();
  this.selection();this.focus();
 }
 positionNodes(){
  const root=this.el.querySelector('.taxonomy-nodes');this.layout=layoutTaxonomy(this.index,this.heights,{focusId:this.selected});
  for(const el of root.children){const b=this.layout.boxes.get(el.dataset.taxNode);el.style.left=b.x+'px';el.style.top=b.y+'px';}
  this.stage.style.width=this.layout.width+'px';this.stage.style.height=this.layout.height+'px';
  const svg=this.el.querySelector('.taxonomy-edges');svg.setAttribute('width',this.layout.width);svg.setAttribute('height',this.layout.height);
  svg.innerHTML=[...this.layout.boxes.values()].filter(b=>b.parent_id).map(b=>{const a=this.layout.boxes.get(b.parent_id),x=a.x+a.w,y=a.y+a.h/2,x2=b.x,y2=b.y+b.h/2,mid=(x+x2)/2,edge=this.index.nodes.get(b.id).edge_kind;return `<path class="${edge==='subclass'?'':'organisational'}" d="M${x} ${y} C${mid} ${y} ${mid} ${y2} ${x2} ${y2}"/>`;}).join('');
 }

 selection(){
  const n=this.index.nodes.get(this.selected),matches=this.assigned.get(this.selected)||[];this.currentTargets=matches;
  const source=this.data.taxonomies.sources[n.source||this.index.tree.source];let url=safeSourceURL(source?.url);if(n.pages?.length&&url.includes('.pdf'))url+='#page='+n.pages[0];
  this.footer.innerHTML=`<div class="taxonomy-selected-title"><strong>${h(n.code)} · ${h(n.label)}</strong><span>${matches.length?`${matches.length} belegte Zuordnung${matches.length===1?'':'en'} in dieser Maßnahme`:n.kind==='class'?'Dieser Maßnahme nicht zugeordnet':'Ordnungs-/Abschnittsknoten'}</span></div>${n.source_note?`<p class="tax-warning">${h(n.source_note)}</p>`:''}<div class="taxonomy-evidence-controls">${matches.length?`<label><span>Beleg</span><select class="taxonomy-evidence">${matches.map((d,i)=>`<option value="${i}" ${d.fieldId===this.assignmentField?'selected':''}>${h(d.label||d.fieldId)}</option>`).join('')}</select></label><button data-tax-action="requirement">Zur Auflage</button><button data-tax-action="pdf">PDF</button><button data-tax-action="json">{ } JSON</button>`:''}${url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">Originaldokumentation ↗</a>`:''}</div>`;
 }
 select(id,{navigate=true,center=true}={}){
  if(!this.index.nodes.has(id))return;this.selected=id;
  for(const el of this.el.querySelectorAll('[data-tax-node]')){const yes=el.dataset.taxNode===id;el.classList.toggle('selected',yes);el.setAttribute('aria-pressed',String(yes));}
  this.positionNodes();this.selection();if(center)this.focus();
  if(navigate&&this.currentTargets.length)this.navigateTarget(this.currentTargets[0]);
 }
 navigateTarget(target){const detail=target.dashboardTarget||target;this.lastNavigation=detail;this.callbacks.navigate?.(this.measureId,detail);}
 focus(){const box=this.layout?.boxes.get(this.selected);if(!box)return;const rect=this.viewport.getBoundingClientRect();const k=Math.min(.9,Math.max(.4,(rect.height-40)/box.h));this.view={k,x:rect.width/2-(box.x+box.w/2)*k,y:rect.height/2-(box.y+box.h/2)*k};this.transform();}
 fit(){const r=this.viewport.getBoundingClientRect();this.view=fitTransform({x:0,y:0,w:this.layout.width,h:this.layout.height},{w:r.width,h:r.height});this.transform();}
 zoom(factor){const r=this.viewport.getBoundingClientRect();this.view=zoomTransform(this.view,{x:r.width/2,y:r.height/2},factor);this.transform();}
 transform(){const {k,x,y}=this.view;this.stage.style.transform=`translate(${x}px, ${y}px) scale(${k})`;this.el.querySelector('.taxonomy-zoom output').textContent=(k<.01?(k*100).toFixed(1).replace(".",","):Math.round(k*100))+' %';}
 find(){const q=this.el.querySelector('.taxonomy-find').value.trim().toLocaleLowerCase('de');if(!q)return;const ns=[...this.index.nodes.values()],node=ns.find(n=>n.code?.toLowerCase()===q||n.id.toLowerCase()===q)||ns.find(n=>[n.code,n.label,n.original_label,...(n.aliases||[])].join(' ').toLocaleLowerCase('de').includes(q));if(node)this.select(node.id,{navigate:false});else this.footer.innerHTML='<p>Kein passender Knoten in dieser Taxonomie gefunden.</p>';}
 click(e){
  if(this.suppressClick){e.preventDefault();return;}
  const mode=e.target.closest('[data-tax-mode]');if(mode){this.mode=mode.dataset.taxMode;for(const b of this.el.querySelectorAll('[data-tax-mode]'))b.setAttribute('aria-pressed',String(b===mode));this.renderNodes();return;}
  const node=e.target.closest('[data-tax-node]');if(node){this.select(node.dataset.taxNode);return;}
  const action=e.target.closest('[data-tax-action]')?.dataset.taxAction;
  if(action==='close')this.close();else if(action==='focus')this.focus();else if(action==='fit')this.fit();else if(action==='plus')this.zoom(1.25);else if(action==='minus')this.zoom(.8);else if(action==='find')this.find();
  else if(['requirement','pdf','json'].includes(action)){
   const target=this.currentTargets[Number(this.el.querySelector('.taxonomy-evidence')?.value)||0];if(!target)return;
   if(action==='requirement')this.navigateTarget(target);
   else if(action==='pdf'){this.callbacks.openPdf?.(target);this.close();}
   else{this.callbacks.openJson?.(target);this.close();}
  }
 }
}
