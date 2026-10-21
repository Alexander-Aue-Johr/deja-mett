/** A question-first workbench over the derived, read-only SQLite copy. */
import {escapeHTML as h} from './model.js';
import {
 createQueryState, createQueryBlock, normalizeQueryState, queryOptions,
 compileQuery, compileEvidenceQuery, getQueryPresets, suggestSQL,
 QUERY_BLOCK_KINDS, SQL_EXAMPLES,
} from './query-model.js';
import {createQueryClient} from './query-client.js';

const STORAGE_KEY='deja-mett.query-lab.v1';
const ROLE_LABELS={topic:'Thema',action:'Tätigkeit',object:'Gegenstand / Fläche',property:'Eigenschaft',reference:'Bezugspunkt',material:'Material / Stoff',method:'Verfahren',event:'Ereignis',basis:'Bezugsgröße'};
const COLUMN_LABELS={measure_id:'Maßnahmenfassung',code:'Code',title:'Maßnahme',region:'Bundesland',period:'Förderperiode',edition:'Fassung',requirement_id:'Auflage',fact_id:'Fakt',count:'Anzahl',n:'Anzahl'};
const GLYPHS={spark:'<path d="m12 3 2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4L12 3Z"/>',play:'<path d="m8 5 11 7-11 7V5Z"/>',plus:'<path d="M12 5v14M5 12h14"/>',sql:'<path d="m8 7-5 5 5 5m8-10 5 5-5 5m-3-12-2 14"/>',layers:'<path d="m12 3 9 5-9 5-9-5 9-5Zm-9 9 9 5 9-5m-18 5 9 5 9-5"/>',arrow:'<path d="M4 12h16m-6-6 6 6-6 6"/>',check:'<path d="m5 12 4 4L19 6"/>',book:'<path d="M12 6C8 3 5 3 2 4v16c4-1 7-1 10 2 3-3 6-3 10-2V4c-3-1-6-1-10 2Zm0 0v16"/>',search:'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',reset:'<path d="M4 10a8 8 0 1 1 1 8M4 4v6h6"/>',close:'<path d="m6 6 12 12M6 18 18 6"/>',database:'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>'};
const icon=name=>`<svg viewBox="0 0 24 24" class="icon" aria-hidden="true">${GLYPHS[name]||GLYPHS.layers}</svg>`;
const number=value=>new Intl.NumberFormat('de-DE').format(value||0);
const clone=value=>JSON.parse(JSON.stringify(value));
const optionsArray=value=>Array.isArray(value)?value:[];
const valueOf=option=>typeof option==='object'?(option.value??option.id??option.code):option;
const labelOf=option=>typeof option==='object'?(option.label??option.name??option.code??option.id??option.value):option;
const searchText=value=>String(value??'').normalize('NFD').replace(/\p{M}/gu,'').toLocaleLowerCase('de-DE').replace(/ß/g,'ss').trim();

/** Render existing controlled context values; keep SQL and evidence unchanged. */
export function queryEvidenceReasonLabel(reason,facets={}){
 const labels=new Map(['roles','meanings'].flatMap(key=>optionsArray(facets[key])).map(value=>[valueOf(value),labelOf(value)]));
 return String(reason||'Passende Aussage').split(' · ').map(part=>labels.get(part)||part).join(' · ');
}

export function findQueryConcepts(concepts,query,limit=7){
 const needle=searchText(query);if(needle.length<2)return [];
 const order=['action','material','method','object','topic','event','basis','property','reference'];
 return concepts.map(concept=>{
  const label=searchText(concept.label),aliases=[...(concept.aliases||[]),...(concept.hidden_aliases||[])].map(searchText),id=searchText(concept.id);
  const exact=label===needle||id===needle||aliases.includes(needle),matches=exact||[label,id,...aliases].some(value=>value.includes(needle));
  return {concept,matches,rank:(exact?0:10)+Math.max(0,order.indexOf(concept.role))};
 }).filter(hit=>hit.matches).sort((a,b)=>a.rank-b.rank||a.concept.label.localeCompare(b.concept.label,'de')).slice(0,limit).map(hit=>hit.concept);
}

/** Canonical successor edges point from the newer record to its older predecessor. */
export function relationDirectionOptions(type){
 return type==='successor'?
  [{id:'outgoing',label:'Mit gespeichertem Vorgänger (neuere Fassung)'},{id:'incoming',label:'Mit gespeichertem Nachfolger (ältere Fassung)'}]:
  [{id:'outgoing',label:'Von dieser zur verknüpften Maßnahme'},{id:'incoming',label:'Von der verknüpften zu dieser Maßnahme'}];
}

export function readQueryLabPreference(storage=globalThis.localStorage){
 try{const saved=JSON.parse(storage?.getItem(STORAGE_KEY)||'null');return saved?.version===1?saved:null;}catch{return null;}
}

export function queryResultsCSV(result){
 const cell=value=>{
  let text=value==null?'':String(value);
  // A downloaded data cell must not become a spreadsheet formula.
  if(typeof value==='string'&&/^[\s]*[=+@\-\t\r]/.test(text))text="'"+text;
  return '"'+text.replaceAll('"','""')+'"';
 };
 return '\uFEFF'+[result.columns,...result.rows].map(row=>row.map(cell).join(';')).join('\r\n');
}

function savedPreference(){try{return readQueryLabPreference(globalThis.localStorage);}catch{return null;}}
function sourceRefs(row){
 const value=row.source_refs_json??row.source_refs??row.annotation_ids??row.source_ref_ids??row.annotation_id??[];
 if(Array.isArray(value))return value;
 try{const parsed=JSON.parse(value);if(Array.isArray(parsed))return parsed;}catch{}
 return typeof value==='string'?value.split(',').filter(Boolean):[];
}

export function mountQueryLab(container,{data,sourceButton=()=>'',jsonButton=()=>'',notify=()=>{},client:providedClient}={}){
 let destroyed=false,ready=false,busy=false,metadata=null,initializing=null;
 let state=createQueryState(),mode='builder',sqlDraft='',hasManualDraft=false,paletteOpen=false;
 let compiled=null,compileError='',runError='',result=null,executedSignature='',resultMode='builder',resultState=null;
 let resultPage=0,evidenceOpen='',evidenceLoading=false,evidenceRows=null,evidenceError='',evidenceToken=0;
 let completion=null,completionIndex=0,completionDismissed=false,renderRevision=0,runGeneration=0,status={stage:'loading',message:'Relationale Lesekopie wird vorbereitet.',progress:0};
 const PAGE_SIZE=20;
 const preference=savedPreference();
 const conceptSearch=new Map();
 const aborter=new AbortController();
 const client=providedClient||createQueryClient({onStatus(value){if(destroyed)return;status=value||status;renderStatus();}});

 function opts(field){
  try{return optionsArray(queryOptions(field,metadata?.facets||{}));}catch{return [];}
 }
 function conceptOpts(role){return optionsArray(metadata?.facets?.concepts).filter(c=>c.role===role).map(c=>({id:c.id,label:c.label,description:c.definition}));}
 function fieldOptions(field,fallback=[]){const values=opts(field);return values.length?values:fallback;}
 function selectedLabel(field,value){const item=opts(field).find(x=>String(valueOf(x))===String(value));return labelOf(item)||value;}
 function save(){
  if(!ready)return;
  try{globalThis.localStorage?.setItem(STORAGE_KEY,JSON.stringify({version:1,state,mode,sqlDraft,hasManualDraft}));}catch{/* The current page remains usable without browser storage. */}
 }
 function signature(){return JSON.stringify(mode==='sql'?{mode,sql:sqlDraft}:{mode,state});}
 function compile(){
  compileError='';
  try{compiled=compileQuery(state,metadata?.facets||{});}catch(error){compiled=null;compileError=error.message||String(error);}
 }
 function select(label,key,value,list,{group=null,empty='Beliebig',description=''}={}){
  return `<label class="ql-field"><span>${h(label)}</span><select ${group===null?'data-ql-global':'data-ql-field'}="${h(key)}" ${group===null?'':`data-ql-group="${group}"`}>${empty===null?'':`<option value="">${h(empty)}</option>`}${optionsArray(list).map(option=>`<option value="${h(valueOf(option))}" ${String(valueOf(option))===String(value)?'selected':''}>${h(labelOf(option))}</option>`).join('')}</select>${description?`<small>${h(description)}</small>`:''}</label>`;
 }
 function input(label,key,value,{group=null,placeholder='',type='text',description=''}={}){
  return `<label class="ql-field"><span>${h(label)}</span><input type="${type}" ${group===null?'data-ql-global':'data-ql-field'}="${h(key)}" ${group===null?'':`data-ql-group="${group}"`} value="${h(value??'')}" placeholder="${h(placeholder)}" ${type==='number'?'step="any"':''}>${description?`<small>${h(description)}</small>`:''}</label>`;
 }
 function factBlock(group,index){
  const exceptions=optionsArray(metadata?.facets?.concepts).filter(c=>['action','material','method'].includes(c.role)).map(c=>({id:c.role+':'+c.id,label:c.label+' · '+ROLE_LABELS[c.role]}));
  const selectedException=group.exceptionId?group.exceptionRole+':'+group.exceptionId:'';
  const roles=[['material','Material / Stoff'],['object','Gegenstand / Fläche'],['method','Verfahren'],['topic','Thema'],['property','Eigenschaft'],['reference','Bezugspunkt'],['basis','Bezugsgröße'],['event','Ereignis']];
  const hasDetail=roles.some(([key])=>group[key])||group.rulePosition||group.mappingStatus||group.origin||group.documentId||group.quantityDimension||group.quantityUnit||group.quantityOperator||group.quantityMin!==''&&group.quantityMin!=null||group.quantityMax!==''&&group.quantityMax!=null||group.dateFrom||group.dateTo;
  return `<div class="ql-concept-search"><label class="ql-field"><span>Begriff oder Synonym finden</span><input type="search" data-ql-concept-search="${index}" value="${h(conceptSearch.get(index)||'')}" placeholder="z. B. Düngung, Kalkung, Mahd …" autocomplete="off" aria-controls="ql-concepts-${index}" aria-expanded="false"></label><div class="ql-concept-options" id="ql-concepts-${index}" data-ql-concepts="${index}"></div></div><div class="ql-field-row">${select('Welche Tätigkeit?','action',group.action,conceptOpts('action'),{group:index,empty:'Tätigkeit auswählen'})}${select('Wie ist sie geregelt?','modality',group.modality,fieldOptions('modality',metadata.facets.modalities),{group:index,empty:'Jede Bedeutung'})}</div>
   <details class="ql-exception-slot" ${selectedException||group.exceptionMode?'open':''}><summary>Ausnahme berücksichtigen <small>${selectedException?h(conceptOpts(group.exceptionRole).find(c=>c.id===group.exceptionId)?.label||group.exceptionId):group.exceptionMode==='reviewed_none'?'Ausdrücklich geprüft: keine Ausnahme':'z. B. Düngungsverbot mit erlaubter Kalkung'}</small></summary><div class="ql-field-row">${select('Belegte Ausnahme','exceptionChoice',selectedException,exceptions,{group:index,empty:'Nicht einschränken'})}${select('Prüfung der Ausnahmen','exceptionMode',group.exceptionMode||'',[{id:'has',label:'Mindestens eine passende Ausnahme belegt'},{id:'reviewed_none',label:'Ausdrücklich geprüft: keine Ausnahme'}],{group:index,empty:'Nicht einschränken'})}</div><p>Eine Ausnahme bleibt mit ihrem Fakt verknüpft. Sie wird nicht zur Haupttätigkeit oder zum verwendeten Material.</p></details>
   <details class="ql-block-details" ${hasDetail?'open':''}><summary>Genauer eingrenzen <span>Material, Herkunft, Bezugsgröße, Menge …</span></summary><div class="ql-field-grid">${roles.map(([key,label])=>select(label,key,group[key],conceptOpts(key),{group:index})).join('')}${select('Herkunft dieser Aussage','origin',group.origin,fieldOptions('origin',metadata.facets.origins),{group:index})}${select('Quelle dieses Fakts','documentId',group.documentId,fieldOptions('document',metadata.facets.documents),{group:index,empty:'Jede belegte Quelle',description:'Die Quelle muss genau diesen Fakt belegen.'})}${select('Position in der Regel','rulePosition',group.rulePosition,fieldOptions('rulePosition',[{id:'whole',label:'Ganze Aussage'},{id:'alternative',label:'Alternative'},{id:'condition',label:'Bedingung'},{id:'exception',label:'Ausnahme'}]),{group:index})}${select('Begriffliche Zuordnung','mappingStatus',group.mappingStatus,fieldOptions('mappingStatus',[{id:'mapped',label:'Zugeordnet'},{id:'partial',label:'Teilweise zugeordnet'},{id:'unresolved',label:'Offen'}]),{group:index})}</div>
    <fieldset class="ql-threshold"><legend>In der Quelle genannter Zahlenwert</legend><div class="ql-field-grid">${select('Art der Größe','quantityDimension',group.quantityDimension,fieldOptions('quantityDimension',metadata.facets.dimensions),{group:index})}${select('Einheit','quantityUnit',group.quantityUnit,fieldOptions('quantityUnit',metadata.facets.units),{group:index})}${input('Wert mindestens','quantityMin',group.quantityMin,{group:index,type:'number',placeholder:'z. B. 5'})}${input('Wert höchstens','quantityMax',group.quantityMax,{group:index,type:'number',placeholder:'offen'})}${select('Vergleichswort in der Quelle','quantityOperator',group.quantityOperator,opts('quantityOperator'),{group:index,empty:'Jeder Operator'})}</div><p>Gesucht wird ein erfasster Grenz- oder Zahlenwert. Ob ein Betrieb die Vorschrift erfüllt, wird damit nicht berechnet.</p></fieldset>
    <fieldset class="ql-threshold"><legend>In der Quelle genannter Termin</legend><div class="ql-field-row">${input('Termin ab','dateFrom',group.dateFrom,{group:index,placeholder:'z. B. 06-15'})}${input('Termin bis','dateTo',group.dateTo,{group:index,placeholder:'z. B. 07-31'})}</div><p>Wiederkehrende Termine als MM-TT, konkrete Daten als JJJJ-MM-TT. Die Suche betrifft den genannten Termin; der Originaloperator bleibt im Beleg erhalten.</p></fieldset>
   </details>`;
 }
 function groupFields(group,index){
  if(group.kind==='fact')return factBlock(group,index);
  if(group.kind==='usecode'){
   const codes=optionsArray(metadata.facets.landUseCodes||metadata.facets.land_use_codes),unique=[...new Set(codes.map(c=>c.code??c.id))].sort((a,b)=>String(a).localeCompare(String(b),'de',{numeric:true}));
   return `<div class="ql-field-row">${select('Konkreter Nutzcode','code',group.code,unique.map(code=>({id:code,label:String(code)})),{group:index,empty:'Nutzcode auswählen'})}${select('Art des Belegs','matchMode',group.matchMode||'reference',[{id:'reference',label:'Ein Bezug zum Nutzcode ist belegt'},{id:'eligible',label:'Ausdrücklich förderfähige Nutzung'}],{group:index,empty:null})}</div><p class="ql-binding-note">Der Code bleibt an Bundesland, Förderperiode und Quellenfassung gebunden. Ein bloßer Bezug bedeutet noch keine Förderfähigkeit.</p>`;
  }
  if(group.kind==='classification'){
   const classes=optionsArray(metadata.facets.classifications),schemes=[...new Set(classes.map(c=>c.scheme))].map(id=>({id,label:({capri:'CAPRI',jrc:'JRC – Praktiken',jrc_csp:'JRC-CSP',eurostat_animals:'Eurostat – Tiere'})[id]||id}));
   return `<div class="ql-field-row">${select('Klassifikationssystem','scheme',group.scheme,schemes,{group:index,empty:'System auswählen'})}${select('Klasse','classId',group.classId,classes.filter(c=>!group.scheme||c.scheme===group.scheme).map(c=>({id:c.id,label:c.code+' · '+c.label})),{group:index,empty:'Klasse auswählen'})}</div><details class="ql-block-details" ${group.origin||group.role||group.meaning?'open':''}><summary>Kontext der Klassifikationsaussage</summary><div class="ql-field-grid">${select('Herkunft','origin',group.origin,fieldOptions('origin',metadata.facets.origins),{group:index})}${select('Fachliche Rolle','role',group.role,opts('role'),{group:index})}${select('Bedeutung','meaning',group.meaning,opts('meaning'),{group:index})}</div></details><p class="ql-binding-note">Klasse und Kontext müssen zur selben belegten Aussage gehören. Die Darstellungseinstellung für Klassenlabels spielt hier keine Rolle.</p>`;
  }
  if(group.kind==='payment')return `<div class="ql-field-grid">${input('Betrag mindestens','min',group.min,{group:index,type:'number',placeholder:'z. B. 100'})}${input('Betrag höchstens','max',group.max,{group:index,type:'number',placeholder:'offen'})}${select('Einheit','unit',group.unit,fieldOptions('paymentUnit',metadata.facets.units),{group:index})}${select('Prämienbasis','basis',group.basis,fieldOptions('paymentBasis',[{id:'area',label:'Fläche'},{id:'animal',label:'Tiere'},{id:'tree',label:'Bäume'},{id:'operation',label:'Betrieb'}]),{group:index})}${select('Zahlungszeitraum','paymentPeriod',group.paymentPeriod??'year',[{id:'year',label:'Jährlich'},{id:'once',label:'Einmalig'}],{group:index,empty:'Jeder Zeitraum'})}${select('Art der Prämienzeile','paymentKind',group.paymentKind??'base_variant',opts('paymentKind'),{group:index,empty:'Alle Prämienarten'})}</div><p class="ql-binding-note">Betrag, Einheit, Zeitraum und Basis müssen zur selben Prämienzeile gehören. Unterschiedliche Prämien werden nicht addiert.</p>`;
  if(group.kind==='later_absence')return `${select('Spätere Vergleichsperiode','laterPeriod',group.laterPeriod,fieldOptions('period',metadata.facets.periods),{group:index,empty:'Vergleichsperiode auswählen'})}${select('Was soll wiedergefunden werden?','matchBy',group.matchBy||'family',[{id:'family',label:'Dieselbe gespeicherte Maßnahmenfamilie'},{id:'code',label:'Derselbe Code im selben Bundesland'}],{group:index,empty:null})}<p class="ql-caution">Gesucht wird ein fehlender späterer Katalogeintrag zu einer gespeicherten Maßnahmenfamilie oder zu einem Code. Erfassungslücken und Umbenennungen sind möglich. Das ist kein Nachweis, dass eine Maßnahme abgeschafft wurde.</p>`;
  if(group.kind==='source')return select('Originaldokument','documentId',group.documentId,fieldOptions('document',(data?.documents||[]).map(d=>({id:d.id,label:d.title}))),{group:index,empty:'Quelle auswählen'});
  if(group.kind==='successor')return `<div class="ql-field-grid">${select('Art der gespeicherten Beziehung','type',group.type,opts('relationType'),{group:index,empty:'Jede Beziehung'})}${select('Prüfstatus der Beziehung','status',group.status,opts('relationStatus'),{group:index})}${select('Richtung','direction',group.direction||'outgoing',relationDirectionOptions(group.type),{group:index,empty:null})}${select('Periode der verknüpften Maßnahme','laterPeriod',group.laterPeriod,fieldOptions('period',metadata.facets.periods),{group:index})}</div><p class="ql-binding-note">Abgefragt werden gespeicherte Beziehungen einschließlich gekennzeichneter inhaltlicher Ableitungen. Eine solche Zuordnung belegt keine amtliche Rechtsnachfolge. Prüfstatus und Begründung stehen am Treffer.</p>`;
  return '';
 }
 function blocksHTML(){
  const kinds=optionsArray(QUERY_BLOCK_KINDS);
  return (state.groups||[]).map((group,index)=>{
   const kind=kinds.find(k=>(k.id||k.kind)===group.kind),label=kind?.label||group.kind;
   return `${index?`<div class="ql-join"><span>${state.combine==='any'?'ODER':'UND'}</span><small>${state.combine==='any'?'Mindestens ein Baustein passt':'Zusätzlich erfüllt dieselbe Maßnahme'}</small></div>`:''}<article class="ql-block" data-ql-block="${index}"><header><span class="ql-block-number">${index+1}</span><h3>${h(label)}</h3><button type="button" class="ql-icon-btn" data-ql-action="remove-block" data-ql-index="${index}" aria-label="Baustein ${index+1} entfernen" title="Baustein entfernen">${icon('close')}</button></header><div class="ql-block-body">${groupFields(group,index)}</div></article>`;
  }).join('');
 }
 function paletteHTML(){
  return `<div class="ql-palette" ${paletteOpen?'':'hidden'}><h3>Was möchtest du zusätzlich wissen?</h3><div class="ql-palette-grid">${optionsArray(QUERY_BLOCK_KINDS).map(kind=>`<button type="button" data-ql-action="add-block" data-ql-kind="${h(kind.id||kind.kind)}"><strong>${h(kind.label)}</strong><span>${h(kind.description||'')}</span></button>`).join('')}</div></div>`;
 }
 function builderHTML(){
  return `<section class="ql-builder" aria-label="Fachliche Abfragebausteine"><div class="ql-target"><span class="ql-step-dot">1</span><div><small>Ich suche</small><strong>Maßnahmen</strong></div><span class="ql-target-tail">mit diesen Merkmalen</span></div>
   <details class="ql-location" ${state.region||state.period||state.program?'open':''}><summary><span>Wo und wann?</span><small>${h([state.region&&selectedLabel('region',state.region),state.period&&selectedLabel('period',state.period),state.program&&selectedLabel('program',state.program)].filter(Boolean).join(' · ')||'Alle erfassten Bundesländer und Förderperioden')}</small></summary><div class="ql-field-grid">${select('Bundesland','region',state.region,fieldOptions('region',metadata.facets.regions),{empty:'Alle Bundesländer'})}${select('Förderperiode','period',state.period,fieldOptions('period',metadata.facets.periods),{empty:'Alle Förderperioden'})}${select('Programm','program',state.program,fieldOptions('program',metadata.facets.programs),{empty:'Alle Programme'})}</div></details>
   <div class="ql-blocks">${blocksHTML()||'<div class="ql-empty-builder"><strong>Welche Eigenschaft interessiert dich?</strong><p>Füge einen Baustein hinzu oder starte mit einer Beispielfrage oben.</p></div>'}</div>
   ${state.groups.length>1?`<label class="ql-combine">Verknüpfung <select data-ql-global="combine"><option value="all" ${state.combine==='all'?'selected':''}>Alle Bausteine müssen passen · UND</option><option value="any" ${state.combine==='any'?'selected':''}>Mindestens ein Baustein passt · ODER</option></select></label>`:''}
   <button type="button" class="ql-add" data-ql-action="palette" aria-expanded="${paletteOpen}">${icon('plus')} Baustein hinzufügen</button>${paletteHTML()}
  </section>`;
 }
 function sqlHTML(editable=false){
  return `<section class="ql-code-panel ${editable?'is-editable':''}" aria-label="${editable?'SQL-Abfrage bearbeiten':'Erzeugte SQL-Abfrage'}"><header><span>${icon('sql')} ${editable?'Deine SQL-Abfrage':'Das steckt hinter deiner Frage'}</span><button type="button" data-ql-action="copy" class="ql-code-action" title="SQL kopieren">${icon('copy')} Kopieren</button></header>
   ${editable?`<div class="ql-sql-examples"><label for="ql-sql-example">Mit einer Auswertung beginnen</label><select id="ql-sql-example" data-ql-sql-example><option value="">SQL-Beispiel auswählen …</option>${SQL_EXAMPLES.map(example=>`<option value="${h(example.id)}">${h(example.label)}</option>`).join('')}</select></div><div class="ql-editor-wrap"><label class="ql-sr-only" for="query-sql-editor">SQL-Abfrage</label><textarea id="query-sql-editor" class="ql-sql-editor" data-ql-sql spellcheck="false" autocapitalize="off" autocomplete="off" aria-describedby="query-sql-help">${h(sqlDraft)}</textarea><div class="ql-suggestions" data-ql-suggestions hidden></div></div><div class="ql-code-foot"><span id="query-sql-help">Strg + Eingabe ausführen · Strg + Leertaste Vorschläge<br>Eigenes SQL bleibt beim Wechsel zu Bausteinen erhalten.</span><button type="button" class="ql-code-action" data-ql-action="take-builder">SQL aus Bausteinen übernehmen</button></div>`:`<pre class="ql-sql-preview" tabindex="0"><code>${highlightSQL(compiled?.displaySQL||'-- Ergänze einen Baustein für deine Frage.')}</code></pre><div class="ql-code-foot"><span>Stabile Begriffs-IDs statt unscharfer Textsuche.</span><button type="button" class="ql-code-action" data-ql-action="mode-sql">Selbst bearbeiten ${icon('arrow')}</button></div>`}
  </section>`;
 }
 function dictionaryHTML(){
  return `<details class="ql-dictionary"><summary>${icon('book')} SQL-Nachschlagewerk <span>Tabellen, Felder und Beziehungen kennenlernen</span></summary><p>Der visuelle Einstieg benötigt keine Tabellennamen. Wenn du eigene SQL-Abfragen schreibst, findest du hier die lesbare Struktur der Datenbank.</p><div class="ql-dictionary-grid">${optionsArray(metadata.dictionary).map(table=>`<details><summary><strong>${h(table.label||table.name)}</strong><code>${h(table.name)}</code></summary><p>${h(table.description||'')}</p><ul>${optionsArray(table.columns).map(column=>`<li><button type="button" data-ql-action="insert-column" data-ql-insert="${h(table.name+'.'+column.name)}" title="In den SQL-Editor einsetzen"><code>${h(column.name)}</code></button><span>${h(column.label||column.description||'')}</span></li>`).join('')}</ul></details>`).join('')}</div></details>`;
 }
 function examplesHTML(){
  const presets=getQueryPresets(metadata?.facets||{});
  return `<section class="ql-examples" aria-label="Beispielfragen"><div class="ql-section-heading"><h2>Mit einer Frage beginnen</h2><span>Auswählen, verändern, entdecken.</span></div><div class="ql-example-grid">${presets.slice(0,6).map((preset,index)=>`<button type="button" class="ql-example" data-ql-action="preset" data-ql-preset="${h(preset.id)}"><span class="ql-example-icon">${icon(index===0?'spark':index===1?'layers':index===2?'search':'book')}</span><strong>${h(preset.label)}</strong><span>${h(preset.description||'')}</span>${icon('arrow')}</button>`).join('')}</div>${presets.length>6?`<details class="ql-more-examples"><summary>Weitere Fragen ausprobieren</summary><div class="ql-example-grid">${presets.slice(6).map(preset=>`<button type="button" class="ql-example" data-ql-action="preset" data-ql-preset="${h(preset.id)}"><strong>${h(preset.label)}</strong><span>${h(preset.description||'')}</span>${icon('arrow')}</button>`).join('')}</div></details>`:''}</section>`;
 }
 function heroHTML(){
  return `<header class="ql-hero"><div><p class="ql-eyebrow">Von der Frage zum Beleg</p><h1>Abfragelabor<span class="ql-title-dot">.</span></h1><p>Du stellst die Frage. Die Bausteine verbinden die Daten.<br class="ql-wide-only"> SQL wächst mit – und jeder Treffer bleibt nachvollziehbar.</p></div><div class="ql-db-status" data-ql-status aria-live="polite"></div></header>`;
 }
 function renderStatus(){
  const slot=container.querySelector('[data-ql-status]');
  if(slot)slot.innerHTML=`${icon('database')}<div><strong>${ready?'Relationale Lesekopie bereit':'SQLite wird vorbereitet'}</strong><span>${h(ready?(metadata?.cacheStatus==='cached'?'Gespeicherte Abbildung geladen':metadata?.cacheStatus==='session'?'Für diese Sitzung bereit':'Aus dem aktuellen Datenstand gebaut'):(status.message||'Wird vorbereitet …'))}</span>${ready?`<small>${number(metadata?.stats?.measures??data?.measures?.length)} Maßnahmenfassungen · nur lesend</small>`:''}</div>`;
  const progress=container.querySelector('[data-ql-progress]');if(progress)progress.value=Math.max(0,Math.min(1,Number(status.progress)||0));
  const text=container.querySelector('[data-ql-loading-text]');if(text)text.textContent=status.message||'Datenbank wird vorbereitet …';
 }
 function renderLoading(error=''){
  container.innerHTML=`<div class="query-lab">${heroHTML()}<section class="ql-loading" aria-live="polite"><div class="ql-loading-orbit">${icon(error?'book':'database')}</div><h2>${error?'Die Datenbank konnte noch nicht geöffnet werden':'Deine Daten bekommen eine zweite Perspektive'}</h2><p>${error?h(error):'Beim ersten Besuch entsteht aus den kanonischen Daten eine relationale SQLite-Lesekopie. Deine Originaldaten bleiben unverändert.'}</p>${error?'<button type="button" class="btn primary" data-ql-action="retry">Erneut versuchen</button>':'<progress data-ql-progress max="1" value="0" aria-label="Datenbank wird vorbereitet"></progress><small data-ql-loading-text></small>'}</section></div>`;
  renderStatus();
 }
 function render(){
  if(destroyed||!ready)return;
  renderRevision++;compile();
  container.innerHTML=`<div class="query-lab">${heroHTML()}${examplesHTML()}
   <section class="ql-workbench" aria-label="Abfrage erstellen"><div class="ql-workbench-top"><div class="ql-mode-tabs" role="group" aria-label="Art der Abfrage"><button type="button" data-ql-action="mode-builder" aria-pressed="${mode==='builder'}">${icon('layers')} Bausteine</button><button type="button" data-ql-action="mode-sql" aria-pressed="${mode==='sql'}">${icon('sql')} SQL selbst schreiben</button></div><button type="button" class="btn subtle small" data-ql-action="reset">${icon('reset')} Neu beginnen</button></div>
    <div class="ql-query-layout ${mode==='sql'?'ql-sql-mode':''}">${mode==='builder'?builderHTML()+sqlHTML(false):sqlHTML(true)}</div>
    <div class="ql-question" aria-live="polite"><span class="ql-step-dot">2</span><div><small>Deine Frage</small><p data-ql-question>${h(mode==='sql'?'Die selbst geschriebene SQL-Abfrage ausführen.':compiled?.question||compiled?.summary||'Alle erfassten Maßnahmen finden.')}</p></div></div>
    <div data-ql-warnings>${warningsHTML()}</div>
    <div class="ql-runbar"><div><button type="button" class="btn primary ql-run" data-ql-action="run" ${busy||mode==='builder'&&compileError?'disabled':''}>${icon('play')} ${busy?'Abfrage läuft …':'Frage beantworten'}</button><button type="button" class="btn" data-ql-action="cancel" ${busy?'':'hidden'}>Abbrechen</button></div><p>Die Abfrage liest nur die abgeleitete Datenbank.<br>Die Maßnahmenfilter des Dashboards bleiben unverändert.</p></div>
   </section>
   <section class="ql-results" data-ql-results aria-labelledby="ql-results-heading">${resultsHTML()}</section>
   ${dictionaryHTML()}
   <p class="ql-footnote">Eine fehlende Zuordnung oder ein fehlender späterer Eintrag beweist keine Abwesenheit in der Originalquelle. <a href="#about?section=concepts">Begriffe &amp; Abfrageabdeckung ansehen</a></p>
  </div>`;
  renderStatus();
 }
 function warningsHTML(){
  const warnings=mode==='builder'?(compiled?.warnings||[]):[];
  return (compileError&&mode==='builder'?`<p class="ql-error" role="alert">${h(compileError)}</p>`:'')+warnings.map(w=>`<p class="ql-caution">${h(typeof w==='string'?w:w.message||w.label||'')}</p>`).join('');
 }
 function refreshDraft(){
  compile();save();
  const question=container.querySelector('[data-ql-question]');if(question)question.textContent=mode==='sql'?'Die selbst geschriebene SQL-Abfrage ausführen.':compiled?.question||compiled?.summary||'Alle erfassten Maßnahmen finden.';
  const preview=container.querySelector('.ql-sql-preview code');if(preview)preview.innerHTML=highlightSQL(compiled?.displaySQL||'-- Bitte die Frage vervollständigen.');
  const warnings=container.querySelector('[data-ql-warnings]');if(warnings)warnings.innerHTML=warningsHTML();
  const run=container.querySelector('[data-ql-action="run"]');if(run)run.disabled=busy||mode==='builder'&&!!compileError;
  renderResults();
 }
 function rowObject(row,columns=result?.columns||[]){return Object.fromEntries(columns.map((c,i)=>[c,row[i]]));}
 function measureFor(row){const object=rowObject(row),id=object.measure_id||object.id;return id&&(data?.byId?.has(id)||data?.measures?.some(m=>m.id===id))?id:'';}
 function evidenceHTML(){
  if(evidenceLoading)return '<p class="ql-evidence-status" role="status">Passende Aussagen werden geladen …</p>';
  if(evidenceError)return `<p class="ql-error">${h(evidenceError)}</p>`;
  if(!evidenceRows?.length)return '<p class="ql-evidence-status">Für diese Abfrage gibt es keinen einzelnen Faktbeleg. Die Maßnahmendetails zeigen die gespeicherten Quellen und Beziehungen.</p>';
  return `<div class="ql-evidence-list">${evidenceRows.map(row=>{
   const refs=sourceRefs(row),field=row.field_id||row.fact_id||row.assertion_id||row.requirement_id||'';
   const origin=optionsArray(metadata.facets.origins).find(value=>value.id===row.origin)?.label||({own:'Maßnahme selbst',common:'Gemeinsame Vorschrift',parent:'Direkter Maßnahmen-Parent'})[row.origin]||row.origin;
   const relationStatus=row.relation_status&&(optionsArray(metadata.facets.relationStatuses).find(value=>value.id===row.relation_status)?.label||({inferred:'Inhaltlich abgeleitet',source:'In Quelle angegeben',unresolved:'Offen'})[row.relation_status]||row.relation_status);
   return `<article><div><div class="ql-evidence-tags"><span class="tag">${h(relationStatus?'Gespeicherte Beziehung':queryEvidenceReasonLabel(row.kind||row.reason,metadata.facets))}</span>${relationStatus?`<span class="tag ql-conditional">${h(relationStatus)}</span>`:''}${origin?`<span class="tag ql-origin">${h(origin)}</span>`:''}${row.conditional?'<span class="tag ql-conditional">Bedingt</span>':''}${row.alternative?'<span class="tag ql-conditional">Regelalternative</span>':''}${row.negated?'<span class="tag ql-conditional">Negierter Regelteil</span>':''}</div><p>${h(row.label||row.text||row.fact_label||row.requirement_text||row.title||field)}</p>${row.quote?(relationStatus?`<p><strong>Gespeicherte Begründung:</strong> ${h(row.quote)}</p>`:`<blockquote>${h(row.quote)}</blockquote>`):''}${row.context?`<small>${h(row.context)}</small>`:''}${row.conditional?'<small>Bedingte Aussage: Die tatsächliche Betroffenheit eines Betriebs ist damit nicht festgestellt.</small>':''}</div>${sourceButton(refs,'Beleg öffnen',evidenceOpen,row.label||row.text||'',field)||jsonButton(evidenceOpen,field,refs,row.label||'')}</article>`;
  }).join('')}</div>`;
 }
 function resultsHTML(){
  const stale=!!result&&executedSignature!==signature();
  const count=result?.rows?.length||0,shown=result?.rows?.slice(resultPage*PAGE_SIZE,(resultPage+1)*PAGE_SIZE)||[];
  const header=`<div class="ql-result-heading"><div><span class="ql-step-dot">3</span><h2 id="ql-results-heading">${result?`${number(count)}${result.truncated?'+':''} ${resultMode==='builder'?'Maßnahmenfassungen':'Ergebniszeilen'}`:'Hier erscheinen deine Antworten'}</h2></div>${result?`<div class="ql-result-tools"><span>${number(Math.round(result.elapsedMs||0))} ms</span><button type="button" class="btn small" data-ql-action="csv">CSV herunterladen</button></div>`:''}</div>`;
  if(runError)return header+`<div class="ql-error" role="alert"><strong>Die Abfrage wurde nicht ausgeführt.</strong><p>${h(runError)}</p></div>`+(result?'<p class="ql-result-stale">Die vorherigen Ergebnisse bleiben erhalten. Starte die korrigierte Frage erneut.</p>':'');
  if(!result)return header+'<div class="ql-result-empty"><span>'+icon('search')+'</span><p>Die Frage ist vorbereitet. Mit <strong>„Frage beantworten“</strong> siehst du die Treffer und kannst ihre Belege öffnen.</p></div>';
  if(!count)return header+(stale?'<p class="ql-result-stale">Die Frage wurde geändert. Die Anzeige gehört noch zur letzten Ausführung.</p>':'')+'<div class="ql-result-empty"><span>'+icon('search')+'</span><p><strong>Keine Treffer für diese Kombination.</strong><br>Entferne einen Baustein oder erweitere die Auswahl. Fehlende Treffer können auch an noch offenen Erfassungen liegen.</p></div>';
  const columns=result.columns.map((name,index)=>({name,index})).filter(c=>!(resultMode==='builder'&&c.name==='measure_id'));
  return header+(stale?'<p class="ql-result-stale">Die Frage wurde geändert. <strong>Frage erneut beantworten</strong>, um die Treffer zu aktualisieren.</p>':'')+(result.truncated?'<p class="ql-caution">Die Ausgabe wurde begrenzt. Verfeinere die Frage oder fasse Zeilen mit COUNT / GROUP BY zusammen. Der CSV-Download enthält die angezeigte Ergebnismenge.</p>':'')+(result.cellTruncated?'<p class="ql-caution">Sehr lange Zellinhalte wurden für diese Ausgabe gekürzt. Der CSV-Download enthält dieselbe gekürzte Ausgabe.</p>':'')+`<div class="ql-table-scroll" tabindex="0" aria-label="Abfrageergebnisse"><table class="ql-result-table"><thead><tr>${columns.map(c=>`<th scope="col">${h(COLUMN_LABELS[c.name]||c.name)}</th>`).join('')}${resultMode==='builder'?'<th scope="col">Nachvollziehen</th>':''}</tr></thead><tbody>${shown.map(row=>{
   const mid=measureFor(row),link='#measure?id='+encodeURIComponent(mid);
   return `<tr>${columns.map(({name,index})=>`<td class="${name==='title'?'ql-result-title':''}">${mid&&(name==='title'||name==='code')?`<a href="${h(link)}">${h(row[index]??'—')}</a>`:h(row[index]??'—')}</td>`).join('')}${resultMode==='builder'?`<td><button type="button" class="btn small" data-ql-action="evidence" data-ql-measure="${h(mid)}" aria-expanded="${evidenceOpen===mid}" ${mid?'':'disabled'}>${evidenceOpen===mid?'Belege schließen':'Warum dieser Treffer?'}</button></td>`:''}</tr>${evidenceOpen===mid&&mid?`<tr class="ql-evidence-row"><td colspan="${columns.length+1}"><div class="ql-evidence-head"><strong>Belege für diese Frage</strong><a href="${h(link)}">Maßnahme öffnen ${icon('arrow')}</a></div>${evidenceHTML()}</td></tr>`:''}`;
  }).join('')}</tbody></table></div>${count>PAGE_SIZE?`<div class="ql-pagination"><span>${resultPage*PAGE_SIZE+1}–${Math.min((resultPage+1)*PAGE_SIZE,count)} von ${number(count)}</span><div><button type="button" class="btn small" data-ql-action="previous" ${resultPage===0?'disabled':''}>Zurück</button><button type="button" class="btn small" data-ql-action="next" ${(resultPage+1)*PAGE_SIZE>=count?'disabled':''}>Weiter</button></div></div>`:''}`;
 }
 function renderResults(){const slot=container.querySelector('[data-ql-results]');if(slot)slot.innerHTML=resultsHTML();}
 function setBusy(value){busy=value;const run=container.querySelector('[data-ql-action="run"]'),cancel=container.querySelector('[data-ql-action="cancel"]');if(run){run.disabled=value||mode==='builder'&&!!compileError;run.innerHTML=icon('play')+(value?' Abfrage läuft …':' Frage beantworten');}if(cancel)cancel.hidden=!value;container.querySelector('[data-ql-results]')?.setAttribute('aria-busy',String(value));}
 async function run({scroll=false}={}){
  if(!ready||busy||destroyed)return;
  compile();if(mode==='builder'&&!compiled){render();return;}
  const query=mode==='sql'?{sql:sqlDraft,params:{}}:compiled;
  if(!query.sql?.trim()){runError='Schreibe zuerst eine SQL-Abfrage oder wähle eine Beispielfrage.';renderResults();return;}
  runError='';setBusy(true);renderResults();closeCompletion();
  const nextSignature=signature(),nextState=clone(state),nextMode=mode,generation=++runGeneration;
  try{
   const response=await client.query(query.sql,query.params||{});
   if(destroyed||generation!==runGeneration)return;
   result=response;executedSignature=nextSignature;resultState=nextState;resultMode=nextMode;resultPage=0;evidenceOpen='';evidenceRows=null;evidenceToken++;
  }catch(error){if(destroyed||generation!==runGeneration)return;runError=error.message||String(error);}
  finally{if(!destroyed&&generation===runGeneration){setBusy(false);renderResults();if(scroll)container.querySelector('[data-ql-results]')?.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});}}
 }
 function supersedeQuery(){
  runGeneration++;evidenceToken++;
  if(busy||evidenceLoading)client.cancel();
  busy=false;evidenceLoading=false;
 }
 async function showEvidence(mid){
  if(!mid||busy)return;
  if(evidenceOpen===mid){evidenceOpen='';evidenceToken++;renderResults();return;}
  evidenceOpen=mid;evidenceLoading=true;evidenceError='';evidenceRows=null;const token=++evidenceToken;renderResults();
  try{const query=compileEvidenceQuery(resultState||state,mid,metadata.facets),response=await client.query(query.sql,query.params||{});if(destroyed||token!==evidenceToken)return;evidenceRows=response.rows.map(row=>rowObject(row,response.columns));}
  catch(error){if(token===evidenceToken)evidenceError=error.message||String(error);}
  finally{if(!destroyed&&token===evidenceToken){evidenceLoading=false;renderResults();}}
 }
 function closeCompletion(){completion=null;completionIndex=0;const slot=container.querySelector('[data-ql-suggestions]');if(slot){slot.hidden=true;slot.innerHTML='';}const editor=container.querySelector('[data-ql-sql]');editor?.removeAttribute('aria-activedescendant');editor?.setAttribute('aria-expanded','false');}
 function showCompletion(force=false){
  const editor=container.querySelector('[data-ql-sql]'),slot=container.querySelector('[data-ql-suggestions]');if(!editor||!slot||completionDismissed&&!force)return;
  try{completion=suggestSQL(editor.value,editor.selectionStart,metadata.dictionary,metadata.facets);}catch{closeCompletion();return;}
  const list=completion?.options?.slice(0,12)||[];if(!list.length){closeCompletion();return;}
  completion.options=list;completionIndex=Math.min(completionIndex,list.length-1);completionDismissed=false;
  slot.hidden=false;slot.innerHTML=`<div class="ql-suggestion-heading">Passende Bausteine <small>↑ ↓ auswählen · Eingabe einsetzen · Escape schließen</small></div><div role="listbox" id="ql-sql-completions">${list.map((option,index)=>`<button type="button" id="ql-completion-${index}" role="option" aria-selected="${index===completionIndex}" data-ql-action="completion" data-ql-completion="${index}"><code>${h(option.label)}</code><span>${h(option.detail||'')}</span></button>`).join('')}</div>`;
  editor.setAttribute('aria-controls','ql-sql-completions');editor.setAttribute('aria-expanded','true');editor.setAttribute('aria-activedescendant','ql-completion-'+completionIndex);
 }
 function applyCompletion(index){
  const editor=container.querySelector('[data-ql-sql]'),option=completion?.options[index];if(!editor||!option)return;
  editor.setRangeText(option.insertText,completion.from,completion.to,'end');sqlDraft=editor.value;hasManualDraft=true;closeCompletion();save();renderResults();editor.focus();
 }
 function modeChange(next){
  if(mode===next)return;
  mode=next;closeCompletion();
  if(next==='sql'&&!hasManualDraft)sqlDraft=compiled?.displaySQL||'';
  save();render();if(next==='sql')container.querySelector('[data-ql-sql]')?.focus({preventScroll:true});
 }
 function changed(target){
  if(target.matches('[data-ql-global]'))state[target.dataset.qlGlobal]=target.value;
  else if(target.matches('[data-ql-field]')){
   const group=state.groups[Number(target.dataset.qlGroup)];if(!group)return;
   const field=target.dataset.qlField;
   if(field==='exceptionChoice'){const split=target.value.indexOf(':');group.exceptionRole=split<0?'':target.value.slice(0,split);group.exceptionId=split<0?'':target.value.slice(split+1);group.exceptionMode=group.exceptionId?'has':'';}
   else{group[field]=target.value;if(field==='scheme')group.classId='';if(field==='exceptionMode'&&target.value==='reviewed_none'){group.exceptionId='';group.exceptionRole='';}}
  }
  compile();save();
  const rerender=target.matches('select')&&(target.dataset.qlGlobal==='combine'||['scheme','type','exceptionChoice','exceptionMode'].includes(target.dataset.qlField));
  if(rerender){const field=target.dataset.qlField,group=target.dataset.qlGroup,global=target.dataset.qlGlobal;render();container.querySelector(global?`[data-ql-global="${global}"]`:`[data-ql-group="${group}"][data-ql-field="${field}"]`)?.focus({preventScroll:true});}else refreshDraft();
 }
 async function click(event){
  const button=event.target.closest('[data-ql-action]');if(!button||button.disabled||!container.contains(button))return;
  const action=button.dataset.qlAction;
  if(action==='retry'){initialize();return;}
  if(!ready)return;
  if(action==='run'){await run({scroll:true});return;}
  if(action==='cancel'){client.cancel();return;}
  if(action==='mode-builder'||action==='mode-sql'){modeChange(action==='mode-sql'?'sql':'builder');return;}
  if(action==='preset'){
   const preset=getQueryPresets(metadata.facets).find(p=>p.id===button.dataset.qlPreset);if(!preset)return;
   supersedeQuery();
   state=normalizeQueryState(clone(preset.state),metadata.facets);mode='builder';paletteOpen=false;runError='';conceptSearch.clear();save();render();await run();return;
  }
  if(action==='reset'){supersedeQuery();state=createQueryState();mode='builder';sqlDraft='';hasManualDraft=false;paletteOpen=false;result=null;runError='';evidenceOpen='';conceptSearch.clear();closeCompletion();save();render();container.querySelector('[data-ql-action="palette"]')?.focus({preventScroll:true});return;}
  if(action==='palette'){paletteOpen=!paletteOpen;render();if(paletteOpen)container.querySelector('.ql-palette button')?.focus({preventScroll:true});else container.querySelector('[data-ql-action="palette"]')?.focus({preventScroll:true});return;}
  if(action==='add-block'){state.groups.push(createQueryBlock(button.dataset.qlKind));paletteOpen=false;save();render();container.querySelector(`[data-ql-block="${state.groups.length-1}"] select`)?.focus({preventScroll:true});return;}
  if(action==='remove-block'){state.groups.splice(Number(button.dataset.qlIndex),1);conceptSearch.clear();save();render();container.querySelector('[data-ql-action="palette"]')?.focus({preventScroll:true});return;}
  if(action==='concept'){
   const index=Number(button.dataset.qlGroup),role=button.dataset.qlRole,id=button.dataset.qlConcept,group=state.groups[index];
   if(!group||!conceptOpts(role).some(c=>c.id===id))return;
   group[role]=id;conceptSearch.delete(index);save();render();container.querySelector(`[data-ql-group="${index}"][data-ql-field="${role}"]`)?.focus({preventScroll:true});return;
  }
  if(action==='take-builder'){sqlDraft=compiled?.displaySQL||'';hasManualDraft=false;save();render();container.querySelector('[data-ql-sql]')?.focus({preventScroll:true});return;}
  if(action==='copy'){
   const text=mode==='sql'?sqlDraft:compiled?.displaySQL||'';
   try{await navigator.clipboard.writeText(text);notify('SQL-Abfrage kopiert.');}catch{const editor=container.querySelector('[data-ql-sql]');if(editor){editor.focus();editor.select();}else{const preview=container.querySelector('.ql-sql-preview code');if(preview){const range=document.createRange();range.selectNodeContents(preview);const selection=globalThis.getSelection();selection?.removeAllRanges();selection?.addRange(range);}}notify('Bitte die markierte Abfrage mit Strg + C kopieren.');}
   return;
  }
  if(action==='completion'){applyCompletion(Number(button.dataset.qlCompletion));return;}
  if(action==='insert-column'){
   if(mode!=='sql')modeChange('sql');
   const editor=container.querySelector('[data-ql-sql]');editor?.setRangeText(button.dataset.qlInsert,editor.selectionStart,editor.selectionEnd,'end');if(editor){sqlDraft=editor.value;hasManualDraft=true;save();renderResults();editor.focus();}return;
  }
  if(action==='csv'&&result){const blob=new Blob([queryResultsCSV(result)],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='deja-mett-abfrage.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);return;}
  if(action==='evidence'){await showEvidence(button.dataset.qlMeasure);return;}
  if(action==='previous'||action==='next'){resultPage=Math.max(0,resultPage+(action==='next'?1:-1));evidenceOpen='';renderResults();container.querySelector('[data-ql-results]')?.scrollIntoView({block:'start'});}
 }
 function inputEvent(event){
  const target=event.target;
  if(target.matches('[data-ql-concept-search]')){
   const index=Number(target.dataset.qlConceptSearch);conceptSearch.set(index,target.value);const matches=findQueryConcepts(metadata.facets.concepts||[],target.value),slot=container.querySelector(`[data-ql-concepts="${index}"]`);
   slot.innerHTML=matches.map(c=>`<button type="button" data-ql-action="concept" data-ql-group="${index}" data-ql-role="${h(c.role)}" data-ql-concept="${h(c.id)}"><strong>${h(c.label)} <small>${h(ROLE_LABELS[c.role])}</small></strong><span>${h(c.definition||c.scope_note||'')}</span></button>`).join('')+(!matches.length&&target.value.trim().length>1?'<p>Kein passender Begriff. Der Suchtext wird nicht als Filter übernommen.</p>':'');target.setAttribute('aria-expanded',String(matches.length>0));return;
  }
  if(target.matches('[data-ql-sql]')){sqlDraft=target.value;hasManualDraft=true;completionDismissed=false;completionIndex=0;save();showCompletion();renderResults();return;}
  if(target.matches('input[data-ql-field],input[data-ql-global]'))changed(target);
 }
 function keydown(event){
  const editor=event.target.matches('[data-ql-sql]');
  const concept=event.target.closest('.ql-concept-search');
  if(concept){
   const input=concept.querySelector('input'),choices=[...concept.querySelectorAll('[data-ql-action="concept"]')];
   if(event.key==='Escape'){event.preventDefault();event.stopPropagation();concept.querySelector('.ql-concept-options').innerHTML='';input.setAttribute('aria-expanded','false');input.focus();return;}
   if(choices.length&&['ArrowDown','ArrowUp'].includes(event.key)){event.preventDefault();const current=choices.indexOf(event.target);choices[(current+(event.key==='ArrowDown'?1:choices.length-1)+choices.length)%choices.length].focus();return;}
   if(choices.length&&event.target===input&&event.key==='Enter'){event.preventDefault();choices[0].click();return;}
  }
  if((event.ctrlKey||event.metaKey)&&event.key==='Enter'){event.preventDefault();run({scroll:true});return;}
  if(editor&&(event.ctrlKey||event.metaKey)&&event.code==='Space'){event.preventDefault();showCompletion(true);return;}
  if(event.key==='Escape'){
   if(completion){event.preventDefault();event.stopPropagation();completionDismissed=true;closeCompletion();container.querySelector('[data-ql-sql]')?.focus();return;}
   if(paletteOpen){event.preventDefault();event.stopPropagation();paletteOpen=false;render();container.querySelector('[data-ql-action="palette"]')?.focus();return;}
  }
  if(editor&&completion&&['ArrowDown','ArrowUp','Enter','Tab'].includes(event.key)){
   event.preventDefault();
   if(event.key==='Enter'||event.key==='Tab'){applyCompletion(completionIndex);return;}
   completionIndex=(completionIndex+(event.key==='ArrowDown'?1:-1)+completion.options.length)%completion.options.length;
   const slot=container.querySelector('[data-ql-suggestions]');for(const [i,option]of [...slot.querySelectorAll('[role="option"]')].entries())option.setAttribute('aria-selected',String(i===completionIndex));event.target.setAttribute('aria-activedescendant','ql-completion-'+completionIndex);slot.querySelector('[aria-selected="true"]')?.scrollIntoView({block:'nearest'});
  }
 }
 async function initialize(){
  if(initializing)return initializing;
  renderLoading();
  initializing=(async()=>{
   try{
    metadata=await client.initialize();if(destroyed)return;metadata.facets||={};metadata.dictionary||=[];
    const presets=getQueryPresets(metadata.facets);
    let restored=true;
    try{state=normalizeQueryState(preference?.state||presets.find(p=>p.id==='fertilisation-ban')?.state||presets[0]?.state||createQueryState(),metadata.facets);}catch{state=createQueryState();restored=false;}
    mode=preference?.mode==='sql'?'sql':'builder';sqlDraft=typeof preference?.sqlDraft==='string'?preference.sqlDraft:'';hasManualDraft=!!preference?.hasManualDraft;
    ready=true;compile();if(mode==='sql'&&!sqlDraft)sqlDraft=compiled?.displaySQL||'';
    render();if(!restored)notify('Gespeicherte Bausteine passen nicht zum aktuellen Datenstand. Der Bausteinbereich wurde zurückgesetzt; ein eigener SQL-Entwurf bleibt erhalten.');await run();
   }catch(error){if(!destroyed)renderLoading(error.message||String(error));}
   finally{initializing=null;}
  })();
  return initializing;
 }
 container.addEventListener('click',click,{signal:aborter.signal});
 container.addEventListener('input',inputEvent,{signal:aborter.signal});
 container.addEventListener('change',event=>{
  if(event.target.matches('[data-ql-sql-example]')){
   const example=SQL_EXAMPLES.find(value=>value.id===event.target.value);if(!example)return;
   sqlDraft=example.sql;hasManualDraft=true;closeCompletion();save();render();const editor=container.querySelector('[data-ql-sql]');editor?.focus({preventScroll:true});notify(example.description);return;
  }
  if(event.target.matches('select[data-ql-field],select[data-ql-global]'))changed(event.target);
 },{signal:aborter.signal});
 container.addEventListener('keydown',keydown,{signal:aborter.signal});
 container.addEventListener('pointerdown',event=>{if(!event.target.closest('.ql-editor-wrap'))closeCompletion();},{signal:aborter.signal});
 initialize();
 return {destroy(){destroyed=true;save();runGeneration++;evidenceToken++;aborter.abort();client.dispose();},getState(){return {state:clone(state),mode,ready,busy,renderRevision};}};
}

/** Escape first; styling only recognizes SQL tokens, never renders source HTML. */
function highlightSQL(sql){
 const tokens=String(sql).match(/'(?:''|[^'])*'|--[^\n]*|\b(?:SELECT|DISTINCT|FROM|WHERE|AND|OR|NOT|EXISTS|JOIN|ON|AS|WITH|ORDER|BY|GROUP|HAVING|LIMIT|IN|IS|NULL|CASE|WHEN|THEN|ELSE|END|COUNT|MIN|MAX|AVG|SUM|UNION|ALL|LEFT|INNER|ASC|DESC)\b|[\s\S]/gi)||[];
 return tokens.map(token=>token.startsWith("'")?`<span class="ql-sql-string">${h(token)}</span>`:token.startsWith('--')?`<span class="ql-sql-comment">${h(token)}</span>`:token.length>1&&/^[A-Z]+$/i.test(token)?`<span class="ql-sql-keyword">${h(token)}</span>`:h(token)).join('');
}
