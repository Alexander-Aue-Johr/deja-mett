/** Crisp DOM typography above WebGL, with depth-aware visibility and bounded density. */
import {projectedLabelMetrics} from './atlas-label-layout.js';
import {chapterAnimalIllustrations} from './animal-display.js';
import {animalAssetPath} from './animal-illustrations.js';
const clamp=(value,min,max)=>Math.max(min,Math.min(max,value));
const intersects=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
const text=(tag,className,value)=>{const node=document.createElement(tag);node.className=className;node.textContent=value??'';return node;};
// Soft hyphens are a display-only aid for German scientific compounds where
// headless/offline Chromium has no hyphenation dictionary. Canonical labels,
// search text, tooltips and aria names retain their exact original spelling.
const germanCaption=value=>String(value||'').replace(/(Boden|Wirtschafts|dünger|Anbau|Präzisions|Zertifizierungs|Betriebsmittel|Energie|Bewirtschaftungs|Produktions|Flächen)(?=[a-zäöüß])/giu,'$1\u00ad');


export class AtlasLabels{
 constructor(host,{label,code,language,count,modelsEnabled,onOccurrence,onPanel,onBridge,onParent}={}){
  this.callbacks={label,code,language,count,modelsEnabled,onOccurrence,onPanel,onBridge,onParent};
  this.host=host;this.layer=document.createElement('div');this.layer.className='taxonomy-atlas-labels';
  Object.assign(this.layer.style,{position:'absolute',inset:'0',pointerEvents:'none',overflow:'hidden'});host.append(this.layer);
  this.cards=new Map();this.chapters=new Map();this.bridges=new Map();this.groups=new Map();
 }
 get language(){return this.callbacks.language?.()||'de';}
 makeCard(card){
  const button=document.createElement('button');button.type='button';button.className='taxonomy-atlas-label';
  button.dataset.occurrenceId=card.id;button.dataset.definitionId=card.definitionId;button.tabIndex=-1;
  const heading=text('span','atlas-card-heading','');heading.append(text('span','atlas-card-symbol',''),text('strong','atlas-card-code',''));
  button.append(heading,text('span','atlas-card-label',''),text('span','atlas-card-context',''));
  Object.assign(button.style,{position:'absolute',pointerEvents:'auto',margin:'0',boxSizing:'border-box',transform:'translate(-50%,-50%)'});
  this.layer.append(button);this.cards.set(card.id,button);return button;
 }
 populateCard(button,card,{compact=false,comparison=false}={}){
  const en=this.language==='en',node=card.definition||{},label=this.callbacks.label?.(node)||node.label||node.code||card.definitionId,code=this.callbacks.code?.(node)||node.code||'';
  button.className=['taxonomy-atlas-label',card.selected?'is-selected':'',card.assigned?'is-assigned':'',card.path?'is-path':'',card.peer?'is-peer':'',card.structural?'is-structural':'',card.unverified?'is-unverified':'',card.related?'is-related':'',compact?'is-compact':'',comparison?'is-comparison':''].filter(Boolean).join(' ');
  button.querySelector('.atlas-card-code').textContent=code;
  button.querySelector('.atlas-card-symbol').textContent=card.selected?'◆':card.assigned?'●':card.unverified?'?':card.peer?'↗':card.structural?'◇':'';
  button.querySelector('.atlas-card-label').textContent=label;
  const role=card.unverified?(en?'Unverified intermediate node':'Ungeprüfter Zwischenknoten'):card.structural?(en?'Structural node':'Strukturknoten'):node.namespace||'';
  const atlas=this.scene?.atlas,parentOccurrence=['capri','eurostat_animals'].includes(atlas?.scheme)?atlas.occurrences.get(card.occurrence?.parentOccurrenceId||card.box?.parentOccurrenceId):null;
  const parentNode=parentOccurrence?atlas.index.nodes.get(parentOccurrence.definitionId):null;
  const parentCode=parentNode?(this.callbacks.code?.(parentNode)||parentNode.code||''):'';
  const parentLabel=parentNode?(this.callbacks.label?.(parentNode)||parentNode.label||parentCode):'';
  const count=this.callbacks.count?.(card.definitionId),countText=Number.isFinite(count)?`${count} ${en?'measures':'Maßnahmen'}`:'';
  const context=[atlas?.scheme==='eurostat_animals'?'':role,parentCode,countText].filter(Boolean).join(' · ');
  button.classList.toggle('is-unused',count===0&&!card.selected&&!card.assigned);
  const pathContext=parentNode?`${en?'Path through':'Pfad über'} ${parentCode}${parentLabel&&parentLabel!==parentCode?` · ${parentLabel}`:''}`:'';
  button.querySelector('.atlas-card-context').textContent=context;
  if(parentNode)button.dataset.parentDefinitionId=parentNode.id;else delete button.dataset.parentDefinitionId;
  button.setAttribute('aria-label',`${code} · ${label}${role?` · ${role}`:''}${pathContext?` · ${pathContext}`:''}${card.assigned?en?' · assigned to this measure':' · dieser Maßnahme zugeordnet':''}`);
  button.setAttribute('aria-pressed',String(card.selected));button.title=`${card.definitionId}\n${label}${role?'\n'+role:''}${pathContext?'\n'+pathContext:''}`;
 }
 update(scene,camera,{width,height,selectedOccurrenceId,currentPanelId,mode='work',pathIds=[],comparisonIds=[],locatorRect=null}={}){
  this.scene=scene;this.camera=camera;this.width=width;this.height=height;this.mode=mode;
  if(this.previewAtlas!==scene.atlas){
   this.previewAtlas=scene.atlas;this.chapterModels=new Map();
   if(scene.atlas?.scheme==='eurostat_animals')for(const panel of scene.atlas.panels){
    this.chapterModels.set(panel.id,chapterAnimalIllustrations(scene.atlas.index,panel.occurrenceIds.map(id=>scene.atlas.occurrences.get(id).definitionId)));
   }
  }
  const visibleCards=new Set(),visibleChapters=new Set(),visibleBridges=new Set(),occupied=locatorRect?[locatorRect]:[],comparisonSet=new Set(comparisonIds);
  const path=new Set(pathIds),candidates=[];
  for(const card of scene.occurrences.values()){
   if(!card.entry.details.visible)continue;
   const center=scene.worldPoint(card.id),screen=scene.project(center,camera,width,height);if(!screen.visible)continue;
   if(screen.x<-220||screen.x>width+220||screen.y<-100||screen.y>height+100)continue;
   const corners=scene.cardCorners(card.id).map(point=>scene.project(point,camera,width,height));
   const left=Math.min(...corners.map(p=>p.x)),right=Math.max(...corners.map(p=>p.x)),top=Math.min(...corners.map(p=>p.y)),bottom=Math.max(...corners.map(p=>p.y));
   const projectedWidth=right-left,projectedHeight=bottom-top,selected=card.id===selectedOccurrenceId,comparison=comparisonSet.has(card.id);
   if(projectedWidth<(selected?24:45)&&!comparison)continue;
   const priority=selected?1000:comparison?900:path.has(card.id)?800:card.assigned?700:card.panelId===currentPanelId?300:100;
   candidates.push({card,screen,projectedWidth,projectedHeight,selected,comparison,priority,distance:Math.hypot(screen.x-width/2,screen.y-height/2)});
  }
  candidates.sort((a,b)=>b.priority-a.priority||a.distance-b.distance);
  const prepared=candidates.slice(0,130);
  // Write all candidate widths before measuring. This single layout phase uses
  // actual DOM heights, including long German labels and enlarged callouts.
  for(const candidate of prepared){
   const {card,screen,projectedWidth,selected,comparison}=candidate;
   candidate.compact=false;
   candidate.callout=comparison&&projectedWidth<110;
   const metrics=projectedLabelMetrics(card.box.w,card.box.h,projectedWidth);
   candidate.scale=candidate.callout?1:metrics.scale;
   candidate.naturalWidth=candidate.callout?220:metrics.naturalWidth;
   candidate.cardWidth=candidate.naturalWidth*candidate.scale;
   let button=this.cards.get(card.id);if(!button)button=this.makeCard(card);candidate.button=button;
   this.populateCard(button,card,{compact:candidate.compact,comparison});
   button.hidden=false;button.style.visibility='hidden';button.style.width=`${candidate.naturalWidth}px`;
   button.style.maxHeight=candidate.callout?'none':metrics.naturalHeight+'px';
   button.style.transformOrigin='center center';
   button.style.transform=`translate(-50%,-50%) scale(${candidate.scale})`;
  }
  for(const candidate of prepared)candidate.actualHeight=candidate.button.offsetHeight*candidate.scale||Math.max(28,candidate.projectedHeight-8);
  const leaderSegments=[];
  for(const candidate of prepared){
   if(visibleCards.size>=75)break;
   const {card,screen,selected,comparison,button,cardWidth,actualHeight,callout,projectedHeight}=candidate;
   let x=screen.x,y=screen.y;
   if(callout){
    x=clamp(x,cardWidth/2+12,width-cardWidth/2-12);
    y=screen.y-projectedHeight/2-actualHeight/2-20;
    if(y-actualHeight/2<12)y=screen.y+projectedHeight/2+actualHeight/2+20;
    y=clamp(y,actualHeight/2+10,height-actualHeight/2-10);
   }
   let rect={left:x-cardWidth/2,right:x+cardWidth/2,top:y-actualHeight/2,bottom:y+actualHeight/2};
   if(rect.right<8||rect.left>width-8||rect.bottom<8||rect.top>height-8)continue;
   if(occupied.some(other=>intersects({...rect,left:rect.left-4,right:rect.right+4,top:rect.top-3,bottom:rect.bottom+3},other))){
    if(!callout)continue;
    // A relevant comparison endpoint is retained, with a short leader, rather
    // than disappearing behind a higher-priority label.
    const alternatives=[{x,y:y+actualHeight+26},{x,y:y-actualHeight-26},{x:x-cardWidth-18,y},{x:x+cardWidth+18,y}];
    const free=alternatives.map(point=>({point,rect:{left:point.x-cardWidth/2,right:point.x+cardWidth/2,top:point.y-actualHeight/2,bottom:point.y+actualHeight/2}}))
     .find(value=>value.rect.left>=10&&value.rect.right<=width-10&&value.rect.top>=10&&value.rect.bottom<=height-10&&!occupied.some(other=>intersects(value.rect,other)));
    if(!free)continue;({x,y}=free.point);rect=free.rect;
   }
   if(scene.isOccluded(card.id,camera,width,height))continue;
   button.hidden=false;button.style.visibility='visible';button.style.left=`${x}px`;button.style.top=`${y}px`;
   button.style.zIndex=String(selected?100:comparison?90:card.path?70:40);button.tabIndex=selected?0:-1;
   if(callout)leaderSegments.push({x1:screen.x,y1:screen.y,x2:x,y2:y+(screen.y>y?actualHeight/2:-actualHeight/2),selected});
   visibleCards.add(card.id);occupied.push(rect);
  }
  for(const [id,button]of this.cards)if(!visibleCards.has(id)){button.hidden=true;button.tabIndex=-1;}
  const chapterCandidates=[];
  for(const entry of scene.panels.values()){
   const world=scene.chapterPoint(entry.panel.id),screen=scene.project(world,camera,width,height);
   if(!screen.visible||screen.x<-220||screen.x>width+220||screen.y<-45||screen.y>height+45)continue;
   const en=this.language==='en',labels=mode==='overview'?entry.panel.shortLabels||entry.panel.labels:entry.panel.labels;
   let button=this.chapters.get(entry.panel.id);
   if(!button){
    button=document.createElement('button');button.type='button';button.className='taxonomy-atlas-chapter';button.dataset.atlasPanel=entry.panel.id;
    button.append(text('span','atlas-chapter-index',''),text('span','atlas-chapter-label',''),text('span','atlas-chapter-meta',''),text('span','atlas-chapter-animals',''));
    Object.assign(button.style,{position:'absolute',pointerEvents:'auto',transform:'translate(-50%,-50%)',boxSizing:'border-box',zIndex:'30',minWidth:'0',maxWidth:'none'});
    this.layer.append(button);this.chapters.set(entry.panel.id,button);
   }
   const badge=button.querySelector('.atlas-chapter-index');
   badge.textContent=String(entry.panel.index+1).padStart(2,'0');
   badge.insertAdjacentHTML('beforeend','<svg viewBox="0 0 24 24" width="12" height="12" aria-hidden="true"><path d="M12 4v7M5 11h14M5 11v5m14-5v5" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="9" y="1" width="6" height="5" rx="1" fill="none" stroke="currentColor"/><rect x="2" y="16" width="6" height="5" rx="1" fill="none" stroke="currentColor"/><rect x="16" y="16" width="6" height="5" rx="1" fill="none" stroke="currentColor"/></svg>');
   const originalCaption=labels?.[this.language]||labels?.de||entry.panel.id;
   const modelStrip=button.querySelector('.atlas-chapter-animals');
   const chapterModels=this.callbacks.modelsEnabled?.()===false?[]:this.chapterModels.get(entry.panel.id)||[];
   const signature=chapterModels.map(model=>model.asset).join('|');
   if(modelStrip.dataset.models!==signature){
    modelStrip.replaceChildren(...chapterModels.map(model=>{
     const slot=text('span','animal-model-slot','');slot.dataset.animalPreview=model.asset;
     const image=document.createElement('img');image.src=animalAssetPath(model,{preview:true});image.alt='';slot.append(image);
     slot.title=model.caption[this.language]||model.asset;return slot;
    }));modelStrip.dataset.models=signature;
   }
   modelStrip.hidden=!chapterModels.length;
   button.querySelector('.atlas-chapter-label').textContent=en?originalCaption:germanCaption(originalCaption);
   button.querySelector('.atlas-chapter-meta').textContent=`${entry.panel.classCount} ${en?'classes':'Klassen'}${entry.panel.nonOfficial?en?' · View':' · Perspektive':''}`;
   const compactOverview=mode==='overview'&&(height/scene.rows<115||width/scene.columns<155);
   const tinyOverview=mode==='overview'&&height/scene.rows<76;
   const caption=button.querySelector('.atlas-chapter-label'),indexLabel=button.querySelector('.atlas-chapter-index'),meta=button.querySelector('.atlas-chapter-meta');
   if(tinyOverview){
    const sourceRoot=scene.atlas.index.nodes.get(entry.panel.rootId);
    caption.textContent=`${String(entry.panel.index+1).padStart(2,'0')} · ${sourceRoot?.code||labels?.[this.language]||entry.panel.key}`;
   }
   indexLabel.hidden=tinyOverview;meta.hidden=compactOverview;
   button.style.padding=tinyOverview?'6px 8px':compactOverview?'8px 10px':'12px 15px';
   caption.style.hyphens='manual';caption.style.overflowWrap='normal';caption.style.wordBreak='normal';
   caption.style.fontSize=compactOverview?'11px':'13px';caption.style.display=compactOverview?'-webkit-box':'block';
   caption.style.webkitLineClamp=tinyOverview?'1':compactOverview?'2':'unset';caption.style.webkitBoxOrient='vertical';caption.style.overflow=compactOverview?'hidden':'visible';
   button.setAttribute('aria-label',`${entry.panel.labels?.[this.language]||entry.panel.labels?.de||entry.panel.id}, ${entry.panel.classCount} ${en?'classes':'Klassen'}`);
   button.classList.toggle('is-active',entry.panel.id===currentPanelId);button.hidden=false;button.style.visibility='hidden';
   button.lang=this.language;button.title=entry.panel.labels?.[this.language]||entry.panel.labels?.de||entry.panel.id;
   chapterCandidates.push({entry,screen,button});
  }
  for(const candidate of chapterCandidates){
   const neighbours=chapterCandidates.filter(other=>other!==candidate&&Math.abs(other.screen.y-candidate.screen.y)<100);
   const separation=Math.min(Infinity,...neighbours.map(other=>Math.abs(other.screen.x-candidate.screen.x)));
   candidate.width=mode==='overview'?Math.max(92,Math.min(scene.columns>3?166:210,separation-16,(width-32)/Math.max(3,scene.columns)-15)):230;
   candidate.button.style.width=`${candidate.width}px`;
  }
  for(const candidate of chapterCandidates)candidate.height=candidate.button.offsetHeight||80;
  for(const candidate of chapterCandidates){
   const {entry,screen,button,width:captionWidth,height:captionHeight}=candidate;
   let x=clamp(screen.x,captionWidth/2+8,width-captionWidth/2-8),y=clamp(screen.y,captionHeight/2+8,height-captionHeight/2-8);
   let rect={left:x-captionWidth/2,right:x+captionWidth/2,top:y-captionHeight/2,bottom:y+captionHeight/2};
   if(occupied.some(other=>intersects(rect,other))){
    const alternatives=[{x,y:y-captionHeight-16},{x,y:y+captionHeight+16},{x:x-captionWidth-16,y},{x:x+captionWidth+16,y}];
    const free=alternatives.map(point=>({point,rect:{left:point.x-captionWidth/2,right:point.x+captionWidth/2,top:point.y-captionHeight/2,bottom:point.y+captionHeight/2}}))
     .find(value=>value.rect.left>=8&&value.rect.right<=width-8&&value.rect.top>=8&&value.rect.bottom<=height-8&&!occupied.some(other=>intersects(value.rect,other)));
    if(!free){button.hidden=true;continue;}({x,y}=free.point);rect=free.rect;
   }
   button.style.left=`${x}px`;button.style.top=`${y}px`;button.style.visibility='visible';button.tabIndex=mode==='overview'?0:-1;
   if(Math.hypot(x-screen.x,y-screen.y)>12)leaderSegments.push({x1:screen.x,y1:screen.y,x2:x,y2:y+(screen.y>y?captionHeight/2:-captionHeight/2),selected:false});
   visibleChapters.add(entry.panel.id);occupied.push(rect);
  }
  for(const [id,button]of this.chapters)if(!visibleChapters.has(id)){button.hidden=true;button.tabIndex=-1;}
  for(const bridge of scene.bridges||[]){
   if(mode==='overview')continue;
   const screen=scene.project(bridge.position,camera,width,height);if(!screen.visible||screen.x<20||screen.x>width-20||screen.y<20||screen.y>height-20)continue;
   const rect={left:screen.x-100,right:screen.x+100,top:screen.y-18,bottom:screen.y+18};
   if(occupied.some(other=>intersects(rect,other)))continue;
   let button=this.bridges.get(bridge.id);
   if(!button){
    button=document.createElement('button');button.type='button';button.className='taxonomy-atlas-bridge-label';button.dataset.atlasBridge=bridge.id;
    button.append(text('span','atlas-relation-symbol',''),text('span','atlas-relation-caption',''));
    Object.assign(button.style,{position:'absolute',pointerEvents:'auto',transform:'translate(-50%,-50%)',zIndex:'50',maxWidth:'210px'});
    this.layer.append(button);this.bridges.set(bridge.id,button);
   }
   button.querySelector('.atlas-relation-symbol').textContent=bridge.type==='same_code'?'Aa':bridge.type==='member_of'?'∈':bridge.type==='component_of'?'Σ':'◇';
   button.querySelector('.atlas-relation-caption').textContent=bridge.caption||bridge.type;
   button.title=bridge.explanation||bridge.caption||bridge.type;button.dataset.targetId=bridge.targetId||'';
   button.style.left=`${screen.x}px`;button.style.top=`${screen.y}px`;button.hidden=false;button.tabIndex=0;
   occupied.push(rect);visibleBridges.add(bridge.id);
  }
  for(const [id,button]of this.bridges)if(!visibleBridges.has(id)){button.hidden=true;button.tabIndex=-1;}
  if(!this.leaders){this.leaders=document.createElementNS('http://www.w3.org/2000/svg','svg');this.leaders.classList.add('taxonomy-atlas-label-leaders');Object.assign(this.leaders.style,{position:'absolute',inset:'0',width:'100%',height:'100%',pointerEvents:'none',zIndex:'25'});this.layer.prepend(this.leaders);}
  this.leaders.replaceChildren(...leaderSegments.map(segment=>{
   const line=document.createElementNS('http://www.w3.org/2000/svg','line');
   for(const key of ['x1','y1','x2','y2'])line.setAttribute(key,String(segment[key]));
   line.setAttribute('stroke',segment.selected?'#ebbd72':'#88a9bd');line.setAttribute('stroke-width','1.2');line.setAttribute('stroke-dasharray','3 3');return line;
  }));
 }
 handleClick(event){
  const target=event.target.closest('[data-occurrence-id],[data-atlas-panel],[data-atlas-bridge],[data-atlas-parent]');
  if(!target||target.hidden)return false;
  if(target.dataset.occurrenceId){
   const id=target.dataset.occurrenceId;
   // Visibility is checked again after any intervening camera or resize event.
   if(this.scene.isOccluded(id,this.camera,this.width,this.height))return true;
   const bounds=this.host.getBoundingClientRect(),point={x:event.clientX-bounds.left,y:event.clientY-bounds.top};
   const hit=this.scene.pick(point,this.camera,this.width,this.height);
   if(event.detail!==0){
    const ownCard=hit?.kind==='card'&&hit.occurrenceId===id;
    const explicitCallout=target.classList.contains('is-comparison');
    // The enlarged comparison bubble is a labelled callout, not an invisible
    // picking extension. Never activate it through another card or chapter.
    const ownBackdrop=hit?.kind==='panel'&&hit.panelId===this.scene.occurrences.get(id)?.panelId;
    if(!ownCard&&!(explicitCallout&&(!hit||ownBackdrop)))return true;
   }
   this.callbacks.onOccurrence?.(id);
  }else if(target.dataset.atlasPanel)this.callbacks.onPanel?.(target.dataset.atlasPanel);
  else if(target.dataset.atlasBridge)this.callbacks.onBridge?.(target.dataset.atlasBridge,target.dataset.targetId||null);
  else if(target.dataset.atlasParent)this.callbacks.onParent?.(target.dataset.atlasParent);
  return true;
 }
 showBridgeTooltip(hit,pointer){
  if(!hit){this.hideBridgeTooltip();return;}
  if(!this.scene)return;
  const {bridge,segment}=hit,scene=this.scene;
  let ids=bridge.participants||[bridge.from,bridge.to];
  if(hit.targetOccurrenceId)ids=[hit.targetOccurrenceId];
  if(segment.occurrenceId&&segment.occurrenceId!==scene.selectedOccurrenceId)ids=[segment.occurrenceId];
  const targets=ids.filter(id=>id!==scene.selectedOccurrenceId).map(id=>scene.occurrences.get(id)).filter(Boolean);
  if(!this.tooltip){
   this.tooltip=document.createElement('aside');this.tooltip.className='atlas-bridge-tooltip';this.tooltip.setAttribute('role','tooltip');
   this.layer.append(this.tooltip);
  }
  const title=text('strong','',bridge.caption||bridge.type),children=[title];
  children.push(text('small','',this.language==='en'?'Moving dashes indicate the navigation destination.':'Der Strichlauf zeigt das Navigationsziel.'));
  for(const target of targets.slice(0,3)){
   const panel=scene.atlas.panelsById.get(target.panelId),node=scene.atlas.index.nodes.get(target.definitionId);
   children.push(text('span','atlas-bridge-destination',panel?.labels?.[this.language]||panel?.labels?.de||''));
   children.push(text('span','',`${this.callbacks.code?.(node)||node?.code||''} · ${this.callbacks.label?.(node)||node?.label||''}`));
  }
  if(targets.length>3)children.push(text('small','',this.language==='en'?`+ ${targets.length-3} further endpoints`:`+ ${targets.length-3} weitere Ziele`));
  this.tooltip.replaceChildren(...children);this.tooltip.hidden=false;
  this.tooltip.style.left=Math.max(8,Math.min(this.width-290,pointer.x+18))+'px';
  this.tooltip.style.top=Math.max(8,Math.min(this.height-this.tooltip.offsetHeight-8,pointer.y+18))+'px';
 }
 hideBridgeTooltip(){if(this.tooltip)this.tooltip.hidden=true;}
 showParents(options,atlas){
  this.parentChoices?.remove();if(!options?.length)return;
  const en=this.language==='en',container=document.createElement('section');container.className='taxonomy-atlas-parent-choices';
  container.setAttribute('aria-label',en?'Choose a documented parent path':'Belegten Elternpfad wählen');
  Object.assign(container.style,{position:'absolute',left:'12px',top:'12px',pointerEvents:'auto',zIndex:'150'});
  container.append(text('strong','',en?'Which parent path?':'Welchem Elternpfad folgen?'));
  for(const option of options){
   const node=atlas.index.nodes.get(option.definitionId),panel=atlas.panelsById.get(option.panelId),button=document.createElement('button');button.type='button';
   button.dataset.atlasParent=option.occurrenceId;
   button.textContent=`${option.current?'✓ ':''}${this.callbacks.code?.(node)||node?.code||''} · ${this.callbacks.label?.(node)||node?.label||''} — ${panel?.shortLabels?.[this.language]||panel?.labels?.[this.language]||''}`;
   container.append(button);
  }
  container.addEventListener('keydown',event=>{
   if(event.key==='Escape'){event.preventDefault();event.stopPropagation();this.clearParents();this.host.parentElement?.focus({preventScroll:true});return;}
   if(!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
   event.preventDefault();event.stopPropagation();const buttons=[...container.querySelectorAll('button')],current=Math.max(0,buttons.indexOf(document.activeElement));
   const next=event.key==='Home'?0:event.key==='End'?buttons.length-1:(current+(event.key==='ArrowUp'||event.key==='ArrowLeft'?-1:1)+buttons.length)%buttons.length;
   buttons[next]?.focus({preventScroll:true});
  });
  this.layer.append(container);this.parentChoices=container;container.querySelector('button')?.focus({preventScroll:true});
 }
 clearParents(){this.parentChoices?.remove();this.parentChoices=null;}
 clear(){this.layer.replaceChildren();this.cards.clear();this.chapters.clear();this.bridges.clear();this.groups.clear();this.parentChoices=null;this.leaders=null;this.tooltip=null;}
 dispose(){this.clear();this.layer.remove();}
}
