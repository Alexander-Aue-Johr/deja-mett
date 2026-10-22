/** Test exact field addresses against the real canonical files, plus disclosure
 * behavior. This is a functional DOM stub, not a visual browser simulation. */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {prepareCatalogue,filterMeasures} from '../web/js/model.js';
import {createDetailIndex,revealDashboardDetail,reviewState,REVIEW_LABELS} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';

const root=new URL('../',import.meta.url);
const raw=JSON.parse(readFileSync(new URL('web/data/catalog.json',root),'utf8'));
const data=prepareCatalogue(raw),index=createDetailIndex(data),files=new Map();
function stored(descriptor){
 if(!files.has(descriptor.file))files.set(descriptor.file,JSON.parse(readFileSync(new URL(descriptor.file,root),'utf8')));
 return valueAtPointer(files.get(descriptor.file),descriptor.pointer);
}

test('Jede indizierte Dashboardangabe adressiert einen tatsächlich gespeicherten JSON-Wert',()=>{
 let fields=0;
 for(const d of index.entries.values()){
  assert.ok(raw.canonicalFiles.includes(d.file),d.file);
  const value=stored(d);assert.notEqual(value,undefined,d.file+'#'+d.pointer);
  if(['requirement','source_context','structured_fact','structured_rule','payment','relation','document'].includes(d.kind))assert.equal(value.id,d.fieldId,d.file+'#'+d.pointer);
  fields++;
 }
 assert.ok(fields>10000,'Auch gemeinsam genutzte Auflagen müssen je Maßnahme adressierbar sein.');
});

test('Fehlende optionale Maßnahmentexte führen zum gespeicherten Maßnahmenobjekt',()=>{
 const measure={id:'without-summary',title:'Titel',code:'X'};
 const fixture={measures:[measure],requirements:[],relations:[],documents:[]};
 const details=createDetailIndex(fixture);
 assert.equal(details.get(measure.id,'summary'),undefined);
 const fallback=details.resolve({measureId:measure.id,fieldId:'summary'});
 assert.equal(fallback.kind,'measure');
 assert.equal(fallback.pointer,'');
 assert.equal(fallback.file,'data/measures/without-summary.json');
 // An explicitly stored empty value still has a valid JSON address.
 measure.summary='';
 assert.equal(createDetailIndex(fixture).get(measure.id,'summary').pointer,'/summary');
});

test('Auflage, Einzelfakt und Prüfstatus führen in dasselbe kanonische Auflagenobjekt',()=>{
 const mid='by-2014-f22-2015',rid='req-34b3acb45b33fb9d';
 const req=index.get(mid,rid),r=stored(req),f=r.structured.facts[0],fd=index.get(mid,f.id);
 assert.equal(stored(fd).id,f.id);assert.equal(fd.pointer,req.pointer+'/structured/facts/0');
 assert.ok(r.context_prefixes.length);assert.ok(req.refs.length>1);
 const reviewed=data.byId.get(mid).requirements.find(x=>x.review&&x.role!=='source_context');
 const review=index.get(mid,'review:'+reviewed.id);
 assert.equal(stored(review).status,reviewed.review.status);assert.equal(review.anchorField,reviewed.id);
});

test('Alle Felder einer gemeinsam belegten PDF-Stelle bleiben auswählbar',()=>{
 const m=data.byId.get('by-2014-f22-2015'),r=m.requirements.find(r=>r.structured?.facts?.length&&r.context_prefixes?.length);
 const d=index.get(m.id,r.id),targets=index.targets({measureId:m.id,annotationIds:d.refs});
 assert.ok(targets.some(t=>t.fieldId===r.id));
 assert.equal(new Set(targets.map(t=>t.fieldId)).size,targets.length);
 for(const t of targets){assert.equal(t.measureId,m.id);assert.ok(t.refs.some(ref=>d.refs.includes(ref)));}
 const fact=r.structured.facts[0],fd=index.get(m.id,fact.id);
 assert.ok(index.targets({measureId:m.id,annotationIds:fd.refs}).some(t=>t.fieldId===fact.id));
});

test('Explizite Beziehungs-ID gewinnt auch bei identischem Text und identischen Belegen',()=>{
 const m={id:'m',title:'Maßnahme',summary:'',code:'X1',requirement_ids:[],payments:[],classifications:[]};
 const relations=['rel-a','rel-b'].map((id,i)=>({id,from:'m',to:'other-'+i,type:'combinable',description:'Dieselbe Tabellenregel',source_refs:['a']}));
 const c=prepareCatalogue({measures:[m],requirements:[],annotations:[{id:'a',doc:'d',page:1,owners:[]}],documents:[{id:'d'}],relations});
 const idx=createDetailIndex(c);
 assert.equal(idx.targets({measureId:'m',annotationIds:['a']}).filter(t=>t.kind==='relation').length,2);
 const chosen=idx.resolve({measureId:'m',fieldId:'rel-b',annotationIds:['a'],label:'Dieselbe Tabellenregel'});
 assert.equal(chosen.pointer,'/1');assert.equal(chosen.fieldId,'rel-b');
});

test('Gemeinsame Beziehungsregeln bleiben als echte kanonische Objekte erreichbar',()=>{
 const contextual=[...index.entries.values()].filter(d=>d.kind==='relation'&&d.relatedContext);
 if(!raw.relation_contexts){assert.equal(contextual.length,0);return;}
 assert.ok(contextual.length>1000);
 for(const descriptor of contextual){
  const edge=stored(descriptor),context=stored(descriptor.relatedContext);
  assert.equal(context.id,edge.context_ref);
  assert.equal(context.values.description,descriptor.claim);
  assert.deepEqual(context.values.source_refs,descriptor.refs);
 }
});

test('Quellenkontext bleibt eine eigene unnummerierte Kategorie in der Rücknavigation',()=>{
 const d=[...index.entries.values()].find(d=>d.kind==='source_context');assert.ok(d);
 assert.match(d.label,/^Quellenkontext: /);assert.equal(stored(d).role,'source_context');
 assert.equal(reviewState(stored(d)),'reviewed_context');
 assert.ok(index.targets({measureId:d.measureId,annotationIds:d.refs}).some(x=>x.fieldId===d.fieldId&&x.kind==='source_context'));
});

test('Prüfstatusfilter unterscheidet geprüfte Mehrdeutigkeit und offene Einzelprüfung',()=>{
 const uncertain=filterMeasures(data.measures,{reviewStatus:'reviewed_ambiguous'});
 assert.ok(uncertain.length);assert.ok(uncertain.every(m=>m.requirements.some(r=>reviewState(r)==='reviewed_ambiguous')));
 assert.equal(reviewState({structured:{facts:[{}]}}),'unreviewed');
 assert.notEqual(REVIEW_LABELS.unreviewed,REVIEW_LABELS.reviewed_ambiguous);
});

function node(tag='DIV',field='',parent=null){
 const classes=new Set(),attrs=new Map();
 return {tagName:tag,dataset:{detailAnchor:field},parentElement:parent,open:false,offsetWidth:1,
  classList:{add:k=>classes.add(k),remove:k=>classes.delete(k),contains:k=>classes.has(k)},
  scrollIntoView(opts){this.scrolled=opts;},focus(opts){this.focused=opts;},
  hasAttribute:k=>attrs.has(k),setAttribute:(k,v)=>attrs.set(k,v),getAttribute:k=>attrs.get(k)};
}
function dashboard(field='fact-1'){
 const root=node(),general=node('DETAILS','',root),requirement=node('DIV','req-1',general),structured=node('DETAILS','',requirement),fact=node('DIV',field,structured);
 root.querySelectorAll=()=>[requirement,fact];root.querySelector=()=>null;
 return {root,general,requirement,structured,fact};
}
function stopTimer(target){clearTimeout(target?._detailHighlightTimer);}

test('Rücksprung öffnet alle verschachtelten Auflagenbereiche und fokussiert den Einzelfakt',()=>{
 const d=dashboard();
 const found=revealDashboardDetail(d.root,{fieldId:'fact-1',requirementId:'req-1'});stopTimer(found);
 assert.equal(found,d.fact);assert.equal(d.general.open,true);assert.equal(d.structured.open,true);
 assert.deepEqual(d.fact.scrolled,{block:'center',behavior:'smooth'});
 assert.deepEqual(d.fact.focused,{preventScroll:true});assert.equal(d.fact.getAttribute('tabindex'),'-1');assert.ok(d.fact.classList.contains('detail-highlight'));
});

test('Reduzierte Bewegung und Sonderzeichen in Feld-IDs ändern nicht das genaue Ziel',()=>{
 const fid='classification-a/b["~"]',d=dashboard(fid);
 const found=revealDashboardDetail(d.root,{fieldId:fid},{reducedMotion:true});stopTimer(found);
 assert.equal(found,d.fact);assert.equal(d.fact.scrolled.behavior,'auto');
});

test('Prüfstatus und fehlender Unteranker fallen kontrolliert auf ihre eigene Auflage zurück',()=>{
 const d=dashboard();
 let found=revealDashboardDetail(d.root,{fieldId:'review:req-1',anchorField:'req-1'});stopTimer(found);assert.equal(found,d.requirement);
 found=revealDashboardDetail(d.root,{fieldId:'nicht-gerendert',requirementId:'req-1'});stopTimer(found);assert.equal(found,d.requirement);
 assert.equal(revealDashboardDetail(d.root,{fieldId:'unbekannt'}),null);
});
