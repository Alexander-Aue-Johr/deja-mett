import {commitChangelogHTML} from './changelog.js';
import { measureRegionIds, measureHasRegion, DE, UNIT_LABELS, DIMENSIONS, ANIMALS, relationLabel, pairState, norm, num, escapeHTML as h, paymentText, paymentSummary, constraintText, filterMeasures, prepareCatalogue, matchingRequirements, calculateCombination, isPayable, requirementStructuredView, requirementScope, partitionRequirements, REQUIREMENT_SCOPE_LABELS, REQUIREMENT_SCOPE_ORDER, activateRequirementTab, createRule, normalizeRule, ruleOptions, sanitizeRule, ruleExpressionSummary, ruleIsActive, normalizedSubjectParts, filterOptionLabel, subjectConcept, searchSubjectConcepts, factSearchStatus, CLASSIFICATION_SCHEMES, normalizeClassificationFacets, classificationFacetOptions, classificationHierarchyOptions, classificationDefinitionOptions, classificationCountOptions, classificationCodes, classificationEvidence, matchingClassificationEvidence, DEVELOPER_FILTER_KEYS, developerFilterDefaults, normalizeDeveloperFilters, developerFilterOptions, coverageNoteLabel, matchingDeveloperRequirements } from './model.js';
import { TaxonomyDialog, hierarchyGlyph } from './taxonomy-dialog.js';
import { taxonomyLabel, taxonomySearchText, taxonomyLanguageToggle, getTaxonomyLanguage, setTaxonomyLanguage } from './taxonomy-labels.js';
import { SourceWorkspace } from './source-workspace.js';
import { createDetailIndex, revealDashboardDetail, REVIEW_LABELS, reviewState } from './detail-locator.js';
import { measuresToCSV } from './csv-export.js';
import { CLASSIFICATION_FACET_LABELS, normalizeClassificationHierarchy } from './classification-model.js';
import {ANIMAL_SCHEME,UNMAPPED_ANIMAL,ANIMAL_VIEW_LABELS,selectedAnimalClasses,normalizeAnimalView} from './animal-model.js';
import {renderAnimalPicker,renderAnimalFacets} from './animal-controls.js';
import {CONTEXT_FACET_LABELS,CONTEXT_ORIGIN_LABELS,CONTEXT_MAPPING_LABELS,CONTEXT_EVIDENCE_LABELS,CONTEXT_SOURCE_REVIEW_LABELS,CONTEXT_TAXONOMY_REVIEW_LABELS,CONTEXT_HUMAN_REVIEW_LABELS,classificationContextText,classificationContextMarkers,classificationEvidenceTooltip} from './classification-context.js';
import {defaultClassificationLabelPreferences,normalizeClassificationLabelPreferences,readClassificationLabelPreferences,saveClassificationLabelPreferences,isDefaultClassificationLabelPreferences,classificationLabelSettingsHTML,selectClassificationLabels,compareClassificationEvidence} from './classification-labels.js';
import { factSegmentsHTML, bindFactSegmentPreview } from './fact-segments.js';
import {sourceSupplementsHTML} from './source-supplements.js';
const I={grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',map:'<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6Zm6-3v15m6-12v15"/>',calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18M8 15h2m4 0h2M8 18h2"/>',link:'<path d="m10 13 4-4m-5-2 2-2a4 4 0 0 1 6 6l-2 2m-6-2-2 2a4 4 0 0 0 6 6l2-2"/>',file:'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h6"/>',search:'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',filter:'<path d="M4 6h16M7 12h10m-7 6h4"/><circle cx="8" cy="6" r="2" fill="currentColor"/><circle cx="15" cy="12" r="2" fill="currentColor"/>',check:'<path d="m5 12 4 4L19 6"/>',menu:'<path d="M4 6h16M4 12h16M4 18h16"/>',plus:'<path d="M12 5v14M5 12h14"/>',layers:'<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5m-18 5 9 5 9-5"/>',book:'<path d="M12 6C9 3 5 3 2 4v16c4-1 7-1 10 2 3-3 6-3 10-2V4c-3-1-7-1-10 2v16"/>'};
const icon=(k)=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${I[k]||I.file}</svg>`;
const app=document.getElementById('app');
const DEVELOPER_MODE_STORAGE_KEY='deja-mett.developer-mode';
function readDeveloperMode(){try{return globalThis.localStorage?.getItem(DEVELOPER_MODE_STORAGE_KEY)==='1';}catch{return false;}}
function rememberDeveloperMode(){try{globalThis.localStorage?.setItem(DEVELOPER_MODE_STORAGE_KEY,developerMode?'1':'0');}catch{/* The current session remains usable when local storage is unavailable. */}}
let developerMode=readDeveloperMode(),developerOptionSnapshot={},developerSearch={devSubject:'',devCoverageNote:''};
function classificationLabelStorage(){try{return globalThis.localStorage;}catch{return null;}}
let classificationLabelPreferences=readClassificationLabelPreferences(classificationLabelStorage());
let data,viewer,detailIndex,taxonomyDialog,route={name:'measures',params:new URLSearchParams()},filters={},page=1,sort='title',combo={region:'BY',period:'p2023',program:'',q:'',view:'matrix',measure:''},comboSelection=null;
const PAGE_SIZE=18;
let queryLabInstance=null,queryLabGeneration=0;
const conceptQueries=new Map();
const subjectRoles={topic:'Thema',action:'Tätigkeit',object:'Gegenstand / Fläche',property:'Eigenschaft',reference:'Bezugspunkt',material:'Material / Stoff',method:'Verfahren',event:'Ereignis',basis:'Bezugsgröße'};
const subjectGroups={topic:'topics',action:'actions',object:'objects',property:'properties',reference:'references',material:'materials',method:'methods',event:'events',basis:'bases'};
const defaults=()=>({q:'',searchMode:'all',region:'',period:'',program:'',edition:'',capri:'',jrc:'',jrc_csp:'',eurostat_animals:[],animalView:'',classFacets:{},classHierarchy:{jrc:'descendants'},classStatus:'',payKind:'',payBasis:'',payUnit:'',payPeriod:'',payMin:'',payMax:'',reviewStatus:'',rules:[],...developerFilterDefaults(),developerMode});
const recordScopeLabels={program_group:'Allgemeiner Programmteil',edition_reference:'Teilfassung',measure_edition_reference:'Teilfassung',external_program_reference:'Bundesweite Ökoregelung · BY-Quellenbezug'};
function recordScopeTag(m){const label=recordScopeLabels[m.record_scope];return label?`<span class="tag note">${h(label)}</span>`:'';}
const statusLabel={proposed:'Vorschlag',unresolved:'Offen','mapped-verified':'Geprüft','mapped-uncertain':'Unsicher','mapped-added':'Ergänzt','not_applicable':'Nicht anwendbar','source':'In Quelle angegeben'};
function notify(text){const el=document.getElementById('notice');el.textContent=text;el.classList.add('show');clearTimeout(notify.t);notify.t=setTimeout(()=>el.classList.remove('show'),3200);}
function unique(values){return [...new Set(values.filter(x=>x!==''&&x!=null))].sort((a,b)=>String(a).localeCompare(String(b),'de',{numeric:true}));}
const regionName=id=>data.regions.find(r=>r.id===id)?.name||id;
const measureRegionNames=m=>measureRegionIds(m).map(regionName).join(' / ');
const measureContextRegion=m=>[route.params.get('region'),filters.region,combo.region,m.region].find(id=>id&&measureHasRegion(m,id))||m.region;
const periodName=id=>data.periods.find(p=>p.id===id)?.label||id;
const allLive=()=>data.measures.filter(m=>m.status!=='placeholder'&&m.status!=='external');
function options(list,current,empty='Alle'){return `<option value="">${h(empty)}</option>`+list.map(item=>{const value=typeof item==='object'?item.value:item;const label=typeof item==='object'?item.label:item;return `<option value="${h(value)}" ${String(current)===String(value)?'selected':''} ${typeof item==='object'&&item.disabled?'disabled':''}>${h(label)}</option>`;}).join('');}
function selectField(label,name,list,current,empty='Alle',attr='data-filter'){return `<label class="field"><span>${h(label)}</span><select ${attr}="${h(name)}">${options(list,current,empty)}</select></label>`;}
function inputField(label,name,value,placeholder='',attr='data-filter',type='text'){return `<label class="field"><span>${h(label)}</span><input type="${type}" ${attr}="${h(name)}" value="${h(value)}" placeholder="${h(placeholder)}" ${type==='text'?'inputmode="decimal"':''}></label>`;}
function path(name,params={}){const p=new URLSearchParams();for(const [k,v]of Object.entries(params))if(v)p.set(k,v);return '#'+name+(p.size?'?'+p:'');}
function resolveDetail(measureId,fieldId,refs=[],label=''){return detailIndex?.resolve({measureId,fieldId,annotationIds:refs,label})||null;}
function jsonButton(measureId,fieldId,refs=[],label=''){
 const d=resolveDetail(measureId,fieldId,refs,label);if(!d)return '';
 return `<button class="json-button" data-json-field="${h(d.fieldId)}" data-measure="${h(measureId||'')}" title="${h(d.file+' #'+d.pointer)}" aria-label="JSON zu ${h(label||d.label)} öffnen"><span class="json-glyph" aria-hidden="true">{ }</span> JSON</button>`;
}
function sourceButton(refs=[],label='Quelle',measureId='',claim='',fieldId=''){
 const d=resolveDetail(measureId,fieldId,refs,claim),first=data.annotationById.get(refs?.[0]);
 const pdf=refs?.length?`<button class="source-button" data-sources="${h(refs.join(','))}" data-measure="${h(measureId)}" data-field="${h(fieldId||d?.fieldId||'')}" data-claim="${h(claim)}" title="Original-PDF öffnen und Fundstelle markieren">${icon('file')}${h(label==='Quelle'?`S. ${first?.page||'–'}`:label)}</button>`:'<span class="fact-source">Kein direkter Einzelbeleg</span>';
 return `<span class="detail-actions">${pdf}${jsonButton(measureId,fieldId||d?.fieldId,refs,claim)}</span>`;
}
function sourceFactAttrs(refs,mid,claim,fieldId=''){
 const d=resolveDetail(mid,fieldId,refs,claim);return refs?.length?`data-sources="${h(refs.join(','))}" data-measure="${h(mid)}" data-field="${h(fieldId||d?.fieldId||'')}" data-claim="${h(claim||'')}"`:'';
}
function navigateToDetail(measureId,target={}){
 const descriptor=resolveDetail(measureId,target.fieldId,target.annotationIds||target.refs,target.label);
 const next=path('measure',{id:measureId,field:descriptor?.fieldId||target.fieldId});
 if(location.hash===next)revealDashboardDetail(app,descriptor,{reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches});else location.hash=next;
}
const taxonomyTargetCache=new Map();
function taxonomyTargets(measureId,scheme){
 const key=measureId+'\0'+scheme;if(taxonomyTargetCache.has(key))return taxonomyTargetCache.get(key);
 const m=data.byId.get(measureId),out=new Map();if(!m)return out;
 function add(classId,fieldId,dashboardId='',evidence=null){
  if(!classId)return;
  const descriptor=detailIndex.get(measureId,fieldId);if(!descriptor)return;
  const related=dashboardId?detailIndex.get(measureId,dashboardId):detailIndex.targets({measureId,annotationIds:descriptor.refs}).find(d=>['structured_fact','requirement','source_context'].includes(d.kind));
  const target={...descriptor,dashboardTarget:related||descriptor,...(evidence?.context?{context:evidence.context,contextText:evidence.contextText,role:evidence.context.role,scope:evidence.context.scope,meaning:evidence.context.meaning,evidence:evidence.context.evidence_kind}: {})};
  if(!out.has(classId))out.set(classId,[]);if(!out.get(classId).some(t=>t.fieldId===fieldId))out.get(classId).push(target);
 }
 // The explicit assertion knows the requirement/fact. Prefer it for navigation.
 for(const e of classificationEvidence(m,scheme).sort(compareClassificationEvidence))add(e.class_id,e.fieldId,e.fact_id||e.requirement_id,e);
 for(const c of data.classification_context_index?[]:m.classifications||[])if(c.scheme===scheme)for(const id of c.class_ids||[])add(id,'classification-'+id);
 taxonomyTargetCache.set(key,out);return out;
}
function classificationChip(scheme,id,m,{long=false,fieldId='',anchor=false}={}){
 if(!id){
  const entry=classificationEvidence(m,scheme).find(e=>e.fieldId===fieldId),descriptor=detailIndex.get(m.id,fieldId),mention=entry?.context?.mention||'Quellenbezug';
  const attrs=`data-class-scheme="${scheme}" data-class-id="" data-measure="${h(m.id)}" data-class-field="${h(fieldId)}"`;
  return `<span class="classification-chip scheme-${h(scheme)} unmapped long" ${anchor?`data-detail-anchor="${h(fieldId)}"`:''}><span class="classification-caption">${h(mention)} · ${entry?.context?.mapping_status==='unmapped'?'Abdeckungslücke':'Zuordnung offen'}</span><button type="button" data-class-action="pdf" ${attrs} ${descriptor?.refs?.length?'':'disabled'} aria-label="${h(mention)} im PDF ansehen" title="Quellenbezug im PDF">${icon('file')}</button><button type="button" data-class-action="json" ${attrs} aria-label="Quellenbezug im JSON ansehen" title="Gespeicherte Klassifikationsaussage"><span class="json-glyph">{ }</span></button></span>`;
 }
 const definition=classificationDefinition(scheme,id),code=definition?.code||String(id||'').split(':').at(-1),label=code+(long&&definition?' · '+definition.label:'');
 const evidence=(fieldId?classificationEvidence(m,scheme,id).find(e=>e.fieldId===fieldId):classificationEvidence(m,scheme,id).sort(compareClassificationEvidence)[0]);
 const main=detailIndex?.get(m.id,'classification-'+id),entry=fieldId?detailIndex?.get(m.id,fieldId):evidence?detailIndex?.get(m.id,evidence.fieldId):main||taxonomyTargets(m.id,scheme).get(id)?.[0];
 const field=entry?.fieldId||fieldId,attrs=`data-class-scheme="${h(scheme)}" data-class-id="${h(id)}" data-measure="${h(m.id)}" data-class-field="${h(field||'')}"`;
 const name=CLASSIFICATION_SCHEMES.find(s=>s.id===scheme)?.label||scheme,contextTitle=evidence?classificationEvidenceTooltip(evidence,data.byId):'';
 const markers=evidence?classificationContextMarkers(evidence).map(marker=>`<span class="classification-context-marker marker-${marker.kind}">${h(marker.label)}</span>`).join(''):'';
 return `<span class="classification-chip scheme-${h(scheme)} ${long?'long':'compact'}" ${anchor?`data-detail-anchor="${h(field)}"`:''} title="${h([name,code,definition?.label,contextTitle].filter(Boolean).join(' · '))}"><button type="button" class="classification-caption" data-class-action="pdf" ${attrs} ${entry?.refs?.length?'':'disabled'} aria-label="${h(code)} – zugrunde liegende Aussage im PDF ansehen"><span class="classification-label-text">${h(label)}</span>${markers}</button><button type="button" data-class-action="taxonomy" ${attrs} aria-label="Taxonomie zu ${h(code)} öffnen" title="Taxonomie und Hierarchie">${hierarchyGlyph}</button><button type="button" data-class-action="pdf" ${attrs} ${entry?.refs?.length?'':'disabled'} aria-label="${h(code)} – zugrunde liegende Aussage im PDF ansehen" title="Passenden Beleg im PDF ansehen">${icon('file')}</button><button type="button" data-class-action="json" ${attrs} ${entry?'':'disabled'} aria-label="${h(code)} – Klassifikationsaussage im JSON ansehen" title="Passende Klassifikationsaussage im JSON"><span class="json-glyph" aria-hidden="true">{ }</span></button></span>`;
}
function searchScopeHTML(state=activeFilters()){
 const current=['code','title','requirements'].includes(state.searchMode)?state.searchMode:'all';
 return `<div class="search-scope-control"><span>Suchen nach</span><div class="search-scope-segments" role="group" aria-label="Suchbereich">${[['all','Alles'],['code','Code'],['title','Titel'],['requirements','Auflagentext']].map(([id,label])=>`<button type="button" data-search-mode="${id}" aria-pressed="${current===id}">${label}</button>`).join('')}</div></div>`;
}
function refreshSearchScope(){const state=activeFilters();for(const b of app.querySelectorAll('[data-search-mode]'))b.setAttribute('aria-pressed',String(b.dataset.searchMode===(state.searchMode||'all')));const input=app.querySelector('[data-filter="q"],[data-combo="q"]');if(input)input.placeholder={all:'Titel, Code, Auflagen und weitere Angaben',code:'Nur Maßnahmencode durchsuchen',title:'Nur Maßnahmentitel durchsuchen',requirements:'Nur Text der anwendbaren Auflagen durchsuchen'}[state.searchMode||'all'];}
function nav(name,label,i,count=''){const active=route.name===name||(route.name==='measure'&&name==='measures');return `<a class="nav-item${active?' active':''}" href="#${name}" ${active?'aria-current="page"':''}>${icon(i)}<span>${label}</span>${count!==''?`<span class="count">${h(count)}</span>`:''}</a>`;}
function developerToggleHTML(){return `<button type="button" class="developer-mode-toggle${developerMode?' active':''}" role="switch" aria-checked="${developerMode}" data-action="toggle-developer-mode" title="Zusätzliche Filter für Katalogversion, Subject-ID und Coverage-Notiz"><span class="developer-mode-track" aria-hidden="true"><span></span></span><span>Entwicklermodus</span></button>`;}
function setDeveloperMode(enabled){
 developerMode=!!enabled;rememberDeveloperMode();
 for(const state of [filters,combo])Object.assign(state,normalizeDeveloperFilters({...state,developerMode}));
 if(!developerMode){developerSearch={devSubject:'',devCoverageNote:''};}
 if(route.name==='measures')writeFilters();else if(route.name==='combinations')writeCombo();
 else if(route.params.has('developerMode')){route.params.delete('developerMode');for(const key of DEVELOPER_FILTER_KEYS)route.params.delete(key);history.replaceState(null,'',path(route.name,Object.fromEntries(route.params)));}
 render();
 notify(developerMode?'Entwicklermodus aktiv. Zusätzliche Filter stehen bei Maßnahmen und Kombinationen bereit.':'Entwicklermodus aus. Die zusätzlichen Filter wurden aufgehoben.');
}
function shell(body,crumb='Maßnahmen'){
 app.innerHTML=`<aside class="sidebar" aria-label="Hauptnavigation"><a class="brand sidebar-brand" href="#measures" aria-label="Deja METT · Maßnahmenübersicht"><span class="sidebar-brand-art"><img class="sidebar-brand-image" src="assets/deja-mett-sidebar.png" alt="Deja METT. Dreimal gewolft, aber immer noch frisch." width="682" height="2048" fetchpriority="high"></span></a><div class="nav-label">Erkunden</div><nav>${nav('measures','Alle Maßnahmen','grid',allLive().length)}${nav('regions','Bundesländer','map')}${nav('periods','Förderperioden','calendar')}${nav('combinations','Kombinationen','link')}${nav('query','Abfragelabor','search')}</nav><div class="nav-label">Nachvollziehen</div><nav>${nav('sources','PDF-Quellen','file',data.documents.length)}${nav('source-supplements','Quellenergänzungen & offene Fragen','book')}${nav('changelog','Changelog','layers')}${nav('about','Daten & Methodik','book')}</nav></aside><div class="workspace"><header class="topbar"><button class="btn subtle icon-only mobile-menu" data-action="menu" aria-label="Navigation öffnen">${icon('menu')}</button><nav class="crumb" aria-label="Brotkrumennavigation"><a href="#measures">Deja METT</a><span aria-hidden="true">/</span><span class="crumb-current" aria-current="page">${h(crumb)}</span></nav>${classificationLabelSettingsHTML(classificationLabelPreferences,{escapeHTML:h,icon:icon('layers')})}${developerToggleHTML()}<span class="data-badge">Datenbasis: Quellenbelege</span></header><main id="main" class="main" tabindex="-1">${body}</main></div>`;
}
function heading(title,description,action=''){return `<div class="page-head"><div><h1>${h(title)}</h1><p>${description}</p></div>${action}</div>`;}
function stats(){const live=allLive();return `<div class="stats">${[[live.length,'Maßnahmenfassungen','layers'],[unique(live.flatMap(measureRegionIds)).length,'Bundesländer mit Daten','map'],[unique(live.map(m=>m.period_id)).length,'Förderperioden mit Daten','calendar'],[data.documents.length,'Original-PDFs · '+DE.format(data.documents.reduce((s,d)=>s+d.page_count,0))+' Seiten','file']].map(([n,t,i])=>`<div class="stat"><div class="stat-icon">${icon(i)}</div><div><span class="stat-number">${DE.format(n)}</span><span class="stat-label">${t}</span></div></div>`).join('')}</div>`;}
function readFilters(params=route.params){
 const f=defaults();
 for(const k of Object.keys(f)){
  if(k==='rules'){try{const r=JSON.parse(params.get('rules')||'[]');f.rules=Array.isArray(r)?r.filter(x=>x&&typeof x==='object').slice(0,20).map(normalizeRule):[];}catch{f.rules=[];}}
  else if(k==='classFacets'){try{f.classFacets=normalizeClassificationFacets(JSON.parse(params.get(k)||'{}'));}catch{f.classFacets={};}}
  else if(k==='classHierarchy'){try{f.classHierarchy=normalizeClassificationHierarchy(JSON.parse(params.get(k)||'{}'));}catch{f.classHierarchy=normalizeClassificationHierarchy({});}}
  else if(k===ANIMAL_SCHEME)f[k]=selectedAnimalClasses(params.getAll(k));
  else if(k==='animalView')f[k]=normalizeAnimalView(params.get(k),'');
  else if(k==='searchMode')f.searchMode=['code','title','requirements'].includes(params.get(k))?params.get(k):'all';
  else if(k==='developerMode')f.developerMode=params.has(k)?['1','true'].includes(params.get(k)):developerMode;
  else f[k]=params.get(k)||'';
 }
 return {...f,...normalizeDeveloperFilters(f)};
}
function filterParams(state){
 const p=new URLSearchParams();
 for(const key of Object.keys(defaults())){
  const value=state[key];
  if(key==='developerMode'){if(normalizeDeveloperFilters(state).developerMode)p.set(key,'1');continue;}
  if(DEVELOPER_FILTER_KEYS.includes(key)){if(normalizeDeveloperFilters(state).developerMode&&value)p.set(key,value);continue;}
  if(key==='rules'){if(value?.length)p.set(key,JSON.stringify(value.map(normalizeRule)));}
  else if(key==='classFacets'){
   const normalized=normalizeClassificationFacets(value),selected={};
   for(const {id} of CLASSIFICATION_SCHEMES)if(Object.values(normalized[id]||{}).some(v=>Array.isArray(v)?v.length:!!v))selected[id]=normalized[id];
   if(Object.keys(selected).length)p.set(key,JSON.stringify(selected));
  }
  else if(key===ANIMAL_SCHEME){for(const id of selectedAnimalClasses(value))p.append(key,id);}
  else if(key==='animalView'){if(normalizeAnimalView(value,''))p.set(key,normalizeAnimalView(value));}
  else if(key==='classHierarchy'){const hierarchy=normalizeClassificationHierarchy(value);if(state.jrc&&hierarchy.jrc==='direct'||hierarchy[ANIMAL_SCHEME]==='direct')p.set(key,JSON.stringify(hierarchy));}
  else if(value&&(key!=='searchMode'||value!=='all'))p.set(key,value);
 }
 return p;
}
function writeFilters(){const p=filterParams(filters);route={name:'measures',params:p};history.replaceState(null,'','#measures'+(p.size?'?'+p:''));}
function activeFilters(){return route.name==='combinations'?combo:filters;}
const classificationFacetLabels=CLASSIFICATION_FACET_LABELS;
function classificationDefinition(scheme,id){const row=(data.vocabularies[scheme]||[]).find(row=>row.id===id);return row?{...row,label:taxonomyLabel(row,getTaxonomyLanguage(scheme))}:undefined;}
function classificationCode(scheme,id){if(Array.isArray(id))return id.map(value=>classificationCode(scheme,value)).join(', ');if(id===UNMAPPED_ANIMAL)return 'Abdeckungslücken';return classificationDefinition(scheme,id)?.code||String(id||'').split(':').at(-1);}
function classificationFacetHTML(scheme,field,current,state){
 const selected=Array.isArray(current)?current:current?[current]:[],list=[...(field.options||[])];
 for(const value of selected)if(!list.some(option=>String(option.value)===String(value)||option.selectedValues?.includes(value)))list.push({value,label:'Gespeicherter Wert',count:0,unavailable:true});
 const retained=field.retained?' class-facet-retained':'';
 return `<fieldset class="class-facet${retained}" data-class-facet-group="${h(field.key)}"><legend>${h(field.label||classificationFacetLabels[field.key]||field.key)}</legend>${field.retained?'<p class="help">Gespeicherte Einschränkung. Du kannst sie hier entfernen.</p>':''}<div class="class-facet-options">${list.map(option=>{const checked=selected.includes(String(option.value)),unavailable=option.unavailable||option.count===0;return `<label class="class-facet-option${checked?' selected':''}${unavailable?' unavailable':''}" title="${h(option.label+(option.details?.length?' · Quellenvarianten: '+option.details.join(' · '):'')+(unavailable?' · aktuell keine Treffer':''))}"><input type="checkbox" data-class-scheme="${h(scheme)}" data-class-facet="${h(field.key)}" value="${h(option.value)}"${option.selectedValues?` data-class-selected-values="${h(JSON.stringify(option.selectedValues))}"`:''} ${checked?'checked':''} ${unavailable&&!checked?'disabled':''}><span>${h(option.label)}</span>${Number.isFinite(option.count)?`<small aria-label="${option.count} Maßnahmen">${DE.format(option.count)}</small>`:''}</label>`;}).join('')}</div>${selected.length?`<button type="button" class="class-facet-clear" data-clear-class-facet="${h(field.key)}" data-class-scheme="${h(scheme)}">Auswahl aufheben</button>`:''}</fieldset>`;
}
function classificationHierarchyHTML(scheme,state,scope){
 const hierarchy=classificationHierarchyOptions(scope,state,scheme);if(!hierarchy)return '';
 return `<fieldset class="classification-hierarchy"><legend>Einbezogene Kategorien</legend><div class="classification-hierarchy-options">${hierarchy.options.map(option=>`<label class="${hierarchy.mode===option.value?'selected':''}"><input type="radio" name="classification-hierarchy-${h(scheme)}" data-class-hierarchy="${h(scheme)}" value="${h(option.value)}" ${hierarchy.mode===option.value?'checked':''}><span>${h(option.label)}</span>${Number.isFinite(option.count)?`<small>${DE.format(option.count)}</small>`:''}</label>`).join('')}</div>${hierarchy.note?`<p class="help">${h(hierarchy.note)}</p>`:''}</fieldset>`;
}
function classificationFacetsHTML(scheme,state=activeFilters()){
 const scope=route.name==='combinations'&&(!state.region||!state.period)?[]:allLive();
 const fields=[...classificationFacetOptions(scope,state,scheme)],selected=normalizeClassificationFacets(state.classFacets)[scheme]||{};
 for(const key of Object.keys(selected))if(selected[key]?.length&&!fields.some(field=>field.key===key))fields.push({key,label:classificationFacetLabels[key],options:[],retained:true});
 const hierarchy=classificationHierarchyHTML(scheme,state,scope);
 if(scheme===ANIMAL_SCHEME){
  const view=normalizeAnimalView(state.animalView,''),active=Object.values(selected).some(values=>values.length);
  return renderAnimalFacets({view,hierarchy,active,
   fields:fields.map(field=>classificationFacetHTML(scheme,field,selected[field.key]||[],state)).join('')});
 }
 if(!fields.length&&!hierarchy)return '';
 const active=Object.values(selected).some(values=>values.length);
 return `<div class="classification-facets" data-class-facets="${h(scheme)}">${hierarchy}<details class="classification-context-filters" ${active?'open':''}><summary>Kontextfilter${active?' · Auswahl aktiv':''}</summary>${fields.length?`<p class="classification-facets-title">${state[scheme]?`Auswahl für <strong>${h(classificationCode(scheme,state[scheme]))}</strong> verfeinern`:'Klassifikationsaussagen nach ihrem Kontext finden'}</p>${fields.map(field=>classificationFacetHTML(scheme,field,selected[field.key]||[],state)).join('')}`:'<p class="help">Aktuell keine zusätzlich unterscheidbaren Werte.</p>'}<p class="help classification-facet-help">Mehrere Häkchen in einem Feld: ODER. Verschiedene Felder müssen in derselben Klassifikationsaussage belegt sein. Diese Suche filtert die Maßnahmenmenge.</p></details></div>`;
}
function classificationFiltersHTML(state=activeFilters(),onlyScheme=null){
 return CLASSIFICATION_SCHEMES.filter(item=>!onlyScheme||item.id===onlyScheme).map(({id,label,shortLabel})=>{
  if(id===ANIMAL_SCHEME)return animalPickerHTML(state);
  const language=getTaxonomyLanguage(id),title=taxonomyLabel(data.taxonomies?.schemes?.[id],language)||label;
  const defs=classificationCountOptions(allLive(),state,id).map(d=>({...d,label:taxonomyLabel(d,language)})),selected=defs.find(d=>d.id===state[id]||d.code===state[id]);
  const rows=defs.map(d=>`<button type="button" role="option" data-select-class="${h(id)}" data-class-value="${h(d.id)}" data-class-search="${h(norm(taxonomySearchText(d)))}" aria-selected="${selected?.id===d.id}" ${d.disabled?'disabled':''}><span class="classification-option-text" lang="${language}" style="padding-left:${Math.min(d.depth||0,4)*9}px"><strong>${h(d.code)}</strong> · ${h(d.label)}${d.namespace?`<small class="class-namespace">${h(d.namespace)}</small>`:''}</span><span class="classification-count" aria-label="${d.count} Maßnahmen">${DE.format(d.count)}</span></button>`).join('');
  // The hidden native control retains form/automation compatibility.
  return `<div class="classification-picker" data-class-picker="${h(id)}"><div class="classification-picker-head"><span id="picker-label-${h(id)}" lang="${language}">${h(title)}</span><div class="classification-picker-actions">${taxonomyLanguageToggle(id,language,'filter')}<button type="button" data-open-taxonomy="${h(id)}" title="Vollständige Taxonomie ansehen" aria-label="Vollständige ${h(shortLabel)}-Taxonomie ansehen">${hierarchyGlyph}</button></div></div><select class="classification-native" data-filter="${h(id)}" tabindex="-1" aria-hidden="true">${options(defs.map(d=>({value:d.id,label:d.code+' · '+d.label+' ('+d.count+')',disabled:d.disabled})),state[id],`Alle ${shortLabel}-Codes`)}</select><details><summary aria-labelledby="picker-label-${h(id)}"><span lang="${language}">${selected?h(selected.code+' · '+selected.label):`Alle ${h(shortLabel)}-Codes`}</span>${selected?`<span class="classification-count">${selected.count}</span>`:''}</summary><input class="class-search" type="search" data-search-class="${h(id)}" aria-label="${h(shortLabel)}-Klassifikationen durchsuchen" placeholder="Code / Label · Deutsch & English …"><div class="classification-options" role="listbox" aria-labelledby="picker-label-${h(id)}"><button type="button" role="option" data-select-class="${h(id)}" data-class-value="" aria-selected="${!state[id]}"><span class="classification-option-text">Alle ${h(shortLabel)}-Codes</span></button>${rows}</div></details></div>${classificationFacetsHTML(id,state)}`;
 }).join('');
}
function animalPickerHTML(state){
 const language=getTaxonomyLanguage(ANIMAL_SCHEME);
 const definitions=classificationCountOptions(allLive(),state,ANIMAL_SCHEME).map(row=>({...row,label:taxonomyLabel(row,language)}));
 return renderAnimalPicker({state,definitions,language,hierarchyGlyph,
  languageToggle:taxonomyLanguageToggle(ANIMAL_SCHEME,language,'filter'),
  facets:classificationFacetsHTML(ANIMAL_SCHEME,state)});
}
function refreshClassificationLanguage(scheme,{focusControl=false}={}){
 const previous=app.querySelector(`[data-class-picker="${scheme}"]`);
 if(previous){
  const wasOpen=previous.querySelector('details')?.open,query=previous.querySelector('.class-search')?.value||'',scrollTop=previous.querySelector('.classification-options')?.scrollTop||0;
  const holder=document.createElement('div');holder.innerHTML=classificationFiltersHTML(activeFilters(),scheme);
  const next=holder.querySelector('[data-class-picker]');
  if(next){
   if(taxonomyDialog?.trigger&&previous.contains(taxonomyDialog.trigger))taxonomyDialog.trigger=next.querySelector('[data-open-taxonomy]');
   previous.replaceWith(next);next.querySelector('details').open=wasOpen;
   next.querySelector('.class-search').value=query;
   for(const row of next.querySelectorAll('[data-class-search]'))row.hidden=!row.dataset.classSearch.includes(norm(query));
   next.querySelector('.classification-options').scrollTop=scrollTop;
   if(focusControl)next.querySelector(`[data-class-language="${getTaxonomyLanguage(scheme)}"]`)?.focus({preventScroll:true});
  }
 }
 for(const chip of app.querySelectorAll(`.classification-chip.scheme-${scheme}`)){
  const caption=chip.querySelector('.classification-caption'),id=caption?.dataset.classId,definition=classificationDefinition(scheme,id);if(!definition)continue;
  const label=caption.querySelector('.classification-label-text');if(label)label.textContent=definition.code+(chip.classList.contains('long')?' · '+definition.label:'');
  const m=data.byId.get(caption.dataset.measure),evidence=m&&classificationEvidence(m,scheme,id).find(row=>row.fieldId===caption.dataset.classField);
  chip.title=[taxonomyLabel(data.taxonomies?.schemes?.[scheme],getTaxonomyLanguage(scheme)),definition.code,definition.label,evidence?classificationEvidenceTooltip(evidence,data.byId):''].filter(Boolean).join(' · ');
 }
}
function refreshClassificationFilters(focus=null){
 const snapshots=[...app.querySelectorAll('[data-class-picker]')].map(el=>({scheme:el.dataset.classPicker,open:el.querySelector('details')?.open,query:el.querySelector('.class-search')?.value||'',scroll:el.querySelector('.classification-options')?.scrollTop||0}));
 const el=document.getElementById('classification-filters');if(el)el.innerHTML=classificationFiltersHTML();
 for(const snapshot of snapshots){const picker=el?.querySelector(`[data-class-picker="${snapshot.scheme}"]`);if(!picker)continue;picker.querySelector('details').open=snapshot.open;picker.querySelector('.class-search').value=snapshot.query;for(const option of picker.querySelectorAll('[data-class-search]'))option.hidden=!option.dataset.classSearch.includes(norm(snapshot.query));picker.querySelector('.classification-options').scrollTop=snapshot.scroll;}
 if(focus){
  const selector=focus.view?`[data-animal-view="${focus.view}"]`:focus.selection?`[data-select-class="${focus.scheme}"][data-class-value="${focus.value}"]`:focus.hierarchy?`[data-class-hierarchy="${focus.scheme}"]`:focus.field?`[data-class-scheme="${focus.scheme}"][data-class-facet="${focus.field}"]`:`[data-filter="${focus.scheme}"]`;
  const candidates=[...document.querySelectorAll(selector)],target=candidates.find(node=>focus.value!=null&&node.value===focus.value)||candidates[0];(target?.classList?.contains('classification-native')?app.querySelector(`[data-class-picker="${focus.scheme}"] summary`):target)?.focus({preventScroll:true});
 }
}
function ruleScopeMeasures(state=activeFilters()){
 if(route.name==='combinations'&&(!state.region||!state.period))return [];
 return filterMeasures(allLive(),{...state,rules:[]});
}
function ruleSelect(label,name,list,current,empty){
 const available=list||[],found=available.some(item=>String(item.value)===String(current));
 const legacyLabel=filterOptionLabel(name,current);
 const fallback=current&&!found?`<option value="${h(current)}" selected disabled>${h(legacyLabel)} · aktuell keine Treffer</option>`:'';
 const selected=available.find(item=>String(item.value)===String(current));
 const concept=selected?.definition?selected:subjectConcept(name,current),definition=concept?.definition||'';
 return `<label class="field"><span>${h(label)}</span><select data-rule="${h(name)}" title="${h([selected?.label||legacyLabel||empty,definition].filter(Boolean).join(' · '))}" ${!available.length&&!current?'disabled':''}>${options(available,current,available.length?empty:'Keine passenden Werte')}${fallback}</select>${current&&definition?`<small class="concept-definition">${h(definition)}</small>`:''}</label>`;
}
function conceptSuggestionsHTML(index,query,facets){
 if(!norm(query))return '';
 const found=searchSubjectConcepts(query),available=found.filter(item=>(facets[subjectGroups[item.field]]||[]).some(option=>option.value===item.id));
 return available.length?`<p class="help">Begriff auswählen – gespeichert wird seine feste ID.</p>${available.slice(0,12).map(item=>`<button type="button" class="concept-suggestion" data-rule-concept="${h(item.field)}" data-concept-id="${h(item.id)}" data-concept-rule="${index}" title="${h(item.definition||item.label)}"><strong>${h(item.label)}</strong><small>${h(subjectRoles[item.field])} · <code>${h(item.id)}</code></small></button>`).join('')}${available.length>12?'<p class="help">Weitere Begriffe vorhanden; Suche eingrenzen.</p>':''}`:`<p class="help">${found.length?'Kein passender Begriff in dieser Faktenauswahl. Vorherige Felder gegebenenfalls lockern.':'Kein kontrollierter Begriff gefunden. Der Originaltext bleibt über die Suche zugänglich.'}</p>`;
}
function conceptSearchHTML(index,facets){
 const query=conceptQueries.get(index)||'';
 return `<div class="concept-picker"><label class="field"><span>Begriff oder Synonym finden</span><input type="search" data-concept-query="${index}" value="${h(query)}" placeholder="z. B. Kalkung, Festmist" autocomplete="off" aria-controls="concept-suggestions-${index}"></label><div id="concept-suggestions-${index}" class="concept-suggestions" aria-live="polite">${conceptSuggestionsHTML(index,query,facets)}</div></div>`;
}
function ruleUsesDate(rule){return rule.dimension==='date'||['date','month_day'].includes(rule.unit);}
function ruleValueHTML(rule){
 if(!ruleUsesDate(rule))return inputField('Wert (optional)','value',rule.value,'z. B. 12','data-rule');
 const value=String(rule.value||''),recurring=/^\d{2}-\d{2}$/.test(value),parts=/^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
 let validDate=false;
 if(parts){const [,year,month,day]=parts.map(Number),leap=year%4===0&&(year%100!==0||year%400===0),days=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31];validDate=year>0&&month>=1&&month<=12&&day>=1&&day<=days[month-1];}
 if(!value||validDate)return inputField('Datum des Vorgangs','value',value,'','data-rule','date');
 return inputField(recurring?'Jährlicher Termin (MM-TT)':'Datum (JJJJ-MM-TT oder MM-TT)','value',value,recurring?'MM-TT, z. B. 06-01':'z. B. 2026-06-01 oder 06-01','data-rule','text').replace('inputmode="decimal"','inputmode="text"');
}
function ruleHTML(input,index,scope=ruleScopeMeasures()){
 const rule=normalizeRule(input),facets=ruleOptions(scope,rule,data),dim=rule.dimension,numeric=!['action','category'].includes(dim);
 const detailFields=[['property','Eigenschaft','properties','Alle Eigenschaften'],['reference','Bezugspunkt','references','Alle Bezugspunkte'],['material','Material / Stoff','materials','Alle Materialien'],['method','Verfahren','methods','Alle Verfahren'],['event','Ereignis','events','Alle Ereignisse'],['basis','Bezugsgröße','bases','Alle Bezugsgrößen'],['mapping','Begriffszuordnung','mappings','Jeder Zuordnungsstand'],['position','Regelposition','positions','Alle Regelpositionen']];
 const details=detailFields.filter(([field,,group])=>facets[group]?.length||rule[field]);
 return `<div class="rule" data-rule-index="${index}"><div class="rule-head"><span>Bedingung ${index+1}</span><button class="remove-rule" data-remove-rule="${index}" aria-label="Bedingung ${index+1} entfernen">×</button></div>${conceptSearchHTML(index,facets)}${ruleSelect('Bedeutung','modality',facets.modalities,rule.modality,'Alle Bedeutungen')}${ruleSelect('Merkmal','dimension',facets.dimensions,dim,'Alle Merkmale')}${facets.animals?.length||rule.animal?ruleSelect('Tierart','animal',facets.animals,rule.animal,'Alle Tierarten'):''}${numeric?ruleSelect('Einheit','unit',facets.units,rule.unit,'Alle Einheiten'):''}${ruleSelect('Bezug / Thema','topic',facets.topics,rule.topic,'Alle Bezüge')}${rule.topic||rule.action?ruleSelect('Tätigkeit (optional)','action',facets.actions,rule.action,'Alle Tätigkeiten'):''}${rule.topic||rule.object?ruleSelect('Gegenstand / Fläche (optional)','object',facets.objects,rule.object,'Alle Gegenstände'):''}${details.length?`<details class="rule-concept-details" ${details.some(([field])=>rule[field])?'open':''}><summary>Weitere Begriffsmerkmale</summary>${details.map(([field,label,group,empty])=>ruleSelect(label,field,facets[group],rule[field],empty)).join('')}</details>`:''}${rule.topic||rule.context?ruleSelect('Genauer Originalbezug (optional)','context',facets.contexts,rule.context,'Alle Originalbezüge dieser Auswahl'):''}${numeric?ruleValueHTML(rule):''}${numeric?selectField('Wert vergleichen als','mode',[{value:'satisfies',label:'Wert erfüllt die einzelne Bedingung'},{value:'threshold_eq',label:'Grenzwert der Auflage = Eingabe'},{value:'threshold_gte',label:'Grenzwert der Auflage ≥ Eingabe'},{value:'threshold_lte',label:'Grenzwert der Auflage ≤ Eingabe'}],rule.mode||'satisfies','Auswählen','data-rule'):''}${!ruleIsActive(rule)?'<p class="help rule-inactive">Noch keine Einschränkung gewählt.</p>':''}</div>`;
}
function ruleConnectorHTML(index,connector){
 const isOr=connector==='or',label=isOr?'ODER':'UND',next=isOr?'UND':'ODER';
 return `<div class="rule-connector-wrap ${isOr?'or':'and'}"><button type="button" class="rule-connector ${isOr?'or':'and'}" data-rule-connector="${index}" aria-label="Verknüpfung vor Bedingung ${index+1}: ${label}. Zu ${next} ändern." title="Anklicken: zu ${next} ändern">${label}<span aria-hidden="true"> ⇄</span></button></div>`;
}
function semanticRulesHTML(state=activeFilters()){
 const rules=state.rules||[],scope=ruleScopeMeasures(state);if(!rules.length)return '';
 const groups=[];let current=[],previousActive=false;
 rules.forEach((rule,index)=>{
  const active=ruleIsActive(rule),joinsPrevious=active&&previousActive;
  if(joinsPrevious&&rule.connector==='or'){groups.push(current);current=[];}
  current.push({rule,index,active,joinsPrevious});if(active)previousActive=true;
 });groups.push(current);
 const formula=ruleExpressionSummary(rules);
 return `${rules.length>1?`<p class="rule-formula" aria-label="Filterverknüpfung">${h(formula)}</p>`:''}${groups.map((group,groupIndex)=>`${groupIndex?ruleConnectorHTML(group[0].index,'or'):''}<div class="rule-group${groups.length>1?' alternative':''}" ${groups.length>1?`role="group" aria-label="Alternative ${groupIndex+1}"`:''}>${groups.length>1?`<span class="rule-group-label">Alternative ${groupIndex+1}</span>`:''}${group.map(({rule,index,active,joinsPrevious},at)=>`${at&&joinsPrevious?ruleConnectorHTML(index,'and'):index&&!active?'<p class="rule-pending-connector">Ohne Filterwirkung, bis eine Auswahl getroffen ist.</p>':''}${ruleHTML(rule,index,scope)}`).join('')}</div>`).join('')}`;
}
function refreshSemanticRules(focus=null){
 const el=document.getElementById('semantic-rules');if(el)el.innerHTML=semanticRulesHTML();
 if(focus)document.querySelector(`[data-rule-index="${focus.index}"] [data-rule="${focus.field}"]`)?.focus({preventScroll:true});
 const count=document.querySelector('[data-rule-count]');if(count)count.textContent=String((activeFilters().rules||[]).length);
}
function measureFacets(state=filters){
 const regionRows=allLive().filter(m=>!state.region||measureHasRegion(m,state.region));
 const periodIds=new Set(regionRows.map(m=>m.period_id));
 const periodRows=regionRows.filter(m=>!state.period||m.period_id===state.period);
 const programRows=periodRows.filter(m=>!state.program||m.program===state.program);
 return {periods:data.periods.filter(p=>periodIds.has(p.id)).map(p=>({value:p.id,label:p.label})),programs:unique(periodRows.map(m=>m.program)),editions:unique(programRows.map(m=>m.edition))};
}
function normalizeMeasureFilters(changed=''){
 let facets=measureFacets();
 if(changed==='region'&&filters.period&&!facets.periods.some(p=>p.value===filters.period))filters.period='';
 facets=measureFacets();if(filters.program&&!facets.programs.includes(filters.program))filters.program='';
 facets=measureFacets();if(filters.edition&&!facets.editions.includes(filters.edition))filters.edition='';
}
function updateMeasureFacets(){
 const facets=measureFacets();
 for(const [name,key,empty] of [['period','periods','Alle verfügbaren Förderperioden'],['program','programs','Alle verfügbaren Programme'],['edition','editions','Alle verfügbaren Fassungen']]){
  const el=document.querySelector(`[data-filter="${name}"]`);if(!el)continue;const list=facets[key];
  const missing=name==='period'&&filters.period&&!list.some(p=>p.value===filters.period),label=list.length?empty:'Keine passenden Werte verfügbar';
  el.innerHTML=options(list,filters[name],label)+(missing?`<option value="${h(filters.period)}" selected disabled>${h(periodName(filters.period))} · noch keine Daten</option>`:'');el.disabled=!list.length;
 }
}
function updateActiveFacets(){
 if(route.name!=='combinations'){updateMeasureFacets();return;}
 const el=document.querySelector('[data-filter="edition"]');if(!el)return;
 const list=measureFacets(combo).editions;
 el.innerHTML=options(list,combo.edition,list.length?'Alle verfügbaren Fassungen':'Keine passenden Werte verfügbar');el.disabled=!list.length;
}
function sanitizeActiveRules(changed=''){
 const state=activeFilters(),scope=ruleScopeMeasures(state);
 state.rules=(state.rules||[]).map(rule=>sanitizeRule(rule,scope,changed,data));
}
function applyFilterUpdate({refreshRules=false,focus=null,classFocus=null,developerFocus=null}={}){
 page=1;
 if(route.name==='combinations'){normalizeCombo();writeCombo();renderComboBody();}
 else{writeFilters();renderResults();}
 refreshClassificationFilters(classFocus);
 refreshDeveloperFilters(developerFocus);
 if(refreshRules)refreshSemanticRules(focus);
}
function requirementHistoryHTML(r,m){
 const previous=m.requirementHistory?.get(r.id)||[];
 if(!previous.length)return '';
 return `<details class="requirement-history"><summary>Datenhistorie · ${previous.length} frühere${previous.length===1?'r Datensatz':' Datensätze'} abgelöst</summary><p>Diese geprüfte Quellenfassung ersetzt frühere Einträge in den Auflagenlisten und Filtern. Die ursprünglichen Datensätze bleiben im JSON nachvollziehbar.</p>${previous.map(old=>`<div class="requirement-history-entry"><p>${h(old.lifecycle.reason)}</p>${jsonButton(m.id,'history:'+old.id,[],'Abgelösten Datensatz '+old.id+' ansehen')}</div>`).join('')}</details>`;
}
function normalizedSubjectHTML(fact,requirementId=''){
 const parts=normalizedSubjectParts(fact),status=factSearchStatus(requirementId,fact.id);
 const warning=status?.indexable===false?`<p class="fact-search-note"><strong>Im strukturierten Faktenfilter nicht enthalten:</strong> ${h(status.reason||'Die Quellenbindung oder Struktur dieser Angabe ist noch ungeklärt.')} Der Originalbeleg und die gespeicherten Detaildaten bleiben zugänglich.</p>`:'';
 if(!parts.length)return warning;
 return `<dl class="normalized-subject" aria-label="Strukturierter Bezug">${parts.map(part=>`<div><dt>${h(part.label)}</dt><dd title="${h([part.definition,part.scope_note].filter(Boolean).join(' '))}">${h(part.value)}${part.id?` <code class="concept-id">${h(part.id)}</code>`:''}</dd></div>`).join('')}</dl>${warning}`;
}
function segmentedFactChip(fact,label,refs,measureId,fieldId){
 const descriptor=resolveDetail(measureId,fieldId,refs,label);
 const source=refs?.length?`<button type="button" class="fact-source-shortcut" ${sourceFactAttrs(refs,measureId,label,fieldId)} title="Fundstelle dieses Fakts im PDF anzeigen" aria-label="PDF-Fundstelle zu ${h(label)}">${icon('file')}</button>`:'';
 return `<span class="fact-chip-with-source">${factSegmentsHTML(fact,{descriptor,label})}${source}</span>`;
}
function requirementHTML(r,index,m){
 const view=requirementStructuredView(r),facts=new Map(view.facts.map(f=>[f.id,f]));
 const modality={obligation:'Verpflichtung',prohibition:'Verbot',permission:'Erlaubnis',condition:'Bedingung',consequence:'Folge',definition:'Definition',exception:'Ausnahme'};
 const chips=(r.structured?.facts||[]).map(raw=>{const f=facts.get(raw.id),label=f?.label||raw.subject?.label||'Fakt',refs=f?.source_refs?.length?f.source_refs:r.source_refs;return segmentedFactChip(raw,label,refs,m.id,raw.id);});
 for(const [i,c] of (r.constraints||[]).entries())if(!c.fact_id||!facts.has(c.fact_id)){
  const refs=c.source_refs?.length?c.source_refs:r.source_refs,label=constraintText(c),fid=`constraint:${r.id}:${i}`;
  chips.push(segmentedFactChip(c,label,refs,m.id,fid));
 }
 const structured=view.facts.length||view.rules.length?`<details class="structured-meaning"><summary><span>Strukturierte Bedeutung</span><small>${view.facts.length} ${view.facts.length===1?'Fakt':'Fakten'} · ${view.rules.length} ${view.rules.length===1?'Regel':'Regeln'}</small><span class="tag ${view.partial?'note':''}">${view.partial?'Teilweise strukturiert':'Strukturiert'}</span></summary>${view.partial?'<p class="structured-note">Diese Darstellung beruht auf den gespeicherten Fakten und Regeln. Noch offene Textanteile und Kontextbezüge bleiben im Quelltext und im Prüfstatus nachvollziehbar.</p>':''}<div class="structured-facts">${view.facts.map(f=>`<div class="structured-fact" data-detail-anchor="${h(f.id)}"><span class="tag gray">${h(modality[f.modality]||'Fakt')}</span><p class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(f.source_refs?.length?f.source_refs:r.source_refs,m.id,f.label,f.id)}>${h(f.label)}</p>${sourceButton(f.source_refs?.length?f.source_refs:r.source_refs,'Quelle',m.id,f.label,f.id)}${normalizedSubjectHTML(f,r.id)}</div>`).join('')}</div>${view.rules.length?`<h3>Zusammenhänge, Bedingungen & Ausnahmen</h3><ol class="structured-rules">${view.rules.map(rule=>`<li data-detail-anchor="${h(rule.id)}"><div class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(rule.source_refs?.length?rule.source_refs:r.source_refs,m.id,rule.label,rule.id)}>${h(rule.label)}</div>${sourceButton(rule.source_refs?.length?rule.source_refs:r.source_refs,'Quelle',m.id,rule.label,rule.id)}</li>`).join('')}</ol>`:''}</details>`:'';
 const state=reviewState(r),reason=r.review?.reason||(view.facts.length?'Fakten sind vorstrukturiert; eine gesonderte Einzelprüfung ist für diesen Absatz noch nicht dokumentiert.':'Dieser Absatz hat noch keinen dokumentierten Einzelprüfstatus.');
 if(r.role==='source_context')return `<div class="source-context" data-review-status="${h(state)}" data-detail-anchor="${h(r.id)}"><div class="source-context-header"><span class="review-tag reviewed_context">Quellenkontext</span>${state!=='reviewed_context'?`<span class="review-tag ${h(state)}">${h(REVIEW_LABELS[state]||state)}</span>`:''}${sourceButton(r.source_refs,'Quelle',m.id,r.text,r.id)}</div><p class="fact-click" tabindex="0" role="button" ${sourceFactAttrs(r.source_refs,m.id,r.text,r.id)}>${h(r.text)}</p><details><summary>Prüfbegründung</summary><p>${h(r.review?.reason||'Einleitung zu den nachfolgenden Quellenangaben.')}</p>${jsonButton(m.id,'review:'+r.id)}</details>${chips.length?`<div class="constraints" aria-label="Filterbare Kontextfakten">${chips.join('')}</div>`:''}${structured}${requirementHistoryHTML(r,m)}</div>`;
 return `<div class="requirement" id="${h(r.id)}" data-detail-anchor="${h(r.id)}"><div class="requirement-header"><span class="req-number" aria-label="Auflage ${index+1}">${index+1}</span><p class="fact-click" tabindex="0" role="button" ${sourceFactAttrs(r.source_refs,m.id,r.text,r.id)}>${h(r.text)}</p>${sourceButton(r.source_refs,'Quelle',m.id,r.text,r.id)}</div>${chips.length?`<div class="constraints" aria-label="Filterbare Fakten">${chips.join('')}</div>`:''}<div class="req-review" data-review-status="${h(state)}"><span class="review-tag ${h(state)}">${h(REVIEW_LABELS[state]||state)}</span><span class="review-reason">${h(reason)}</span>${r.review?jsonButton(m.id,'review:'+r.id):''}</div>${r.context_prefixes?.length?'<div class="context-references">Einleitung und Einzelpunkt sind gemeinsam belegt; die PDF zeigt alle zugehörigen Textstellen.</div>':''}${structured}${requirementHistoryHTML(r,m)}</div>`;
}
function requirementListHTML(rows,m){let number=0;return rows.map(r=>requirementHTML(r,r.role==='source_context'?number:number++,m)).join('');}
function scopedRequirementListHTML(entries,m){
 let number=0;
 const groups=new Map();
 for(const entry of entries){const key=entry.assignment.group_id||entry.assignment.label||entry.assignment.scope;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(entry);}
 return [...groups.values()].map(rows=>{
  const a=rows[0].assignment,g=a.group||{},parentId=a.parent_measure_id||g.parent_measure_id,parent=parentId&&data.byId.get(parentId);
  const title=a.scope==='direct'?'':g.label||a.label||REQUIREMENT_SCOPE_LABELS[a.scope];
  const heading=title?`<header class="requirement-group-header"><h3>${h(title)}</h3>${parent?`<a href="${path('measure',{id:parent.id})}">Basismaßnahme ${h(parent.code||'')} · ${h(parent.title)}</a>`:a.scope==='parent'?'<p>Unmittelbar übergeordneter Abschnitt der Originalquelle.</p>':''}${g.edition?`<p>${h(g.edition)}</p>`:''}</header>`:'';
  return `<section class="requirement-source-group" aria-label="${h(title||'Auflagen dieser Maßnahme')}">${heading}${rows.map(({requirement:r,assignment:s})=>{
   const label=REQUIREMENT_SCOPE_LABELS[s.scope]||REQUIREMENT_SCOPE_LABELS.unresolved;
   const explanation=s.reason||s.rationale||'';
   return `<div class="scoped-requirement" data-requirement-scope="${h(s.scope)}"><div class="requirement-scope-line" data-detail-anchor="scope:${h(r.id)}"><span class="scope-badge ${h(s.scope)}">${h(label)}</span>${s.index!=null?`<details class="scope-explanation"><summary>Zuordnung</summary><p>${h(explanation)}</p>${sourceButton(s.source_refs||r.source_refs,'Beleg zur Zuordnung',m.id,explanation,'scope:'+r.id)}</details>`:''}</div>${requirementHTML(r,r.role==='source_context'?number:number++,m)}</div>`;
  }).join('')}</section>`;
 }).join('');
}
function requirementPanelsHTML(m){
 const buckets=partitionRequirements(m),visible=REQUIREMENT_SCOPE_ORDER.filter(s=>s!=='unresolved'||buckets[s].length);
 const requested=route.params.get('tab'),field=route.params.get('field'),target=field&&resolveDetail(m.id,field);
 const preferred=target?.requirementTab||requested||'direct',active=visible.includes(preferred)?preferred:'direct';
 const counts=scope=>buckets[scope].filter(e=>e.requirement.role!=='source_context').length;
 const notes={direct:'Nur die Bedingungen, die diese konkrete Maßnahme oder Variante beschreiben.',parent:'Auflagen einer ausdrücklich vorausgesetzten Basismaßnahme oder des unmittelbar übergeordneten Quellenabschnitts. Der jeweilige Parent steht über der Liste.',common:'Allgemeine Voraussetzungen und Regeln für ein Programm oder eine größere Maßnahmengruppe. Sie sind getrennt von den eigenen und unmittelbar geerbten Auflagen aufgeführt.',unresolved:'Der genaue Geltungsbereich ist noch nicht eindeutig belegt. Diese Angaben werden deshalb gesondert gezeigt.'};
 return `<section class="section-card requirement-section" id="requirements"><h2>${icon('check')} Auflagen nach Geltungsbereich</h2>${target?.redirectedFrom?`<div class="requirement-redirect" role="status">Der verlinkte ältere Datensatz wurde abgelöst. ${target.replacementIds.length===1?'Hier ist die zugehörige Quellenfassung.':'Die zugehörigen Quellenfassungen sind:'} ${target.replacementIds.length>1?target.replacementIds.map(id=>`<a href="${path('measure',{id:m.id,field:id})}">${h(m.requirements.find(r=>r.id===id)?.text||id)}</a>`).join(' · '):''}</div>`:''}<div class="requirement-tabs" role="tablist" aria-label="Geltungsbereich der Auflagen">${visible.map(scope=>`<button type="button" role="tab" id="requirement-tab-${scope}" data-requirement-tab="${scope}" aria-controls="requirement-panel-${scope}" aria-selected="${scope===active}" tabindex="${scope===active?'0':'-1'}">${h(REQUIREMENT_SCOPE_LABELS[scope])}<span class="tag">${counts(scope)}</span></button>`).join('')}</div>${visible.map(scope=>`<div role="tabpanel" id="requirement-panel-${scope}" data-requirement-panel="${scope}" aria-labelledby="requirement-tab-${scope}" tabindex="0" ${scope===active?'':'hidden'}><p class="requirement-scope-intro">${h(notes[scope])}</p>${buckets[scope].length?scopedRequirementListHTML(buckets[scope],m):`<div class="section-body muted">${scope==='direct'?'In dieser Fassung sind keine eigenständigen Auflagen erfasst. Beachte die gesonderten Reiter für Parent und gemeinsame Auflagen.':scope==='parent'?'Keine Auflagen eines unmittelbaren Parents zugeordnet.':'Keine gemeinsamen Auflagen zugeordnet.'}</div>`}</div>`).join('')}</section>`;
}
function developerOptionsWithSelection(field,list,current){
 const rows=[...(list||[])];
 if(current&&!rows.some(option=>option.value===current))rows.unshift({value:current,label:field==='devCoverageNote'?coverageNoteLabel(current):current,count:0,labels:[],unavailable:true});
 return rows;
}
function developerSubjectOptionsHTML(list,current){
 const query=norm(developerSearch.devSubject||'');
 const rows=developerOptionsWithSelection('devSubject',list,current).filter(row=>row.value===current||!query||norm([row.value,...(row.labels||[])].join(' ')).includes(query));
 return `<option value="" ${current?'':'selected'}>Alle Subject-IDs</option>`+rows.map(row=>{
  const title=[row.value,...(row.labels||[])].join(' · '),label=row.labels?.[0]||'';
  return `<option value="${h(row.value)}" title="${h(title)}" ${current===row.value?'selected':''}>${h(row.value)}${label?' · '+h(label.length>85?label.slice(0,82)+'…':label):''} (${DE.format(row.count)})${row.unavailable?' · aktuell keine Treffer':''}</option>`;
 }).join('');
}
function developerCoverageHTML(list,current){
 const rows=developerOptionsWithSelection('devCoverageNote',list,current),query=norm(developerSearch.devCoverageNote||'');
 const selected=current?coverageNoteLabel(current):'Alle Coverage-Notizen';
 return `<details class="developer-coverage-picker" data-developer-picker="devCoverageNote" ${current||query?'open':''}><summary><span>Coverage-Notiz</span><strong>${h(selected.length>100?selected.slice(0,97)+'…':selected)}</strong></summary>${current?`<p class="developer-selected-note">${h(selected)}</p>`:''}<label class="field developer-search-field"><span>Notiztexte durchsuchen</span><input type="search" data-developer-search="devCoverageNote" value="${h(developerSearch.devCoverageNote||'')}" placeholder="z. B. Teilrekonstruktion" aria-label="Coverage-Notizen durchsuchen"></label><fieldset class="developer-note-options"><legend class="sr-only">Gespeicherte Coverage-Notiz auswählen</legend><label class="developer-note-option"><input type="radio" name="developer-coverage-note" data-filter="devCoverageNote" value="" ${current?'':'checked'}><span>Alle Coverage-Notizen</span></label>${rows.map(row=>`<label class="developer-note-option${row.value===current?' selected':''}${row.unavailable?' unavailable':''}" data-developer-option data-search-text="${h(norm(row.label))}" ${query&&!norm(row.label).includes(query)&&row.value!==current?'hidden':''}><input type="radio" name="developer-coverage-note" data-filter="devCoverageNote" value="${h(row.value)}" ${row.value===current?'checked':''}><span>${h(row.label)}${row.unavailable?'<em>Aktuell keine Treffer</em>':''}</span><small title="Maßnahmenfassungen">${DE.format(row.count)}</small></label>`).join('')}</fieldset><p class="help">Der gespeicherte Notiztext wird exakt verglichen. Fehlende und leere Felder erscheinen gesondert, sobald sie in dieser Auswahl vorkommen.</p></details>`;
}
function developerFiltersHTML(state=activeFilters()){
 if(!normalizeDeveloperFilters(state).developerMode)return '';
 const scope=route.name==='combinations'&&(!state.region||!state.period)?[]:allLive();
 const facets=developerFilterOptions(scope,state);developerOptionSnapshot=facets;
 const versions=developerOptionsWithSelection('devVersion',facets.devVersion,state.devVersion).map(row=>({value:row.value,label:row.label+' ('+DE.format(row.count)+')'+(row.unavailable?' · aktuell keine Treffer':'')}));
 return `<details class="filter-section developer-filter-section" open><summary>Entwicklerfilter</summary><p class="help">Technische Felder der aktiven Datensätze. Die Katalogversion ist unabhängig von Förderperiode und Dokumentfassung.</p>${selectField('Katalogversion','devVersion',versions,state.devVersion,'Alle Katalogversionen')}<div data-developer-picker="devSubject"><label class="field developer-search-field"><span>Subject-IDs durchsuchen</span><input type="search" data-developer-search="devSubject" value="${h(developerSearch.devSubject||'')}" placeholder="z. B. plot_area" aria-label="Subject-IDs und ihre Bezeichnungen durchsuchen"></label><label class="field developer-subject-field"><span>Subject-ID</span><select data-filter="devSubject" size="6" aria-label="Kanonische Subject-ID">${developerSubjectOptionsHTML(facets.devSubject,state.devSubject)}</select></label><p class="help">${DE.format(facets.devSubject.length)} passende IDs. Gruppen und ihre Einträge in <code>subject.items</code> sind einzeln auffindbar.</p></div>${developerCoverageHTML(facets.devCoverageNote,state.devCoverageNote)}<p class="help">Subject-ID und Coverage-Notiz müssen gemeinsam in derselben Auflage vorkommen.</p></details>`;
}
function refreshDeveloperFilters(focus=null){
 const container=document.getElementById('developer-filters');
 if(container)container.innerHTML=developerFiltersHTML();
 if(focus){const nodes=[...document.querySelectorAll(`[data-filter="${focus}"]`)];(nodes.find(node=>node.value===activeFilters()[focus])||nodes[0])?.focus({preventScroll:true});}
}
function searchDeveloperOptions(el){
 const field=el.dataset.developerSearch;if(!['devSubject','devCoverageNote'].includes(field))return;
 developerSearch[field]=el.value;
 const picker=el.closest('[data-developer-picker]');if(!picker)return;
 if(field==='devSubject'){
  const select=picker.querySelector('[data-filter="devSubject"]');if(select)select.innerHTML=developerSubjectOptionsHTML(developerOptionSnapshot.devSubject,activeFilters().devSubject);
 }else{
  const query=norm(el.value);
  for(const option of picker.querySelectorAll('[data-developer-option]'))option.hidden=!!query&&!option.dataset.searchText.includes(query)&&!option.querySelector('input')?.checked;
 }
}
function filtersHTML(mode=route.name){
 const f=activeFilters(),facets=measureFacets(f),isCombo=mode==='combinations';
 const base=isCombo?'':`${selectField('Bundesland','region',data.regions.map(r=>({value:r.id,label:r.name})),f.region,'Alle Bundesländer')}${selectField('Förderperiode','period',facets.periods,f.period,'Alle verfügbaren Förderperioden')}${selectField('Programm','program',facets.programs,f.program,'Alle verfügbaren Programme')}`;
 return `<aside class="filter-panel collapsed" aria-label="Maßnahmen filtern"><h2><span>${icon('filter')} Filter</span><button class="link-button" data-action="reset-filters">Zurücksetzen</button><button class="btn small mobile-filter-toggle" data-action="toggle-filters" aria-expanded="false">Öffnen</button></h2><div class="filter-content">${base}${selectField('Dokumentfassung','edition',facets.editions,f.edition,'Alle verfügbaren Fassungen')}<div id="developer-filters">${developerFiltersHTML(f)}</div><details class="filter-section" open><summary>Klassifikationen</summary><div id="classification-filters">${classificationFiltersHTML(f)}</div>${selectField('Zuordnungsstatus','classStatus',Object.entries(statusLabel).map(([value,label])=>({value,label})),f.classStatus,'Jeder Status')}</details><details class="filter-section" ${f.payKind||f.payBasis||f.payUnit||f.payPeriod||f.payMin||f.payMax?'open':''}><summary>Förderprämie</summary>${selectField('Betragsart','payKind',[{value:'addon',label:'Zusatzprämien'},{value:'cap',label:'Förderhöchstbeträge'},{value:'deduction',label:'Kürzungen / Abzüge'}],f.payKind,'Prämien und Varianten')}${selectField('Prämienbasis','payBasis',[{value:'area',label:'Fläche'},{value:'animal',label:'Tiere / Großvieheinheiten'},{value:'tree',label:'Bäume'},{value:'length',label:'Länge'},{value:'volume',label:'Volumen'},{value:'operation',label:'Betrieb'},{value:'cost',label:'Kostenanteil'}],f.payBasis,'Alle Bezugsgrößen')}${selectField('Einheit der Basis','payUnit',unique(allLive().flatMap(m=>m.payments.map(p=>p.unit))).map(v=>({value:v,label:UNIT_LABELS[v]||v})),f.payUnit,'Alle Einheiten')}${selectField('Zahlungszeitraum','payPeriod',[{value:'year',label:'Jährlich'},{value:'once',label:'Einmalig'}],f.payPeriod,'Alle Zeiträume')}<div class="field-pair">${inputField('Ab','payMin',f.payMin,'0')}${inputField('Bis','payMax',f.payMax,'offen')}</div><p class="help">Ein Betrag der gewählten Art muss in die Spanne passen. Höchstbeträge, Zusatzprämien und Abzüge sind separat auswählbar; sie sind keine garantierte Gesamtprämie.</p></details>${selectField('Prüfstatus der Auflagen','reviewStatus',Object.entries(REVIEW_LABELS).map(([value,label])=>({value,label})),f.reviewStatus,'Alle Prüfstände')}<details class="filter-section" open><summary>Mengen, Tiere, Zeiten & Tätigkeiten <span class="tag" data-rule-count>${(f.rules||[]).length}</span></summary><p class="help">12 Tiere passen zu „mindestens 10“. Bedeutung und Merkmal grenzen die folgenden Auswahlfelder ein. Alle Angaben einer Bedingung müssen gemeinsam belegt sein.</p><p class="help">Die Bausteine zwischen Bedingungen lassen sich zwischen <strong>UND</strong> und <strong>ODER</strong> umschalten. UND gilt innerhalb einer Gruppe; ODER verbindet die Alternativen.</p><p class="help">Begriffe werden über feste IDs gesucht; Ausnahmen sind eigene Aussagen. <a href="#about?section=concepts">Definitionen &amp; Abfrageabdeckung</a></p><div id="semantic-rules">${semanticRulesHTML(f)}</div><button class="btn small" data-action="add-rule">${icon('plus')} Bedingung hinzufügen</button><button class="link-button" style="display:block;margin-top:14px" data-action="example">Beispiel: 12 Tiere</button></details></div></aside>`;
}
function renderMeasures(){filters=readFilters();normalizeMeasureFilters();page=1;shell(heading('Maßnahmen erkunden','Förderbedingungen vergleichen und jede Angabe bis zur Originalquelle nachvollziehen.',`<a class="btn" href="#combinations">${icon('link')} Kombinationen</a>`)+stats()+`<div class="catalogue-layout">${filtersHTML()}<section class="catalogue-content" aria-label="Gefundene Maßnahmen"><div class="search-row"><div class="search-input">${icon('search')}<input id="measure-search" type="search" data-filter="q" value="${h(filters.q)}" placeholder="Titel, Maßnahmencode oder Text einer Auflage suchen" aria-label="Maßnahmen durchsuchen"></div></div>${searchScopeHTML(filters)}<div id="catalogue-results" aria-live="polite"></div></section></div>`,'Maßnahmen');updateMeasureFacets();writeFilters();renderResults();}
function filterChips(state=filters){
 const labels={q:'Suche',region:'Bundesland',period:'Förderperiode',program:'Programm',edition:'Fassung',capri:'CAPRI',jrc:'JRC',jrc_csp:'JRC-CSP',eurostat_animals:'Eurostat',animalView:'Tierbezug',classStatus:'Zuordnung',payKind:'Betragsart',payBasis:'Prämienbasis',payUnit:'Einheit',payPeriod:'Zahlungszeitraum',payMin:'Prämie ab',payMax:'Prämie bis',reviewStatus:'Prüfstatus'};
 const chips=Object.entries(state).filter(([k,v])=>labels[k]&&v&&(!Array.isArray(v)||v.length)).map(([k,value])=>{
  let v=value;
  if(k==='animalView')v=ANIMAL_VIEW_LABELS[value];
  if(CLASSIFICATION_SCHEMES.some(scheme=>scheme.id===k))v=classificationCode(k,v);
  if(k==='region')v=regionName(v);if(k==='period')v=periodName(v);if(k==='reviewStatus')v=REVIEW_LABELS[v]||v;if(k==='classStatus')v=statusLabel[v]||v;if(k==='payUnit')v=UNIT_LABELS[v]||v;if(k==='payPeriod')v={year:'Jährlich',once:'Einmalig'}[v]||v;
  if(k==='payKind')v={addon:'Zusatzprämien',cap:'Förderhöchstbeträge',deduction:'Kürzungen / Abzüge'}[v]||v;
  if(k==='payBasis')v={area:'Fläche',animal:'Tiere / Großvieheinheiten',tree:'Bäume',length:'Länge',volume:'Volumen',operation:'Betrieb',cost:'Kostenanteil'}[v]||v;
  return `<span class="chip">${h(labels[k])}: ${h(v)}</span>`;
 });
 const facets=normalizeClassificationFacets(state.classFacets);
 for(const {id,shortLabel} of CLASSIFICATION_SCHEMES){const count=Object.values(facets[id]||{}).filter(value=>Array.isArray(value)?value.length:!!value).length;if(count)chips.push(`<span class="chip">${h(shortLabel)}${state[id]?' '+h(classificationCode(id,state[id])):''}: ${count} zusätzliche${count===1?' Eigenschaft':' Eigenschaften'}</span>`);}
 if(state.jrc&&normalizeClassificationHierarchy(state.classHierarchy).jrc==='direct')chips.push('<span class="chip">JRC: nur direkte Zuordnung</span>');
 if(normalizeClassificationHierarchy(state.classHierarchy)[ANIMAL_SCHEME]==='direct')chips.push('<span class="chip">Eurostat: nur direkte Klassenzuordnung</span>');
 const technical=normalizeDeveloperFilters(state);
 if(technical.developerMode)for(const [key,label] of [['devVersion','Katalogversion'],['devSubject','Subject-ID'],['devCoverageNote','Coverage-Notiz']]){
  if(!technical[key])continue;const value=key==='devCoverageNote'?coverageNoteLabel(technical[key]):technical[key];
  chips.push(`<span class="chip developer-chip" title="${h(value)}">${h(label)}: ${h(value.length>105?value.slice(0,102)+'…':value)}</span>`);
 }
 const count=(state.rules||[]).filter(ruleIsActive).length;
 if(count)chips.push(`<span class="chip">${count} strukturierte Bedingung${count>1?'en':''}${count>1?' · '+h(ruleExpressionSummary(state.rules)):''}</span>`);
 return chips.length?`<div class="chips">${chips.join('')}</div>`:'';
}
function measureClassificationTags(measure,{wrap=true}={}){
 const all=classificationEvidence(measure),selected=selectClassificationLabels(all,classificationLabelPreferences);
 const visible=new Set(selected.map(entry=>entry.scheme+'\0'+entry.class_id));
 const remaining=new Set(all.filter(entry=>!visible.has(entry.scheme+'\0'+entry.class_id)).map(entry=>entry.scheme+'\0'+(entry.class_id||entry.id))).size;
 const text=selected.map(entry=>classificationChip(entry.scheme,entry.class_id,measure,{fieldId:entry.fieldId})).join('')+
  (remaining?`<a class="classification-label-count" href="${path('measure',{id:measure.id,field:all.find(entry=>!visible.has(entry.scheme+'\0'+entry.class_id))?.fieldId})}" title="Vollständige Klassifikationsaussagen mit Kontext und Prüfstand ansehen">${selected.length?'+ ':''}${remaining} ${remaining===1?'weiterer Bezug':'weitere Bezüge'} in Details</a>`:'')+
  (developerMode&&measure.version?`<span class="tag catalogue-version-tag" title="Bearbeitungsstand dieses Maßnahmendatensatzes">Katalog ${h(measure.version)}</span>`:'');
 return wrap?`<span class="measure-classification-labels" data-measure-labels="${h(measure.id)}">${text}</span>`:text;
}
function updateClassificationLabels(next){
 classificationLabelPreferences=normalizeClassificationLabelPreferences(next);
 saveClassificationLabelPreferences(classificationLabelPreferences,classificationLabelStorage());
 for(const input of app.querySelectorAll('[data-class-label-setting]'))input.checked=classificationLabelPreferences[input.dataset.classLabelSetting].includes(input.value);
 for(const caption of app.querySelectorAll('.classification-label-preset-name'))caption.textContent=isDefaultClassificationLabelPreferences(classificationLabelPreferences)?'Prägend':'Individuell';
 for(const container of app.querySelectorAll('[data-measure-labels]')){const measure=data.byId.get(container.dataset.measureLabels);if(measure)container.innerHTML=measureClassificationTags(measure,{wrap:false});}
 // No filter mutation, URL write, pagination reset, or query execution here.
}
function csvExportButton(count){
 return `<button type="button" class="btn small csv-export" data-action="export-csv" title="Alle ${DE.format(count)} aktuell gefilterten Maßnahmen exportieren · alle Ergebnisseiten" aria-label="Alle ${DE.format(count)} aktuell gefilterten Maßnahmen als CSV exportieren">${icon('file')} CSV exportieren</button>`;
}
function classificationResultContextHTML(measure,state=activeFilters()){
 const facets=normalizeClassificationFacets(state.classFacets),entries=[];
 for(const {id}of CLASSIFICATION_SCHEMES){
  if(!selectedAnimalClasses(state[id]).length&&!Object.keys(facets[id]||{}).length&&!(id===ANIMAL_SCHEME&&state.animalView))continue;
  entries.push(...matchingClassificationEvidence(measure,state,id));
 }
 const seen=new Set(),rows=[];
 for(const entry of entries.sort(compareClassificationEvidence)){const key=entry.scheme+'|'+entry.class_id+'|'+entry.contextText;if(seen.has(key))continue;seen.add(key);rows.push(entry);}
 if(!rows.length)return '';
 return `<div class="classification-result-context animal-result-context" aria-label="Belege für aktive Klassifikationsfilter">${rows.slice(0,2).map(entry=>`<a href="${path('measure',{id:measure.id,field:entry.fieldId})}" title="${h(classificationEvidenceTooltip(entry,data.byId))}">${h(entry.code||entry.context?.mention||'Offener Bezug')} · ${h(classificationContextText(entry.context,{short:true}))}</a>`).join('')}${rows.length>2?`<a class="animal-more-context" href="${path('measure',{id:measure.id,field:rows[2].fieldId})}">+ ${rows.length-2} weitere passende Aussagen</a>`:''}</div>`;
}
function exportFilteredCSV(){
 const measures=route.name==='combinations'?comboMeasures():filterMeasures(allLive(),filters);
 const csv=measuresToCSV(measures,data),url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
 const link=document.createElement('a');link.href=url;link.download='deja-mett-massnahmen.csv';link.hidden=true;
 document.body.appendChild(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
 notify(`${DE.format(measures.length)} Maßnahmenfassungen als CSV exportiert.`);
}
function renderResults(){
 let found=filterMeasures(allLive(),filters);
 found.sort((a,b)=>sort==='period'?(b.period_id.localeCompare(a.period_id)||a.title.localeCompare(b.title,'de')):sort==='code'?String(a.code).localeCompare(String(b.code),'de',{numeric:true}):sort==='region'?(measureRegionNames(a).localeCompare(measureRegionNames(b),'de')||a.title.localeCompare(b.title,'de')):a.title.localeCompare(b.title,'de'));
 const pages=Math.max(1,Math.ceil(found.length/PAGE_SIZE));page=Math.min(page,pages);const slice=found.slice((page-1)*PAGE_SIZE,page*PAGE_SIZE);
 const block=document.getElementById('catalogue-results');if(!block)return;
 block.innerHTML=`${filterChips()}<div class="catalogue-toolbar"><p><strong>${DE.format(found.length)} Maßnahmenfassungen</strong> ${found.length===allLive().length?'im Datenbestand':'gefunden'}</p><div class="catalogue-toolbar-actions">${csvExportButton(found.length)}<select id="sort-measures" aria-label="Maßnahmen sortieren">${options([{value:'title',label:'Titel A–Z'},{value:'code',label:'Maßnahmencode'},{value:'period',label:'Neueste Förderperiode'},{value:'region',label:'Bundesland'}],sort,'Sortierung')}</select></div></div>${found.length?`<div class="measures-table"><div class="measure-grid table-heading"><span>Maßnahme</span><span>Bundesland · Periode</span><span>Förderprämie</span><span>Details</span></div>${slice.map(m=>{const ps=paymentSummary(m);const reason=[...filters.rules.filter(ruleIsActive).flatMap(r=>matchingRequirements(m,r)),...matchingDeveloperRequirements(m,filters)].filter((r,i,arr)=>arr.findIndex(x=>x.id===r.id)===i);return `<article class="measure-grid measure-row"><div><div class="measure-meta"><span class="tag code">${h(m.code||'ohne Code')}</span>${jsonButton(m.id,'code')}<span class="tag">${h(m.program)}</span>${recordScopeTag(m)}${measureClassificationTags(m)}${m.extraction_status==='partial'?'<span class="tag note">Teilbelegt</span>':''}</div><a class="measure-title" href="${path('measure',{id:m.id})}">${h(m.title)}</a><p class="measure-desc">${h(m.summary||m.requirements[0]?.text||'')}</p>${classificationResultContextHTML(m,filters)}</div><div class="cell-meta">${h(measureRegionNames(m))}<br>${h(periodName(m.period_id))}<small title="${h(m.edition)}">${h(m.edition.length>40?m.edition.slice(0,38)+'…':m.edition)}</small></div><div class="payment-cell">${(Array.isArray(ps)?ps:[ps]).slice(0,2).map(p=>`<div>${h(p)}</div>`).join('')}${m.payments.length>1?`<small>${m.payments.length} Prämienzeilen / Varianten</small>`:''}${Array.isArray(ps)&&ps.length>2?`<small>+ ${ps.length-2} weitere Prämienbasen</small>`:''}</div><a class="btn small row-open" href="${path('measure',{id:m.id})}">Ansehen</a>${reason.length?`<div class="match-note"><strong>${h(REQUIREMENT_SCOPE_LABELS[requirementScope(m,reason[0]).scope]||'Zuordnung prüfen')}:</strong> <a href="${path('measure',{id:m.id,field:reason[0].id})}">Zur passenden Auflage</a> · ${h(reason[0].text.slice(0,250))}${reason[0].text.length>250?'…':''} ${sourceButton(reason[0].source_refs,'Quelle',m.id,reason[0].text,reason[0].id)}</div>`:''}</article>`;}).join('')}</div><div class="pagination"><span>${(page-1)*PAGE_SIZE+1}–${Math.min(page*PAGE_SIZE,found.length)} von ${DE.format(found.length)}</span><div class="pages"><button class="btn small" data-page="${page-1}" ${page===1?'disabled':''}>Zurück</button><span>Seite ${page} / ${pages}</span><button class="btn small" data-page="${page+1}" ${page===pages?'disabled':''}>Weiter</button></div></div>`:`<div class="empty">${icon('search')}<h2>Keine passende Maßnahme</h2><p>Für diese Auswahl sind noch keine Daten vorhanden oder keine erfasste Auflage erfüllt die Filter.</p><button class="btn" data-action="reset-filters">Filter zurücksetzen</button></div>`}`;
}
function renderRegions(){const ms=allLive(),covered=data.regions.filter(r=>ms.some(m=>measureHasRegion(m,r.id))).map(r=>r.name),coverage=covered.length?'Erfasste Quellen: '+new Intl.ListFormat('de').format(covered)+'. Erfasst sind die jeweils hinterlegten Programme und Dokumentfassungen.':'Für die Bundesländer sind noch keine Maßnahmen erfasst.';shell(heading('Bundesländer',h('Alle '+data.regions.length+' Bundesländer sind vorbereitet. '+coverage))+`<div class="tiles">${data.regions.map(r=>{const list=ms.filter(m=>measureHasRegion(m,r.id));const periods=unique(list.map(m=>m.period_id));return `<a class="state-card${list.length?'':' missing'}" href="${path('measures',{region:r.id})}"><div class="abbr">${h(r.id)}</div><h2>${h(r.name)}</h2>${list.length?`<span class="state-count">${list.length}</span><p>Maßnahmenfassungen · ${periods.length} Förderperioden</p>`:'<p>Noch keine Daten hinterlegt</p>'}</a>`;}).join('')}</div>`,'Bundesländer');}
function renderPeriods(){const ms=allLive();shell(heading('Förderperioden','Historische Fassungen bleiben erhalten. Übergangsjahre und Verpflichtungszeiträume werden gesondert ausgewiesen.')+`<div class="periods">${data.periods.map(p=>{const list=ms.filter(m=>m.period_id===p.id);return `<a class="period-card" href="${path('measures',{period:p.id})}" ${list.length?'':'style="border-top-color:#c3d1c4"'}><div class="eyebrow">${list.length?'Daten verfügbar':'Für Ergänzungen vorbereitet'}</div><h2>${h(p.label)}</h2><p class="period-desc">${h(p.description)}</p><div class="period-detail"><span><strong>${list.length}</strong> Maßnahmenfassungen</span><span>${unique(list.flatMap(measureRegionIds)).map(regionName).join(', ')||'Noch keine Daten'}</span></div></a>`;}).join('')}</div><div class="info-box">Eine Verpflichtung kann über das Ende einer Förderperiode hinauslaufen. Eine neuere Anlage innerhalb derselben PDF-Datei ist eine eigene Dokumentfassung, keine zusätzliche Förderperiode.</div>`,'Förderperioden');}
function relationTitle(r,current){if(r.type==='extends')return r.from===current?'Ergänzt diese Basismaßnahme':'Erweitert die aktuelle Maßnahme';if(r.type==='modifies')return r.from===current?'Passt diese Maßnahme an':'Passt die aktuelle Maßnahme an';if(r.type==='requires')return r.from===current?'Setzt diese Maßnahme voraus':'Benötigt die aktuelle Maßnahme';return relationLabel(r);}
function relationHTML(r,m){const other=data.byId.get(r.from===m.id?r.to:r.from);const t=other||r.target_external;const title=t?`${t.code||''} · ${t.title||''}`:'Externer Maßnahmenverweis';const rules=(r.description||'')+(r.combination?.note?' '+r.combination.note:'');const sum=r.combination?.mode==='explicit_total'?calculateCombination(r,null,null):null;return `<div class="relation-card" data-detail-anchor="${h(r.id)}"><div class="relation-meta"><span class="tag ${r.type==='incompatible'?'note':'state'}">${h(relationTitle(r,m.id))}</span>${r.status!=='documented'?`<span class="tag note">${r.status==='unresolved'?'Zuordnung ungeklärt':'Fachlicher Zuordnungsvorschlag'}</span>`:''}${r.edition||r.source_version?`<span class="tag">${h(r.edition||r.source_version)}</span>`:''}</div>${other?`<a href="${path('measure',{id:other.id})}">${h(title)}</a>`:`<strong>${h(title)}</strong><span class="tag gray">Nicht als eigener Datensatz im Archiv</span>`}<p class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(r.source_refs,m.id,rules,r.id)}>${h(rules)}</p>${r.logic_group?'<p class="inline-note">Eine geeignete Maßnahme aus dieser Alternativgruppe genügt; die Gruppenverweise sind keine kumulative Verpflichtung.</p>':''}${sum?.kind==='value'?`<div class="payment-value">${h(sum.label)}</div>`:''}<div class="relation-meta">${sourceButton(r.source_refs,'Quelle',m.id,r.description,r.id)}${other&&(r.type!=='incompatible'||r.conditional)?`<a class="btn small" href="${path('combinations',{region:measureContextRegion(m),period:m.period_id,pair:m.id+','+other.id})}">Kombinationsregel ansehen</a>`:''}<span class="inline-note">${r.scope==='same_area'?'Gleiche Fläche':r.scope==='same_operation'?'Gleicher Betrieb':r.scope==='same_animal'?'Gleiche Tiere':'Geltungsbereich siehe Quelle'}</span></div></div>`;}
function classificationAssignmentHTML(c,m){
 return `<div class="class-item" data-detail-anchor="classification-${h(c.scheme)}"><div class="class-top"><strong>Hauptzuordnung</strong><span class="tag ${['unresolved','proposed','mapped-uncertain'].includes(c.status)?'note':''}">${h(statusLabel[c.status]||c.status)}</span></div><div class="class-codes">${(c.class_ids||[]).length?c.class_ids.map(id=>{
  const def=classificationDefinition(c.scheme,id),label=classificationCode(c.scheme,id)+(def?' · '+def.label:''),fieldId='classification-'+id,refs=c.evidence_by_class?.find(e=>e.class_id===id)?.source_refs||c.source_refs;
  return classificationChip(c.scheme,id,m,{long:true,fieldId,anchor:true});
 }).join(''):'<span class="muted">Noch kein belastbarer Code zugeordnet</span>'}</div><p class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(c.source_refs,m.id,c.rationale,'classification-'+c.scheme)}>${h(c.rationale)}</p><div class="relation-meta">${sourceButton(c.source_refs||[],'Zugrunde liegende Auflage',m.id,c.rationale,'classification-'+c.scheme)}${c.taxonomy_url?`<a class="inline-note" href="${h(c.taxonomy_url)}" target="_blank" rel="noopener">Taxonomie / Codeliste</a>`:''}</div></div>`;
}
function classificationAssertionHTML(entry,m){
 const c=entry.context||{},fieldId=entry.fieldId,claim=entry.claim||entry.label||entry.code;
 const contextFacets=(entry.facets||[]).filter(field=>!['contextRole','contextMeaning','contextEvidence','contextMapping','contextSourceReview','contextTaxonomyReview','contextHumanReview','contextMention'].includes(field.key)&&field.values?.length);
 const sourceQuotes=(entry.source_refs||[]).map(ref=>data.annotationById.get(ref)).filter(annotation=>annotation?.quote);
 const origin=c.origin_measure_id&&data.byId.get(c.origin_measure_id);
 const review=[['Quellenprüfung',CONTEXT_SOURCE_REVIEW_LABELS[c.review?.source]],['Taxonomische Passung',CONTEXT_TAXONOMY_REVIEW_LABELS[c.review?.taxonomy]],['Menschliche Freigabe',CONTEXT_HUMAN_REVIEW_LABELS[c.review?.human]]];
 const contextField=entry._assertion?.context?'context':entry._assertion?.animal_context?'animal_context':null;
 const contextTarget=contextField?fieldId+':'+contextField:fieldId;
 return `<article class="classification-assertion" data-detail-anchor="${h(fieldId)}"><div class="classification-assertion-head">${classificationChip(entry.scheme,entry.class_id,m,{long:true,fieldId})}<span class="tag ${c.mapping_status==='exact'?'':'note'}">${h(CONTEXT_MAPPING_LABELS[c.mapping_status]||'Zuordnung offen')}</span></div><p class="classification-context-line fact-click" role="button" tabindex="0" ${sourceFactAttrs(entry.source_refs,m.id,claim,fieldId)}>${h(classificationContextText(c))}</p>${c.mention?`<p class="classification-mention"><strong>Genannter Begriff:</strong> ${h(c.mention)}</p>`:''}<p class="classification-claim">${h(claim)}</p>${c.qualification?`<p class="classification-qualification">${h(c.qualification)}</p>`:''}${origin?`<p class="classification-assertion-scope">Ursprungsmaßnahme: <a href="${path('measure',{id:origin.id,field:entry.fact_id||entry.requirement_id})}">${h(origin.code)} · ${h(origin.title)}</a>${c.inheritance_path?.length>2?' · Vererbung: '+h(c.inheritance_path.map(id=>data.byId.get(id)?.code||id).join(' → ')):''}</p>`:''}${c.applicability==='conditional'?'<p class="help">Die Vorschrift ist formal zugeordnet. Ob ihre Bedingung auf einen konkreten Betrieb oder eine Fläche zutrifft, ist damit nicht festgestellt.</p>':''}${contextFacets.length?`<dl class="classification-facet-values">${contextFacets.map(field=>`<div><dt>${h(field.label||classificationFacetLabels[field.key]||field.key)}</dt><dd>${field.values.map(value=>`<span>${h(value.label||value.value)}</span>`).join('')}</dd></div>`).join('')}</dl>`:''}<details class="classification-evidence-detail"><summary>Quellenbeleg, Passung und Freigabe</summary><dl class="classification-review-values">${review.map(([label,value])=>`<div><dt>${label}</dt><dd>${h(value||'Nicht geprüft')}</dd></div>`).join('')}</dl><p class="help">${h(CONTEXT_EVIDENCE_LABELS[c.evidence_kind]||'Evidenz offen')}${entry._assertion?.taxonomy_version?' · '+h(entry._assertion.taxonomy_version):''}</p>${sourceQuotes.map(annotation=>`<blockquote>${h(annotation.quote)}<cite>${h(data.byDoc.get(annotation.doc)?.short_title||annotation.doc)} · S. ${h(annotation.page)}</cite></blockquote>`).join('')}${c.default_reason?`<p class="help"><strong>Label in der Voreinstellung:</strong> ${h(c.default_reason)}</p>`:''}</details><div class="relation-meta">${sourceButton(entry.source_refs||[],'Beleg im PDF',m.id,claim,fieldId)}<button type="button" class="json-button" data-json-field="${h(contextTarget)}" data-measure="${h(m.id)}">Kontext im JSON</button>${entry.requirement_id?`<a class="inline-note" href="${path('measure',{id:m.id,field:entry.fact_id||entry.requirement_id})}">Zur zugehörigen Auflage</a>`:''}</div></article>`;
}
function classificationReviewHTML(m){
 const entries=classificationEvidence(m),states=new Map(),coverage=data.classificationCoverageByMeasure?.get(m.id);
 for(const entry of entries){const state=entry.context?.review?.source||'unreviewed';states.set(state,(states.get(state)||0)+1);}
 const limited=coverage?.original_pdf_review_complete===false||states.has('missing')||states.has('unreadable')||states.has('retained_excerpt');
 const issues=(data.classification_review?.open_contexts||[]).filter(issue=>issue.measure_ids?.includes(m.id)||!issue.measure_ids?.length&&issue.requirement_ids?.some(id=>m.requirements.some(requirement=>requirement.id===id)));
 return `<div class="classification-review-status" data-detail-anchor="classification-review:${h(m.id)}"><p><strong>${entries.length} Klassifikationsaussagen</strong> · ${[...states].map(([state,count])=>h(CONTEXT_SOURCE_REVIEW_LABELS[state])+': '+count).join(' · ')||'Keine Einzelprüfung erfasst'}</p>${coverage?`<p>${coverage.document_ids.length} zugehörige Dokumentfassungen · ${coverage.original_pdf_review_complete?'Original-PDF-Prüfung vollständig dokumentiert':'Vollständige Prüfung der Original-PDF-Fassungen ausstehend'}</p>`:''}${limited?'<p class="help">Gespeicherte Auszüge können Zuordnungen begründen. Sie ersetzen keine vollständige Prüfung der maßgeblichen Original-PDF-Fassung. Der Prüfstand steht an jeder Aussage.</p>':''}${issues.map(issue=>`<div class="classification-review-issue" data-detail-anchor="classification-review-open:${h(issue.id)}"><p>${h(issue.reason)}</p>${sourceButton(issue.source_refs||[],'Offene Frage im PDF',m.id,issue.reason,'classification-review-open:'+issue.id)}</div>`).join('')}${data.classification_review?jsonButton(m.id,'classification-review:'+m.id):''}</div>`;
}
function classificationsHTML(m){
 return `<section class="section-card" id="classifications"><h2>${icon('filter')} Klassifikationen</h2><div class="section-body"><p class="inline-note">Hier bleiben sämtliche erfassten Klassifikationsaussagen mit ihrem Quellenbezug zugänglich, unabhängig von den sichtbaren Labels. Herkunft, fachliche Rolle, Bedeutung, Geltungsbereich und Prüfstand gehören jeweils zu einer einzelnen Aussage. Ein Verbot, eine Nutzcode-Option oder ein Naturschutzziel belegen keine positive Tierhaltung.</p>${classificationReviewHTML(m)}<div class="classification-list">${CLASSIFICATION_SCHEMES.map(scheme=>{
  const evidence=classificationEvidence(m,scheme.id).sort(compareClassificationEvidence),groups=new Map();
  for(const entry of evidence){const key=entry.class_id||'@mention:'+norm(entry.context?.mention||entry.id);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(entry);}
  const legacy=!data.classification_context_index?(m.classifications||[]).filter(c=>c.scheme===scheme.id):[];
  return `<section class="classification-scheme" data-classification-system="${h(scheme.id)}"><h3>${h(scheme.label)}</h3>${legacy.map(c=>classificationAssignmentHTML(c,m)).join('')}${evidence.length?`<div class="classification-evidence"><h4>Quellenbezüge mit gemeinsamem Kontextmodell</h4>${[...groups].map(([,entries])=>`<details class="classification-code-evidence"><summary>${classificationChip(scheme.id,entries[0].class_id,m,{long:true,fieldId:entries[0].fieldId})}<span class="classification-evidence-count">${entries.length} ${entries.length===1?'Klassifikationsaussage':'Klassifikationsaussagen'}</span></summary>${entries.map(entry=>classificationAssertionHTML(entry,m)).join('')}</details>`).join('')}</div>`:!legacy.length?'<p class="muted">Keine Klassifikationsaussage für diese Maßnahme erfasst.</p>':''}</section>`;
 }).join('')}</div></div></section>`;
}
function classificationMethodologyHTML(){
 const review=data.classification_review;
 return `<section class="section-card"><h2>Einheitlicher Klassifikationskontext</h2><div class="section-body"><p>CAPRI, JRC, JRC-CSP und Eurostat verwenden dasselbe Kontextmodell für die einzelne Aussage. Ihre ursprünglichen Klassenbedeutungen bleiben getrennt. Herkunft aus einer Maßnahme und Herkunft aus einer taxonomischen Oberklasse sind unterschiedliche Beziehungen.</p><p>Die Voreinstellung zeigt prägende, hinreichend belegte Aussagen aus der Maßnahme selbst oder ihrem tatsächlich anwendbaren direkten Parent. Geregelte Alternativen werden als <strong>Alternative</strong> gekennzeichnet. Bei JRC kann ein Verbot eine ausdrücklich negativ definierte Praktikenklasse erfüllen. Andere Verbote erscheinen auch bei erweiterter Darstellung mit der Kennzeichnung <strong>Verbot</strong>.</p><p>Über <strong>Klassifikationslabels</strong> lassen sich Systeme, Herkunft und fachliche Bezüge unabhängig wählen. Das ändert die Kartenbeschriftung; Filter, Ergebnisanzahl und CSV bleiben unverändert. Die Kontextfilter wirken dagegen auf die Maßnahmenauswahl und verlangen die ausgewählten Eigenschaften innerhalb derselben Klassifikationsaussage.</p><p>Quellenprüfung, Prüfung der taxonomischen Passung und menschliche Freigabe sind getrennt. Ein gespeicherter Quellenauszug oder eine automatische Zuordnung ist keine menschliche Freigabe. Mengen, Fristen und Regelbäume werden weiterhin über ihre ursprünglichen Fakt- und Regelreferenzen erschlossen.</p>${review?`<p><strong>Aktueller Prüfstand:</strong> ${h(review.summary||review.scope_note||'Gespeicherte Quellenbezüge und Klassifikationskontexte geprüft; die Original-PDF-Abdeckung steht im aktuellen Prüfbericht.')}</p>${jsonButton('','classification-review',[],'Aktueller Klassifikations-Prüfstand')}`:''}<p>Eurostat-Gruppen werden nicht in unbelegte Tierarten aufgelöst. Nutzcodes, Umrechnungstabellen, Betriebsmittelherkunft und Naturschutz-Zielarten bleiben gesondert erkennbar. Die optionalen Tiermodelle im Atlas sind Illustrationen und begründen keine Klassifikation.</p></div></section>`;
}
function renderMeasure(){
 const m=data.byId.get(route.params.get('id'));if(!m){shell(heading('Maßnahme nicht gefunden','Der Link verweist auf keinen vorhandenen Datensatz.')+'<a class="btn" href="#measures">Zur Maßnahmenübersicht</a>');return;}
 const rs=data.related.get(m.id)||[];const combinations=rs.filter(r=>['combinable','incompatible','requires'].includes(r.type));const extensions=rs.filter(r=>['extends','modifies'].includes(r.type));
 const lineage=rs.filter(r=>['same_measure','successor'].includes(r.type));const sameFamily=data.measures.filter(x=>x.id!==m.id&&x.family_id===m.family_id&&measureRegionIds(x).some(id=>measureHasRegion(m,id)));const linked=unique([...sameFamily.map(x=>x.id),...lineage.flatMap(r=>[r.from,r.to]).filter(id=>id!==m.id)]).map(id=>data.byId.get(id)).filter(Boolean);
 
 const counts={requirements:m.requirements.filter(r=>r.role!=='source_context').length,annotations:data.annotations.filter(a=>a.owners.some(o=>o.measure_id===m.id)).length};
 shell(`<div class="page-head" style="margin-bottom:16px"><a class="btn subtle small" href="${path('measures',{region:measureContextRegion(m),period:m.period_id})}">Zur Maßnahmenübersicht</a><a class="btn small" href="${path('combinations',{region:measureContextRegion(m),period:m.period_id,measure:m.id})}">${icon('link')} Kombinationsübersicht</a></div><article class="detail-hero" data-detail-anchor="measure"><div class="measure-meta"><span data-detail-anchor="code" class="tag code fact-click" role="button" tabindex="0" ${sourceFactAttrs(m.code_source_refs,m.id,m.code,'code')}>${h(m.code||'ohne Code')}</span>${jsonButton(m.id,'code')}<span class="tag state">${h(measureRegionNames(m))}</span><span class="tag">${h(m.program)}</span>${recordScopeTag(m)}${measureClassificationTags(m)}<span class="tag">${h(periodName(m.period_id))}</span>${m.extraction_status==='partial'?'<span class="tag note">Quelle teilweise erfasst / ergänzende Belege fehlen</span>':''}</div><h1 data-detail-anchor="title" class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(m.title_source_refs,m.id,m.title,'title')}>${h(m.title)}</h1><p data-detail-anchor="summary" class="detail-summary fact-click" role="button" tabindex="0" ${sourceFactAttrs(m.summary_source_refs,m.id,m.summary,'summary')}>${h(m.summary)}</p><div class="hero-source-actions">${sourceButton(m.title_source_refs,'Titel im PDF ansehen',m.id,m.title,'title')}${m.summary?sourceButton(m.summary_source_refs,'Beschreibung',m.id,m.summary,'summary'):''}</div>${!data.classification_context_index&&(m.animal_types||[]).length?`<div class="animal-details">${m.animal_types.map(a=>`<span class="tag" data-detail-anchor="animal-${h(a)}">${h(ANIMALS[a]||a)} ${sourceButton(m.animal_source_refs?.[a]||[],'Quelle',m.id,ANIMALS[a]||a,'animal-'+a)}</span>`).join('')}</div>`:''}<div class="detail-meta"><span>Förderperiode <strong>${h(periodName(m.period_id))}</strong></span><span>Fassung <strong>${h(m.edition)}</strong></span>${m.commitment_period?`<span>Verpflichtung <strong>${h(m.commitment_period)}</strong></span>`:''}</div></article><div class="detail-layout"><div class="detail-content"><section class="section-card" id="premiums"><h2>${icon('layers')} Förderprämie & Varianten</h2><div class="section-body"><div class="payment-list">${m.payments.length?m.payments.map(p=>`<div class="payment-card" data-detail-anchor="${h(p.id)}"><div class="payment-card-head"><div class="fact-click" tabindex="0" role="button" ${sourceFactAttrs(p.source_refs,m.id,p.label,p.id)}><p class="payment-label">${h(p.label||'Förderprämie')}</p><div class="payment-value">${h(paymentText(p))}</div></div>${sourceButton(p.source_refs,'Quelle',m.id,p.label+' · '+paymentText(p),p.id)}</div>${p.conditions?`<p class="payment-condition fact-click" role="button" tabindex="0" ${sourceFactAttrs(p.source_refs,m.id,p.conditions,p.id)}>${h(p.conditions)}</p>`:''}<div class="payment-kind">${h({base:'Grundprämie',variant:'Prämienvariante',addon:'Zusatzprämie',cap:'Förderhöchstbetrag',deduction:'Prämienabzug',reduction:'Kürzung',calculation_coefficient:'Berechnungskoeffizient',calculated:'Berechneter Förderbetrag'}[p.kind]||p.kind||'')}</div></div>`).join(''):'<p class="muted">In den vorliegenden Unterlagen ist kein eigenständiger Prämiensatz belegt.</p>'}</div></div></section>${requirementPanelsHTML(m)}${classificationsHTML(m)}<section class="section-card" id="combinations"><h2>${icon('link')} Kombinationsmöglichkeiten</h2><div class="section-body">${combinations.length?combinations.map(r=>relationHTML(r,m)).join(''):'<p class="muted">Keine konkrete Kombinationsregel für diese Maßnahme erfasst. Das bedeutet weder erlaubt noch ausgeschlossen.</p>'}</div></section><section class="section-card" id="extensions"><h2>${icon('layers')} Erweiterungen & Anpassungen</h2><div class="section-body">${extensions.length?extensions.map(r=>relationHTML(r,m)).join(''):'<p class="muted">Keine Erweiterung oder Anpassung durch eine andere Maßnahme belegt.</p>'}</div></section><section class="section-card" id="history"><h2>${icon('calendar')} Weitere Förderperioden & Fassungen</h2><div class="section-body"><p class="inline-note">Gleiche Maßnahmenfamilien sind fachliche Zuordnungsvorschläge. Ein wiederverwendeter Code allein begründet keine Gleichheit der Auflagen.</p><div class="period-line current"><small>${h(periodName(m.period_id))} · aktuelle Ansicht</small><strong>${h(m.code||'')} · ${h(m.edition)}</strong></div>${linked.sort((a,b)=>a.period_id.localeCompare(b.period_id)||a.edition.localeCompare(b.edition)).map(x=>`<div class="period-line"><small>${h(periodName(x.period_id))} · ${h(x.edition)}</small><a href="${path('measure',{id:x.id})}">${h(x.code||'')} · ${h(x.title)}</a></div>`).join('')||'<p class="inline-note" style="margin-top:15px">Keine weitere Fassung dieser Maßnahmenfamilie in den erfassten Quellen zugeordnet.</p>'}${lineage.length?`<details><summary>Belegte Verknüpfungen im Detail</summary>${lineage.map(r=>relationHTML(r,m)).join('')}</details>`:''}</div></section></div><aside class="detail-aside"><section class="section-card"><h2>Auf dieser Seite</h2><div class="section-body jump-links">${[['premiums','Förderprämie & Varianten'],['requirements','Eigene, Parent & gemeinsame Auflagen'],['classifications','Klassifikationen'],['combinations','Kombinationen'],['extensions','Erweiterungen'],['history','Weitere Förderperioden']].map(([id,t])=>`<a href="#" data-scroll="${id}">${t}</a>`).join('')}</div></section><section class="section-card"><h2>${icon('file')} Originalquellen</h2><div class="section-body"><p class="inline-note">${counts.requirements} erfasste Auflagen<br>${counts.annotations} zugeordnete Fundstellen</p>${m.source_documents.map(id=>{const d=data.byDoc.get(id);return d?`<button class="source-button" style="margin:6px 0;display:flex;max-width:100%;overflow-wrap:anywhere" data-open-doc="${id}" data-measure="${m.id}">${icon('file')}${h(d.short_title)}</button>`:'';}).join('')}<p class="inline-note" style="margin-top:15px">Klicke auf einen Titel, eine Auflage, einen Betrag oder einen Code, um die zugehörige Stelle zu markieren.</p></div></section>${m.quality_notes.length?`<section class="section-card"><h2>Hinweise zum Datenstand</h2><div class="section-body"><ul class="data-quality">${m.quality_notes.map(n=>`<li>${h(n)}</li>`).join('')}</ul></div></section>`:''}</aside></div>`,`${measureRegionNames(m)} · ${periodName(m.period_id)} · ${m.code||'Maßnahme'} · ${m.title}`);
}
function pairRelations(a,b){return (data.related.get(a)||[]).filter(r=>(r.from===a&&r.to===b)||(r.from===b&&r.to===a)).filter(r=>!['same_measure','successor'].includes(r.type));}
function comboFacets(){
 const live=allLive(),regionIds=new Set(live.flatMap(measureRegionIds));
 const regions=data.regions.filter(r=>regionIds.has(r.id)).map(r=>({value:r.id,label:r.name}));
 const inRegion=live.filter(m=>measureHasRegion(m,combo.region)),periodIds=new Set(inRegion.map(m=>m.period_id));
 const periods=data.periods.filter(p=>periodIds.has(p.id)).map(p=>({value:p.id,label:p.label}));
 const inPeriod=inRegion.filter(m=>m.period_id===combo.period);
 return {regions,periods,programs:unique(inPeriod.map(m=>m.program)),inRegion};
}
function normalizeCombo(){
 let facets=comboFacets();
 if(!facets.periods.some(p=>p.value===combo.period))combo.period=facets.periods.at(-1)?.value||'';
 facets=comboFacets();if(combo.program&&!facets.programs.includes(combo.program))combo.program='';
 const editions=measureFacets(combo).editions;if(combo.edition&&!editions.includes(combo.edition))combo.edition='';
 const scope=comboMeasures();
 if(combo.measure&&!scope.some(m=>m.id===combo.measure))combo.measure='';
 if(comboSelection&&!comboSelection.every(id=>scope.some(m=>m.id===id)))comboSelection=null;
 return facets;
}
function comboMeasures(){return !combo.region||!combo.period?[]:filterMeasures(allLive(),combo);}
function comboField(label,name,list,current,empty,allowAll=false){
 let html=selectField(label,name,list,current,empty,'data-combo');
 if(!list.length)html=html.replace('<select ','<select disabled ');
 else if(!allowAll)html=html.replace('<option value="">','<option value="" disabled>');
 return html;
}
function comboFiltersHTML(){
 const f=comboFacets(),missing=combo.region&&!f.inRegion.length;
 return `${comboField('Bundesland','region',f.regions,combo.region,missing?regionName(combo.region)+' · keine Daten':'Bundesland wählen')}${comboField('Förderperiode','period',f.periods,combo.period,f.periods.length?'Periode wählen':'Keine Förderperiode verfügbar')}${comboField('Programm','program',f.programs,combo.program,f.programs.length?'Alle verfügbaren Programme':'Keine Programme verfügbar',true)}<label class="field"><span>Maßnahmen durchsuchen</span><input type="search" data-combo="q" value="${h(combo.q)}" placeholder="Titel, Code oder Auflage" ${!f.inRegion.length?'disabled':''}></label>${searchScopeHTML(combo)}`;
}
function writeCombo(){const p=filterParams(combo);if(combo.measure)p.set('measure',combo.measure);if(comboSelection?.length===2)p.set('pair',comboSelection.join(','));if(combo.view==='list')p.set('view','list');route={name:'combinations',params:p};history.replaceState(null,'','#combinations'+(p.size?'?'+p:''));}
function updateComboFacets(){const el=document.querySelector('.combo-filters');if(el)el.innerHTML=comboFiltersHTML();}
function renderCombinations(){
 combo={...readFilters(),region:route.params.get('region')||combo.region||'BY',period:route.params.get('period')||combo.period||'p2023',measure:route.params.get('measure')||'',view:route.params.get('view')==='list'?'list':'matrix'};
 comboSelection=route.params.get('pair')?.split(',')||null;normalizeCombo();
 shell(heading('Kombinationsmöglichkeiten','Dokumentierte Beziehungen innerhalb eines Bundeslandes und einer Förderperiode. Dieselben Filter wie in der Maßnahmenübersicht grenzen beide Seiten der Kombination ein.')+`<div class="combo-filters">${comboFiltersHTML()}</div><div class="catalogue-layout combinations-layout">${filtersHTML('combinations')}<section class="catalogue-content" aria-label="Gefilterte Kombinationen"><div id="combo-body" aria-live="polite"></div></section></div>`,'Kombinationen');updateActiveFacets();writeCombo();renderComboBody();
}
function renderComboBody(){
 const list=comboMeasures().sort((a,b)=>String(a.code).localeCompare(String(b.code),'de',{numeric:true})),ids=new Set(list.map(m=>m.id));
 const el=document.getElementById('combo-body');if(!el)return;
 let selectionChanged=false;
 if(combo.measure&&!ids.has(combo.measure)){combo.measure='';selectionChanged=true;}
 if(comboSelection&&!comboSelection.every(id=>ids.has(id))){comboSelection=null;selectionChanged=true;}
 if(selectionChanged)writeCombo();
 if(!list.length){el.innerHTML=`${filterChips(combo)}<div class="catalogue-toolbar"><p><strong>0 Maßnahmenfassungen</strong></p>${csvExportButton(0)}</div><div class="empty"><h2>${comboFacets().inRegion.length?'Keine Maßnahme passt zu den Filtern':'Noch keine Maßnahmen für '+h(regionName(combo.region))}</h2><p>${comboFacets().inRegion.length?'Passe die Suche oder die Filter an. Beide Achsen verwenden dieselbe Auswahl.':'Für dieses Bundesland sind noch keine Daten hinterlegt. Wähle oben ein Bundesland mit verfügbaren Maßnahmen.'}</p>${comboFacets().inRegion.length?'<button class="btn" data-action="reset-filters">Filter zurücksetzen</button>':''}</div>`;return;}
 const relations=data.relations.filter(r=>ids.has(r.from)&&ids.has(r.to)&&!['same_measure','successor'].includes(r.type));
 const focus=combo.measure?list.find(m=>m.id===combo.measure):null;
 el.innerHTML=`${filterChips(combo)}<p class="combo-filter-explanation">Zeilen und Spalten zeigen nur Maßnahmen, die alle gewählten Filter und mindestens eine Bedingungsalternative erfüllen.</p><div class="catalogue-toolbar"><p><strong>${list.length} Maßnahmenfassungen</strong> · ${DE.format(relations.length)} Quellenregeln${focus?' · Fokus: '+h(focus.code):''}</p><div class="catalogue-toolbar-actions">${csvExportButton(list.length)}<div class="view-toggle"><button data-combo-view="matrix" class="${combo.view==='matrix'?'active':''}">Matrix</button><button data-combo-view="list" class="${combo.view==='list'?'active':''}">Regelliste</button></div></div></div><div class="legend"><span class="legend-item"><i class="swatch yes"></i>+ kombinierbar / Ergänzung</span><span class="legend-item"><i class="swatch conditional"></i>! mit Bedingung, Kürzung oder Quellenkonflikt</span><span class="legend-item"><i class="swatch no"></i>× ausgeschlossen</span><span class="legend-item"><i class="swatch unknown"></i>· nicht belegt</span></div>${combo.view==='matrix'?`<div class="combo-table-wrap"><table class="combo-table" aria-label="Kombinationsmatrix"><thead><tr><th>Maßnahme</th>${list.map(m=>`<th scope="col"><a class="th-link" title="${h(m.title+' · '+m.edition)}" href="${path('measure',{id:m.id})}">${h(m.code||'–')}</a></th>`).join('')}</tr></thead><tbody>${(focus?list.filter(m=>m.id===focus.id):list).map(a=>`<tr><th scope="row"><a href="${path('measure',{id:a.id})}" title="${h(a.title+' · '+a.edition)}"><strong>${h(a.code||'–')}</strong> ${h(a.title)}</a></th>${list.map(b=>{const self=a.id===b.id,rs=self?[]:pairRelations(a.id,b.id),state=self?'self':pairState(rs);return `<td><button class="combo-cell ${state}" ${self?'disabled':''} data-pair="${h(a.id+','+b.id)}" aria-label="${h((a.code||a.title)+' + '+(b.code||b.title)+': '+({yes:'Kombinierbar',no:'Ausgeschlossen',conditional:'Bedingung oder Quellenkonflikt',unknown:'Nicht belegt',self:'Dieselbe Maßnahme'}[state]))}" title="${h((a.code||a.title)+' × '+(b.code||b.title))}">${{self:'—',yes:'+',no:'×',conditional:'!',unknown:'·'}[state]}</button></td>`;}).join('')}</tr>`).join('')}</tbody></table></div>`:`<div>${relations.length?relations.map(r=>{const a=data.byId.get(r.from),b=data.byId.get(r.to);return `<div class="combo-list-row"><div><a href="${path('measure',{id:a.id})}"><strong>${h(a.code||'')}</strong> ${h(a.title)}</a></div><div><a href="${path('measure',{id:b.id})}"><strong>${h(b.code||'')}</strong> ${h(b.title)}</a><p>${h(relationLabel(r))}</p></div><button class="btn small" data-pair="${h(a.id+','+b.id)}">Quellenregel</button></div>`;}).join(''):'<div class="empty"><p>Keine dokumentierten Paarbeziehungen in dieser Auswahl.</p></div>'}</div>`}<p class="matrix-note">„Nicht belegt“ ist keine Freigabe. Die Matrix ist eine Übersicht über die erfassten Regeln; Prämien, Ausnahmen, Geltungsbereiche und abweichende Dokumentfassungen stehen in der Quellenregel. Unterschiedliche Einheiten werden nicht addiert.</p>${focus?`<button class="btn small" data-action="clear-combo-focus">Alle Matrixzeilen anzeigen</button>`:''}<div id="combo-inspector"></div>`;
 if(comboSelection)renderComboInspector(...comboSelection);
}
function renderComboInspector(aid,bid){const a=data.byId.get(aid),b=data.byId.get(bid);if(!a||!b)return;comboSelection=[aid,bid];const rs=pairRelations(aid,bid);const el=document.getElementById('combo-inspector');if(!el)return;const state=pairState(rs);el.innerHTML=`<section class="combo-inspector"><div class="eyebrow">${state==='conditional'?'Bedingungen und Fassungen beachten':state==='no'?'Ausschluss dokumentiert':state==='yes'?'Kombination dokumentiert':'Keine Paarregel erfasst'}</div><h2><a href="${path('measure',{id:aid})}">${h(a.code||'')} · ${h(a.title)}</a><br><span class="muted">mit</span> <a href="${path('measure',{id:bid})}">${h(b.code||'')} · ${h(b.title)}</a></h2>${rs.length?rs.map((r,i)=>`<div class="relation-card" data-detail-anchor="${h(r.id)}"><div class="relation-meta"><span class="tag ${r.type==='incompatible'?'note':'state'}">${h(relationLabel(r))}</span>${r.edition||r.source_version?`<span class="tag">${h(r.edition||r.source_version)}</span>`:''}<span class="tag gray">${h(r.scope==='same_area'?'Gleiche Fläche':r.scope==='same_operation'?'Gleicher Betrieb':r.scope||'')}</span></div><p class="fact-click" role="button" tabindex="0" ${sourceFactAttrs(r.source_refs,aid,r.description,r.id)}>${h(r.description)}</p>${r.status!=='documented'?`<p class="inline-note">${r.status==='unresolved'?'Die Übertragung dieser Quellenregel auf dieses konkrete Paar bleibt ungeklärt.':'Diese Paarzuordnung ist ein fachlicher Vorschlag.'}</p>`:''}${r.logic_group?'<p class="inline-note">Voraussetzung ist eine geeignete Maßnahme aus dieser Alternativgruppe; keine Verpflichtung zu sämtlichen verknüpften Maßnahmen.</p>':''}${r.combination?.note?`<p>${h(r.combination.note)}</p>`:''}${sourceButton(r.source_refs,'Regel im PDF ansehen',aid,r.description,r.id)}${r.type!=='incompatible'&&r.combination&&r.combination.mode!=='not_determined'?`<div class="field-pair" style="margin-top:17px">${selectField(a.code+' · Prämienvariante',i+'-a',a.payments.filter(isPayable).map(p=>({value:p.id,label:p.label+' · '+paymentText(p)})),a.payments.find(isPayable)?.id,'Variante wählen','data-combo-payment')}${selectField(b.code+' · Prämienvariante',i+'-b',b.payments.filter(isPayable).map(p=>({value:p.id,label:p.label+' · '+paymentText(p)})),b.payments.find(isPayable)?.id,'Variante wählen','data-combo-payment')}</div><div class="combo-result" id="combo-total-${i}"></div>`:`<div class="inline-note" style="margin-top:10px">${r.type==='incompatible'?h(calculateCombination(r).label):'Keine belastbare Gesamtprämie aus dieser Quellenregel ableitbar.'}</div>`}</div>`).join(''):'<p>Für dieses Paar ist in den erfassten Quellen keine konkrete Kombinationsregel zugeordnet. Daher wird keine Gesamtprämie berechnet.</p>'}</section>`;updateComboTotals();}
function updateComboTotals(){if(!comboSelection)return;const [aid,bid]=comboSelection,a=data.byId.get(aid),b=data.byId.get(bid);pairRelations(aid,bid).forEach((r,i)=>{const el=document.getElementById('combo-total-'+i);if(!el)return;const av=document.querySelector(`[data-combo-payment="${i}-a"]`)?.value,bv=document.querySelector(`[data-combo-payment="${i}-b"]`)?.value;const result=calculateCombination(r,a.payments.find(p=>p.id===av),b.payments.find(p=>p.id===bv));el.textContent=(result.kind==='value'?'Rechnerische Prämie aus dieser Regel: ':'')+result.label;});}
function documentClassificationReviewHTML(document){
 const coverage=data.classificationCoverageByDocument?.get(document.id);
 if(!coverage)return document.audit?`<p class="inline-note"><strong>Übernommener früherer Prüfvermerk:</strong> ${document.audit.pages_textually_reviewed}/${document.page_count} Seiten textuell, ${document.audit.pages_visually_reviewed} zusätzlich visuell geprüft. ${h(document.audit.coverage_note)}</p>`:'';
 const source={missing_original:'Original-PDF für diesen Prüfdurchgang nicht vorhanden',available_original:'Original-PDF verfügbar',unreadable_original:'Original-PDF nicht lesbar'}[coverage.source_status]||'Quellenverfügbarkeit prüfen';
 return `<p class="inline-note"><strong>Aktuelle Klassifikationsprüfung:</strong> ${h(source)}. ${coverage.pdf_reviewed_pages} von ${coverage.expected_pages} Originalseiten im aktuellen Durchgang geprüft; ${coverage.assertion_count} erfasste Klassifikationsaussagen mit dieser Quelle verknüpft.</p>`;
}
function renderSources(){shell(heading('Original-PDFs','Dokumentfassungen und vorhandene Quellenmarkierungen bleiben verknüpft. Der aktuelle Prüfstand unterscheidet gespeicherte Auszüge von der Prüfung vollständiger Original-PDFs.')+`<div class="doc-list">${data.documents.map(d=>{const count=allLive().filter(m=>m.source_documents.includes(d.id)).length;const marked=data.annotations.filter(a=>a.doc===d.id&&!a.historical_only);const pages=unique(marked.map(a=>a.page)).length;return `<article class="doc-card"><div class="doc-icon">${icon('file')}</div><div class="doc-info"><h2>${h(d.title)}</h2><p>${h(d.original_filename)} · ${h(measureRegionNames(d))} · ${d.page_count} Seiten</p><div class="measure-meta"><span class="tag">${count} Maßnahmenfassungen</span><span class="tag">${DE.format(marked.length)} Fundstellen</span></div><div class="coverage-track"><div class="coverage-fill" style="width:${100*pages/d.page_count}%"></div></div><span class="coverage-caption">${pages} von ${d.page_count} Seiten enthalten Zuordnungen · keine Aussage über inhaltliche Vollständigkeit</span>${documentClassificationReviewHTML(d)}${d.notes?.length?`<p class="inline-note" style="margin-top:10px">${h(d.notes.join(' '))}</p>`:''}</div><div class="doc-actions"><button class="btn small" data-open-doc="${d.id}">Markierungen ansehen</button><a class="btn small" href="${h(d.representation||d.pdf_files?d.url+'?v='+d.sha256:d.url)}" target="_blank" rel="noopener">${(d.pdf_files?.[d.pdf_variant||'source']?.kind||d.representation?.kind||'original')!=='original'?'PDF-Arbeitsfassung':'Original-PDF'}</a></div></article>`;}).join('')}</div>`,'PDF-Quellen');}
function renderSourceSupplements(){shell(heading('Quellenergänzungen & offene Fragen','Neue Originalquellen, vorgemerkte Maßnahmenfassungen und die konkret verbleibenden fachlichen Fragen.')+sourceSupplementsHTML(data,{path,jsonButton,sourceButton}),'Quellenergänzungen');}
function subjectMethodologyHTML(){
 const coverage=data.fact_search_index?.coverage,model=data.vocabularies?.subject_model||{};
 const total=Object.values(subjectGroups).reduce((sum,group)=>sum+(model[group]?.length||0),0);
 const coverageHTML=coverage?`<div class="measure-meta"><span class="tag">${DE.format(coverage.facts)} aktive Fakten</span><span class="tag">${DE.format(coverage.indexable)} im strukturierten Filter</span><span class="tag note">${DE.format(coverage.excluded)} vorerst nicht im Faktenfilter</span></div><p>Begriffszuordnung über alle aktiven Fakten: <strong>${DE.format(coverage.mapped)} zugeordnet</strong>, ${DE.format(coverage.partial)} teilweise zugeordnet, ${DE.format(coverage.unresolved)} offen. ${DE.format(coverage.requirements_without_facts)} aktive Auflagen-/Kontexteinträge haben noch keine strukturierten Fakten.</p><details class="concept-coverage"><summary>Abdeckung nach Thema</summary><div class="concept-table-wrap"><table><thead><tr><th>Thema</th><th>Fakten</th><th>Im Filter</th><th>Zuordnung teilweise</th><th>Zuordnung offen</th></tr></thead><tbody>${(coverage.by_topic||[]).map(row=>`<tr><th scope="row">${h(row.label||row.id)}</th><td>${DE.format(row.facts)}</td><td>${DE.format(row.indexable)}</td><td>${DE.format(row.partial)}</td><td>${DE.format(row.unresolved)}</td></tr>`).join('')}</tbody></table></div></details>`:'<p class="inline-note">Für diesen älteren Katalog ist noch kein berechneter Abdeckungsindex vorhanden.</p>';
 const groups=Object.entries(subjectGroups).filter(([,group])=>model[group]?.length).map(([role,group])=>`<details class="concept-glossary-group" data-concept-group><summary>${h(subjectRoles[role])} <span class="tag gray">${model[group].length}</span></summary><dl>${model[group].map(item=>`<div class="concept-glossary-entry" data-concept-search="${h(norm([item.id,item.label,...(item.aliases||[]),...(item.hidden_aliases||[]),item.definition,item.scope_note].filter(Boolean).join(' ')))}"><dt>${h(item.label)} <code>${h(item.id)}</code></dt><dd><p>${h(item.definition||'Definition wird ergänzt.')}</p>${item.scope_note?`<p class="muted">${h(item.scope_note)}</p>`:''}${item.aliases?.length?`<p><strong>Geprüfte Benennungen:</strong> ${h(item.aliases.join(' · '))}</p>`:''}${item.parents?.length?`<p><strong>Oberbegriff:</strong> ${item.parents.map(id=>h(subjectConcept(role,id)?.label||id)).join(' · ')}</p>`:''}</dd></div>`).join('')}</dl></details>`).join('');
 return `<section class="section-card" id="subject-concepts"><h2>Kontrollierte Bezüge & Abfrageabdeckung</h2><div class="section-body"><p>Thema, Tätigkeit, Gegenstand, Eigenschaft, Bezugspunkt, Material, Verfahren, Ereignis und Bezugsgröße haben feste IDs und eigene Definitionen. Die Begriffssuche erkennt geprüfte Benennungen und Suchschreibweisen; eine Auswahl speichert die ID innerhalb ihrer Rolle. Der unveränderte Originalbezug bleibt am Fakt erhalten.</p><p>Alle Merkmale einer Filterbedingung müssen am selben anwendbaren Fakt oder an einer ausdrücklich gebundenen Zeitvorgabe belegt sein. Ausnahmen werden separat als Ausnahme abgefragt und bleiben an ihren Gegenstand gebunden. Ein Stoff aus einer Ausnahme wird dadurch nicht zum Material der Hauptaussage. Verknüpfte UND-/ODER-Bedingungen können mehrere Fakten derselben Maßnahme suchen; sie ersetzen keine vollständige Prüfung ihrer Förderfähigkeit.</p>${coverageHTML}<p class="inline-note">„Begrifflich zugeordnet“ beschreibt die strukturierte Benennung. Quellenprüfung, taxonomische Passung und menschliche Freigabe sind eigenständige Prüfstände. Offene oder fehlerverdächtige Erfassungsmuster werden nicht als gesicherte Tätigkeiten angeboten; sie bleiben in den Maßnahmendetails sichtbar. Ein fehlender Treffer beweist daher keine Abwesenheit in der Originalquelle. Oberbegriffe werden nicht automatisch in konkrete Arten oder Stoffe aufgelöst.</p><details class="concept-glossary" data-concept-glossary><summary>Begriffsverzeichnis · ${total} Einträge</summary><label class="field"><span>Definition, ID oder Benennung finden</span><input type="search" data-concept-glossary-query placeholder="z. B. Düngung, Kalkung, Festmist" autocomplete="off"></label><p class="inline-note">Diese Suche durchsucht nur das Verzeichnis und verändert keine Maßnahmenfilter.</p><p class="help" data-concept-glossary-count aria-live="polite">${total} Begriffe</p>${groups}</details></div></section>`;
}
function renderAbout(){const s=data.stats||{};shell(heading('Daten & Methodik','Was die Daten aussagen, wie Zuordnungen entstehen und wo Ergänzungen nötig sind.')+`<div class="section-card"><h2>Stand der Erfassung</h2><div class="section-body"><p>Dieser Katalog bildet die bereitgestellte Dokumentauswahl ab. Mehrere Fassungen einer Maßnahme werden separat gezählt. Anhänge, die im Hauptdokument noch einmal vorkommen, werden als zusätzliche Fundstelle derselben Angabe verknüpft.</p><div class="measure-meta"><span class="tag">${allLive().length} Maßnahmenfassungen</span><span class="tag gray">${data.measures.length-allLive().length} Platzhalter gesondert erfasst</span><span class="tag">${data.activeRequirements.length} aktive Auflagen-/Kontexteinträge</span><span class="tag">${data.activeRequirements.reduce((n,r)=>n+(r.constraints?.length||0),0)} typisierte Bedingungen</span><span class="tag">${data.annotations.filter(a=>!a.historical_only).length} aktive Fundstellen</span></div><div class="info-box amber">Die maschinelle Strukturierung ist eine Arbeitsfassung. Ein Treffer im Mengenfilter sagt, dass eine erfasste Einzelbedingung passt; er entscheidet nicht über die Förderfähigkeit eines gesamten Betriebs. Zusätzliche Bedingungen, Alternativen und Ausnahmen stehen am Originalbeleg.</div>${data.source_audit?`<p><strong>Übernommener Prüfvermerk V${h((data.source_audit?.version||'5').split('.')[0])}:</strong> Der frühere Erfassungsstand vermerkt ${data.source_audit.pages_textually_reviewed} textuell und ${data.source_audit.pages_visually_reviewed} visuell geprüfte Seiten. Das ist keine Aussage über die Original-PDF-Prüfung der aktuellen Kontextüberarbeitung. Die Einzelprüfung einer Auflage und der Grad ihrer Formalisierung bleiben separat gekennzeichnet. Die detaillierten Prüfprotokolle stehen im zugehörigen Git-Versionsstand.</p>`:''}${data.notes?.length?`<ul class="data-quality">${data.notes.map(n=>`<li>${h(n)}</li>`).join('')}</ul>`:''}</div></div>${subjectMethodologyHTML()}${classificationMethodologyHTML()}<div class="section-card"><h2>Klassifikation mit Herkunft</h2><div class="section-body"><p><strong>CAPRI – Modellkategorien</strong>, <strong>JRC – Landwirtschaftliche Praktiken</strong> und <strong>JRC-CSP – Flächen- und Tierkategorien</strong> werden als getrennte Systeme geführt. Die JRC-CSP-Codeliste enthält die 14 beigefügten Flächen- und Tierkategorien samt Quellenangaben. Klassifikationen tragen einen Status, eine Begründung, die verwendete Codeliste und die zugrunde liegenden PDF-Belege.</p><p>„Vorschlag“ bedeutet: Ein Originalbeleg und eine veröffentlichte Klassendefinition passen fachlich zusammen; die Zuordnung wurde noch nicht durch dich freigegeben. Wo eine sichere Zuordnung fehlt, bleibt der Status offen.</p><p>Zusätzlich erschließen facettierte Auflagenbezüge die erwähnten Tätigkeiten und ihre Bedeutung. Die JRC-Klasse für Mineraldüngeverzicht kann einen ausdrücklich geregelten Verzicht abbilden. Eine Klasse für aktive Nachsaat wird dagegen nicht allein durch ein Nachsaatverbot belegt. Verpflichtung, Verbot, Erlaubnis und Ausnahmen stehen am jeweiligen Beleg. Die Codesuche durchsucht belegte Klassifikationsaussagen; zusätzliche Eigenschaften müssen innerhalb derselben Aussage passen. Offene Kandidaten sind über den Kontextfilter für offene Abbildungen gesondert auffindbar. Die vorhandenen Mengen-, Zeit- und Bedingungsfilter lassen sich weiter damit kombinieren.</p><p><a target="_blank" rel="noopener" href="https://publications.jrc.ec.europa.eu/repository/handle/JRC133862">JRC: A classification scheme based on farming practices (2024)</a><br><a target="_blank" rel="noopener" href="https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists">CAPRI: offizielle Codelisten</a><br><a target="_blank" rel="noopener" href="https://datam.jrc.ec.europa.eu/datam/mashup/CSP_DATA/index.html">JRC-CSP: CSPs Farm practices file · GAMS format</a></p></div></div><div class="section-card"><h2>Prämien, Einheiten und Beziehungen</h2><div class="section-body"><p>Ein Prämiensatz speichert Betrag, Währung, Basis, Einheit, Zahlungszeitraum und Bedingungen getrennt. Zusatzleistungen, Varianten, Höchstbeträge und Abzüge bleiben unterscheidbar. Ein Geldbetrag je Hektar wird nicht mit einem Betrag je Tier addiert.</p><p>Kombinierbarkeit benötigt einen Beleg und einen Geltungsbereich. „Nicht erfasst“ bleibt unbekannt. Beziehungen zur Erweiterung oder Anpassung sind gerichtet: von der Ergänzung zur Basismaßnahme. Gleichartige Maßnahmen über Förderperioden werden über eine Maßnahmenfamilie verbunden und als fachlicher Zuordnungsvorschlag sichtbar gemacht.</p></div></div><div class="section-card"><h2>PDF-Markierungen und offene Bereiche</h2><div class="section-body"><p>Jeder Beleg referenziert eine Original-PDF, die physische PDF-Seite und eine oder mehrere Bounding Boxes in PDF-Punkten. Vorhandene PDF-Dateien werden direkt dargestellt. Farben zeigen die ausgewählte Angabe, die aktuelle Maßnahme, kombinierbare Maßnahmen, Erweiterungen in beiden Richtungen sowie andere Maßnahmen.</p><p>Unmarkierte Flächen sind noch nicht zugeordnet. Markierte Flächen beweisen die Zuordnung einer Fundstelle, aber keine vollständige fachliche Prüfung des Textes. Gemeinsame Auflagen können mehreren Maßnahmen zugeordnet sein.</p></div></div>`,'Daten & Methodik');}
function changelogEvidenceHTML(block){
 const rows=Array.isArray(block.evidence)?block.evidence:[];
 if(!rows.length&&!block.evidence_note)return '';
 return `<details class="changelog-evidence"><summary>Belege und Detailberichte${rows.length?' · '+rows.length:''}</summary>${block.evidence_note?`<p>${h(block.evidence_note)}</p>`:''}<ul>${rows.map(row=>{
  const file=String(row.path||''),canonical=(data.canonicalFiles||[]).includes(file)&&/^data\/[A-Za-z0-9_./-]+\.json$/.test(file)&&!file.split('/').includes('..');
  const location=canonical?`<a href="data/canonical/${h(file.slice(5))}" target="_blank" rel="noopener"><code>${h(file)}</code></a>`:`<code>${h(file)}</code>`;
  return `<li><span>${h(row.label||'Projektdatei')}</span>${location}</li>`;
 }).join('')}</ul><p class="help">Projektpfade findest du im entpackten ZIP. Veröffentlichte JSON-Dateien lassen sich direkt öffnen.</p></details>`;
}
function changelogBlockHTML(block,addendum=false){
 return `${addendum?`<h3>${h(block.title||'Nachtrag')}</h3>`:''}${block.summary?`<p>${h(block.summary)}</p>`:''}<ul class="changelog-changes">${(block.changes||[]).map(change=>`<li>${h(change)}</li>`).join('')}</ul>${changelogEvidenceHTML(block)}`;
}
function renderChangelog(){
 if(Array.isArray(data.changelog?.commits)){
  const content=commitChangelogHTML(data.changelog,{
   escapeHTML:h,
   kind:route.params.get('kind')||'',
   region:route.params.get('region')||'',
   tag:route.params.get('tag')||'',
   commit:route.params.get('commit')||'',
  });
  shell(heading('Changelog','Commits und Versionsstände des Projekts.')+content+
   `<section class="changelog-mode-panel"><div><h2>Werkzeuge zur Datenpflege</h2><p>Zusätzliche Filter für Katalogversion, Subject-ID und Coverage-Notiz aktivieren.</p></div>${developerToggleHTML()}</section>`,'Changelog');
  return;
 }
 const history=data.changelog||{},entries=[...(history.entries||[])].sort((a,b)=>String(b.version).localeCompare(String(a.version),'de',{numeric:true}));
 const current=history.current_version||data.catalog_version||'',selected=route.params.get('version')||current;
 shell(heading('Changelog',h(history.description||'Die Entwicklung des Maßnahmenkatalogs von 0.1 bis 0.10.'),current?`<span class="changelog-current-version">Katalogversion <strong>${h(current)}</strong></span>`:'')+`<section class="changelog-mode-panel"><div><h2>Werkzeuge zur Datenpflege</h2><p>Im Entwicklermodus stehen zusätzliche Filter für Katalogversion, Subject-ID und Coverage-Notiz bei Maßnahmen und Kombinationen bereit. Die Einstellung bleibt auf diesem Gerät gespeichert.</p><p class="help">Beim Ausschalten werden die zusätzlichen Filter aufgehoben.</p></div>${developerToggleHTML()}</section>${history.history_note?`<p class="changelog-history-note">${h(history.history_note)}</p>`:''}${entries.length?`<div class="changelog-layout"><nav class="changelog-version-nav" aria-label="Katalogversionen">${entries.map(entry=>`<a href="${path('changelog',{version:entry.version})}" ${entry.version===selected?'aria-current="true"':''}>${h(entry.version)}${entry.version===current?'<span>Aktuell</span>':''}</a>`).join('')}</nav><div class="changelog-entries">${entries.map(entry=>`<article class="section-card changelog-entry${entry.version===current?' current':''}" id="changelog-${h(String(entry.version).replaceAll('.','-'))}" data-changelog-version="${h(entry.version)}"><header><span class="changelog-version">${h(entry.version)}</span><h2>${h(entry.title)}</h2>${entry.version===current?'<span class="tag">Aktueller Katalogstand</span>':''}</header><div class="section-body">${entry.addendum?`<section class="changelog-addendum">${changelogBlockHTML(entry.addendum,true)}</section>`:''}${changelogBlockHTML(entry)}</div></article>`).join('')}</div></div>`:'<div class="empty"><h2>Noch keine Versionshistorie hinterlegt</h2></div>'}`,'Changelog');
 if(route.params.has('version')&&entries.some(entry=>entry.version===selected))requestAnimationFrame(()=>document.getElementById('changelog-'+selected.replaceAll('.','-'))?.scrollIntoView({block:'start'}));
}
function renderQueryLab(){
 shell('<div id="query-lab-root"><p class="help" role="status">Abfragelabor wird geöffnet …</p></div>','Abfragelabor');
 const generation=queryLabGeneration,container=document.getElementById('query-lab-root');
 import('./query-lab.js').then(({mountQueryLab})=>{
  if(generation!==queryLabGeneration||!container.isConnected)return;
  queryLabInstance=mountQueryLab(container,{data,sourceButton,jsonButton,notify});
 }).catch(error=>{
  if(generation!==queryLabGeneration||!container.isConnected)return;
  container.innerHTML=`<div class="error-banner"><h1>Abfragelabor</h1><p>${h(error.message)}</p><p>Bitte die Projektdateien prüfen und die Seite neu laden.</p></div>`;
 });
}
function render(){
 queryLabGeneration++;queryLabInstance?.destroy();queryLabInstance=null;
 const parts=location.hash.slice(1).split('?');route={name:parts[0]||'measures',params:new URLSearchParams(parts.slice(1).join('?'))};
 if(route.params.has('developerMode')){developerMode=['1','true'].includes(route.params.get('developerMode'));rememberDeveloperMode();}
 ({measures:renderMeasures,regions:renderRegions,periods:renderPeriods,measure:renderMeasure,combinations:renderCombinations,sources:renderSources,query:renderQueryLab,'source-supplements':renderSourceSupplements,changelog:renderChangelog,about:renderAbout}[route.name]||renderMeasures)();
 if(viewer?.opened&&route.name==='measure'&&data.byId.has(route.params.get('id'))&&viewer.measureId!==route.params.get('id'))viewer.setMeasureContext(route.params.get('id'));
 document.title=(route.name==='measure'?(data.byId.get(route.params.get('id'))?.code||'Maßnahme'):route.name==='query'?'Abfragelabor · Deja METT':'Deja METT')+' · Maßnahmen & Quellen';
 if(viewer?.opened)app.scrollTo(0,0);else window.scrollTo(0,0);
 if(route.name==='measure'&&route.params.get('field')){
  const descriptor=resolveDetail(route.params.get('id'),route.params.get('field'));
  requestAnimationFrame(()=>revealDashboardDetail(app,descriptor,{reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches}));
 }
 if(route.name==='about'&&route.params.get('section')==='concepts')requestAnimationFrame(()=>document.getElementById('subject-concepts')?.scrollIntoView({block:'start'}));
}
app.addEventListener('click',e=>{
 const concept=e.target.closest('[data-rule-concept]');if(concept){
  const index=Number(concept.dataset.conceptRule),field=concept.dataset.ruleConcept,value=concept.dataset.conceptId,state=activeFilters(),rule=state.rules?.[index];
  if(!rule||!subjectGroups[field]||!subjectConcept(field,value))return;
  const offered=ruleOptions(ruleScopeMeasures(state),rule,data)[subjectGroups[field]]||[];
  if(!offered.some(item=>item.value===value))return;
  conceptQueries.delete(index);state.rules[index]=sanitizeRule({...rule,[field]:value},ruleScopeMeasures(state),field,data);
  applyFilterUpdate({refreshRules:true,focus:{index,field}});return;
 }
 const labelClose=e.target.closest('[data-class-label-close]');if(labelClose){const settings=labelClose.closest('[data-class-label-settings]');if(settings){settings.open=false;settings.querySelector('summary')?.focus();}return;}
 const labelPreset=e.target.closest('[data-class-label-preset]');if(labelPreset){updateClassificationLabels(defaultClassificationLabelPreferences());notify('Prägende Klassifikationslabels eingestellt. Die Maßnahmenauswahl bleibt gleich.');return;}
 for(const settings of app.querySelectorAll('[data-class-label-settings][open]'))if(!settings.contains(e.target))settings.open=false;
 const classLanguage=e.target.closest('[data-class-language]');if(classLanguage){e.preventDefault();const scheme=classLanguage.dataset.languageScheme;setTaxonomyLanguage(scheme,classLanguage.dataset.classLanguage);refreshClassificationLanguage(scheme,{focusControl:true});return;}
 const classButton=e.target.closest('[data-class-action]');
 if(classButton){e.preventDefault();e.stopPropagation();if(classButton.disabled)return;
  const {classAction:action,classScheme:scheme,classId:id,measure:measureId,classField:fieldId}=classButton.dataset;
  if(action==='taxonomy'){taxonomyDialog.open({scheme,id,measureId,fieldId,trigger:classButton});return;}
  const descriptor=detailIndex.get(measureId,fieldId);if(!descriptor)return;
  if(action==='json')viewer.openJson(descriptor);
  else viewer.open({measureId,refs:descriptor.refs,label:descriptor.claim||descriptor.label,fieldId,detail:descriptor});return;
 }
 const taxonomy=e.target.closest('[data-open-taxonomy]');if(taxonomy){e.preventDefault();const scheme=taxonomy.dataset.openTaxonomy,id=selectedAnimalClasses(activeFilters()[scheme]).find(value=>value!==UNMAPPED_ANIMAL);taxonomyDialog.open({scheme,id:id||data.taxonomies.schemes[scheme].root,trigger:taxonomy});return;}
 const animalView=e.target.closest('[data-animal-view]');if(animalView){e.preventDefault();const view=normalizeAnimalView(animalView.dataset.animalView);activeFilters().animalView=activeFilters().animalView===view?'':view;applyFilterUpdate({refreshRules:true,classFocus:{scheme:ANIMAL_SCHEME,view}});return;}
 const selection=e.target.closest('[data-select-class]');if(selection){e.preventDefault();if(selection.disabled)return;const scheme=selection.dataset.selectClass,state=activeFilters(),value=selection.dataset.classValue;
  if(scheme===ANIMAL_SCHEME){const current=selectedAnimalClasses(state[scheme]);state[scheme]=value?(current.includes(value)?current.filter(id=>id!==value):[...current,value]):[];applyFilterUpdate({refreshRules:true,classFocus:{scheme,selection:true,value}});}
  else{state[scheme]=value;state.classFacets={...normalizeClassificationFacets(state.classFacets),[scheme]:Object.fromEntries(Object.entries(normalizeClassificationFacets(state.classFacets)[scheme]||{}).filter(([key])=>Object.hasOwn(CONTEXT_FACET_LABELS,key)))};applyFilterUpdate({refreshRules:true,classFocus:{scheme}});}return;}
 const searchMode=e.target.closest('[data-search-mode]');if(searchMode){const state=activeFilters();state.searchMode=searchMode.dataset.searchMode;refreshSearchScope();applyFilterUpdate({refreshRules:true});return;}

 const requirementTab=e.target.closest('[data-requirement-tab]');if(requirementTab){const scope=requirementTab.dataset.requirementTab;if(activateRequirementTab(app,scope)){route.params.set('tab',scope);route.params.delete('field');history.replaceState(null,'',path(route.name,Object.fromEntries(route.params)));}return;}
 const factPart=e.target.closest('[data-fact-json-field]');if(factPart){const descriptor=resolveDetail(factPart.dataset.measure,factPart.dataset.factJsonField);if(descriptor)viewer.openJson({...descriptor,focusPointer:factPart.dataset.factFocus});return;}
 const json=e.target.closest('[data-json-field]');if(json){const descriptor=resolveDetail(json.dataset.measure,json.dataset.jsonField);if(descriptor)viewer.openJson(descriptor);return;}
 const source=e.target.closest('[data-sources]');if(source&&!e.target.closest('a')){viewer.open({measureId:source.dataset.measure,refs:source.dataset.sources.split(','),label:source.dataset.claim,fieldId:source.dataset.field,detail:resolveDetail(source.dataset.measure,source.dataset.field,source.dataset.sources.split(','),source.dataset.claim)});return;}
 const doc=e.target.closest('[data-open-doc]');if(doc){const m=data.byId.get(doc.dataset.measure);const first=m?.title_source_refs?.map(id=>data.annotationById.get(id)).find(a=>a?.doc===doc.dataset.openDoc);const explicitPage=Number(doc.dataset.docPage);const document=data.documents.find(d=>d.id===doc.dataset.openDoc);const page=Number.isInteger(explicitPage)&&explicitPage>=1&&explicitPage<=document?.page_count?explicitPage:first?.page||1;viewer.open({documentId:doc.dataset.openDoc,measureId:m?.id,page});return;}
 const scroll=e.target.closest('[data-scroll]');if(scroll){e.preventDefault();document.getElementById(scroll.dataset.scroll)?.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});return;}
 const p=e.target.closest('[data-page]');if(p&&!p.disabled){page=Number(p.dataset.page);renderResults();document.querySelector('.catalogue-content')?.scrollIntoView({block:'start'});return;}
 const remove=e.target.closest('[data-remove-rule]');if(remove){const state=activeFilters();conceptQueries.clear();state.rules.splice(Number(remove.dataset.removeRule),1);if(state.rules[0])state.rules[0].connector='and';applyFilterUpdate({refreshRules:true});return;}
 const connector=e.target.closest('[data-rule-connector]');if(connector){const index=Number(connector.dataset.ruleConnector),state=activeFilters(),rule=state.rules[index];if(index>0&&rule){rule.connector=rule.connector==='or'?'and':'or';applyFilterUpdate({refreshRules:true});document.querySelector(`[data-rule-connector="${index}"]`)?.focus({preventScroll:true});}return;}
 const pair=e.target.closest('[data-pair]');if(pair&&!pair.disabled){renderComboInspector(...pair.dataset.pair.split(','));writeCombo();document.getElementById('combo-inspector')?.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});return;}
 const cv=e.target.closest('[data-combo-view]');if(cv){combo.view=cv.dataset.comboView;writeCombo();renderComboBody();return;}
 const clearFacet=e.target.closest('[data-clear-class-facet]');if(clearFacet){const state=activeFilters(),scheme=clearFacet.dataset.classScheme,field=clearFacet.dataset.clearClassFacet,facets=normalizeClassificationFacets(state.classFacets);if(facets[scheme])delete facets[scheme][field];state.classFacets=normalizeClassificationFacets(facets);applyFilterUpdate({refreshRules:true,classFocus:{scheme}});return;}
 const action=e.target.closest('[data-action]')?.dataset.action;
 if(action==='toggle-developer-mode'){setDeveloperMode(!developerMode);return;}
 if(action==='export-csv'){exportFilteredCSV();return;}
 if(action==='menu')document.querySelector('.sidebar').classList.toggle('open');
 if(action==='reset-filters'){conceptQueries.clear();developerSearch={devSubject:'',devCoverageNote:''};if(route.name==='combinations'){combo={...defaults(),region:combo.region,period:combo.period,view:combo.view,measure:''};comboSelection=null;writeCombo();renderCombinations();}else{filters=defaults();writeFilters();renderMeasures();}}
 if(action==='toggle-filters'){const panel=document.querySelector('.filter-panel');panel.classList.toggle('collapsed');const b=e.target.closest('button');b.textContent=panel.classList.contains('collapsed')?'Öffnen':'Schließen';b.setAttribute('aria-expanded',String(!panel.classList.contains('collapsed')));}
 if(action==='add-rule'){const state=activeFilters();state.rules??=[];if(state.rules.length>=20){notify('Bis zu 20 Bedingungen lassen sich gemeinsam verknüpfen.');return;}state.rules.push(createRule());applyFilterUpdate({refreshRules:true,focus:{index:state.rules.length-1,field:'modality'}});}
 if(action==='example'){const state=activeFilters();state.rules=[{...createRule(),dimension:'animal_count',unit:'head',value:'12'}];applyFilterUpdate({refreshRules:true});const panel=document.querySelector('.filter-panel');panel?.classList.remove('collapsed');const toggle=panel?.querySelector('[data-action="toggle-filters"]');if(toggle){toggle.textContent='Schließen';toggle.setAttribute('aria-expanded','true');}notify('12 Tiere: Treffer erfüllen eine erfasste Tierzahl-Bedingung. Tierart kann weiter eingegrenzt werden.');}
 if(action==='clear-combo-focus'){combo.measure='';writeCombo();renderComboBody();}
});
app.addEventListener('keydown',e=>{
 const conceptPicker=e.target.closest('.concept-picker');
 if(conceptPicker&&['Escape','ArrowDown','ArrowUp'].includes(e.key)){
  const input=conceptPicker.querySelector('[data-concept-query]');
  if(e.key==='Escape'){
   e.preventDefault();conceptQueries.delete(Number(input.dataset.conceptQuery));input.value='';
   conceptPicker.querySelector('.concept-suggestions').innerHTML='';input.focus();return;
  }
  const choices=[...conceptPicker.querySelectorAll('[data-rule-concept]')],at=choices.indexOf(e.target);
  if(choices.length){e.preventDefault();const next=e.key==='ArrowUp'?(at<=0?choices.length-1:at-1):(at+1)%choices.length;choices[next].focus();}return;
 }
 const labelSettings=e.target.closest('[data-class-label-settings]');
 if(labelSettings?.open&&e.key==='Escape'){
  e.preventDefault();e.stopPropagation();labelSettings.open=false;labelSettings.querySelector('summary')?.focus();return;
 }
 const picker=e.target.closest('[data-class-picker]');
 if(picker&&['ArrowDown','ArrowUp','Home','End','Escape'].includes(e.key)){
  const details=picker.querySelector('details');if(e.key==='Escape'){details.open=false;details.querySelector('summary').focus();return;}
  if(!details.open)details.open=true;
  const opts=[...picker.querySelectorAll('[data-select-class]')].filter(b=>!b.disabled&&!b.hidden),at=opts.indexOf(e.target);
  if(opts.length){e.preventDefault();const next=e.key==='Home'?0:e.key==='End'?opts.length-1:(at+(e.key==='ArrowUp'?-1:1)+opts.length)%opts.length;opts[next].focus();}return;
 }

 const tab=e.target.closest('[data-requirement-tab]');
 if(tab&&['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
  const tabs=[...app.querySelectorAll('[data-requirement-tab]')],at=tabs.indexOf(tab);
  const next=e.key==='Home'?0:e.key==='End'?tabs.length-1:(at+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
  e.preventDefault();tabs[next].click();tabs[next].focus();return;
 }
 if((e.key==='Enter'||e.key===' ')&&e.target.matches('[role="button"][data-sources]')){e.preventDefault();e.target.click();}
});
function updateInput(e){
 const el=e.target;
 if(el.matches('[data-concept-query]')){
  const index=Number(el.dataset.conceptQuery),rule=activeFilters().rules?.[index];if(!rule)return;
  conceptQueries.set(index,el.value);
  const results=document.getElementById('concept-suggestions-'+index);
  if(results)results.innerHTML=conceptSuggestionsHTML(index,el.value,ruleOptions(ruleScopeMeasures(),rule,data));return;
 }
 if(el.matches('[data-concept-glossary-query]')){
  const query=norm(el.value),glossary=el.closest('[data-concept-glossary]');let count=0;
  for(const group of glossary.querySelectorAll('[data-concept-group]')){
   let matches=0;for(const row of group.querySelectorAll('[data-concept-search]')){row.hidden=!!query&&!row.dataset.conceptSearch.includes(query);if(!row.hidden)matches++;}
   group.hidden=!matches;if(query&&matches)group.open=true;count+=matches;
  }
  glossary.querySelector('[data-concept-glossary-count]').textContent=count+' '+(count===1?'Begriff':'Begriffe');return;
 }
 if(el.matches('[data-class-label-setting]')){
  if(e.type!=='change')return;
  const key=el.dataset.classLabelSetting,current=classificationLabelPreferences[key];if(!Array.isArray(current))return;
  updateClassificationLabels({...classificationLabelPreferences,[key]:el.checked?[...new Set([...current,el.value])]:current.filter(value=>value!==el.value)});return;
 }
 if(el.matches('[data-search-class]')){const q=norm(el.value);for(const row of el.closest('[data-class-picker]').querySelectorAll('[data-class-search]'))row.hidden=!row.dataset.classSearch.includes(q);return;}
 if(el.matches('[data-developer-search]')){searchDeveloperOptions(el);return;}
 if(el.matches('[data-class-hierarchy]')){
  if(el.type==='radio'&&!el.checked)return;
  const state=activeFilters(),scheme=el.dataset.classHierarchy;
  state.classHierarchy=normalizeClassificationHierarchy({...normalizeClassificationHierarchy(state.classHierarchy),[scheme]:el.value});
  applyFilterUpdate({refreshRules:true,classFocus:{scheme,hierarchy:true,value:el.value}});return;
 }
 if(el.matches('[data-class-facet]')){
  const state=activeFilters(),scheme=el.dataset.classScheme,field=el.dataset.classFacet;
  if(!CLASSIFICATION_SCHEMES.some(row=>row.id===scheme)||!classificationFacetLabels[field])return;
  const facets=normalizeClassificationFacets(state.classFacets);
  const selected=Array.isArray(facets[scheme]?.[field])?[...facets[scheme][field]]:facets[scheme]?.[field]?[facets[scheme][field]]:[];
  const represented=el.dataset.classSelectedValues?JSON.parse(el.dataset.classSelectedValues):[el.value];
  const next=el.type==='checkbox'?(el.checked?[...new Set([...selected,el.value])]:selected.filter(value=>!represented.includes(value))):el.value?[el.value]:[];
  state.classFacets=normalizeClassificationFacets({...facets,[scheme]:{...facets[scheme],[field]:next}});
  applyFilterUpdate({refreshRules:true,classFocus:{scheme,field,value:el.value}});return;
 }
 if(el.matches('[data-filter]')){
  const state=activeFilters(),field=el.dataset.filter;
  if(DEVELOPER_FILTER_KEYS.includes(field)&&!normalizeDeveloperFilters(state).developerMode)return;
  if(el.type==='radio'&&!el.checked)return;
  state[field]=field===ANIMAL_SCHEME?selectedAnimalClasses([...el.selectedOptions].map(option=>option.value)):el.value;
  const classificationChanged=CLASSIFICATION_SCHEMES.some(row=>row.id===field);
  if(classificationChanged&&field!==ANIMAL_SCHEME)state.classFacets={...normalizeClassificationFacets(state.classFacets),[field]:Object.fromEntries(Object.entries(normalizeClassificationFacets(state.classFacets)[field]||{}).filter(([key])=>Object.hasOwn(CONTEXT_FACET_LABELS,key)))};
  if(['region','period','program','edition'].includes(field)){
   if(route.name==='combinations')normalizeCombo();else normalizeMeasureFilters(field);
   sanitizeActiveRules();updateActiveFacets();
  }
  applyFilterUpdate({refreshRules:true,classFocus:classificationChanged?{scheme:field}:null,developerFocus:DEVELOPER_FILTER_KEYS.includes(field)?field:null});return;
 }
 if(el.matches('[data-rule]')){
  const state=activeFilters(),index=Number(el.closest('[data-rule-index]').dataset.ruleIndex),field=el.dataset.rule;
  const before=normalizeRule(state.rules[index]),next={...before,[field]:el.value};
  if(field==='dimension'&&(ruleUsesDate(before)!==ruleUsesDate(next)||['action','category'].includes(next.dimension)))next.value='';
  state.rules[index]=e.type==='change'&&field!=='mode'?sanitizeRule(next,ruleScopeMeasures(state),field,data):normalizeRule(next);
  applyFilterUpdate({refreshRules:e.type==='change',focus:e.type==='change'?{index,field}:null});return;
 }
 if(el.matches('[data-combo]')){
  const field=el.dataset.combo;combo[field]=el.value;
  if(field!=='q'){normalizeCombo();sanitizeActiveRules();updateComboFacets();updateActiveFacets();document.querySelector(`[data-combo="${field}"]`)?.focus({preventScroll:true});}
  applyFilterUpdate({refreshRules:true});return;
 }
 if(el.matches('[data-combo-payment]'))updateComboTotals();
 if(el.id==='sort-measures'){sort=el.value;renderResults();}
}
app.addEventListener('input',e=>{if(e.target.tagName==='INPUT'&&!['checkbox','radio'].includes(e.target.type))updateInput(e);});app.addEventListener('change',e=>{if(e.target.tagName==='SELECT'||['date','checkbox','radio'].includes(e.target.type))updateInput(e);});
bindFactSegmentPreview(app,{resolveDetail,focusJsonField:descriptor=>viewer?.focusJsonField(descriptor)});
// boot renders the latest hash once the catalogue and source workspaces are ready.
window.addEventListener('hashchange',()=>{if(data)render();});
const taxonomyCountsCache=new Map();
function taxonomyCounts(scheme,id){if(!taxonomyCountsCache.has(scheme))taxonomyCountsCache.set(scheme,new Map(classificationCountOptions(allLive(),{classHierarchy:{[scheme]:'direct'}},scheme).map(row=>[row.id,row.count])));return taxonomyCountsCache.get(scheme).get(id)||0;}
async function boot(){try{const res=await fetch(new URL('data/catalog.json',document.baseURI));if(!res.ok)throw new Error(`Katalog nicht erreichbar (${res.status})`);data=prepareCatalogue(await res.json());detailIndex=createDetailIndex(data);viewer=new SourceWorkspace(data,navigateToDetail,{resolveJson:input=>detailIndex.resolve(input),resolveTargets:input=>detailIndex.targets(input),canonicalFiles:data.canonicalFiles});taxonomyDialog=new TaxonomyDialog(data,{assignments:taxonomyTargets,counts:taxonomyCounts,navigate:navigateToDetail,languageChanged:scheme=>refreshClassificationLanguage(scheme),openPdf:descriptor=>viewer.open({measureId:descriptor.measureId,refs:descriptor.refs,label:descriptor.claim||descriptor.label,fieldId:descriptor.fieldId,detail:descriptor}),openJson:descriptor=>viewer.openJson(descriptor)});render();}catch(error){console.error(error);app.innerHTML=`<main class="startup-error"><h1>Deja METT konnte nicht starten</h1><div class="error-banner"><p>${h(error.message)}</p><p>Bitte das ZIP vollständig entpacken und <strong>START.bat</strong> (Windows) oder <strong>python start.py</strong> ausführen. Das Skript baut den Katalog aus den Einzeldateien und öffnet das Dashboard.</p></div></main>`;}}
boot();
