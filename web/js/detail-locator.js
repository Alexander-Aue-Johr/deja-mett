/** Stable, bidirectional addresses for dashboard fields and canonical JSON. */
import {requirementStructuredView} from './semantics.js';
import {requirementScope,activateRequirementTab} from './requirement-scope.js';
import {CLASSIFICATION_SCHEMES} from './classification-model.js';
import {compareClassificationEvidence} from './classification-labels.js';

const unique=xs=>[...new Set((xs||[]).filter(Boolean))];
const key=(measureId,fieldId)=>`${measureId}\u0000${fieldId}`;
export const REVIEW_LABELS={
 unreviewed:'Detailprüfung offen',
 reviewed_structured:'Geprüft · Fakten zugeordnet',
 reviewed_no_fact:'Geprüft · keine eigenständigen Fakten',
 reviewed_ambiguous:'Geprüft · Zuordnung unsicher',
 reviewed_context:'Geprüft · Quellenkontext',
};
export function reviewState(requirement){return requirement.review?.status||'unreviewed';}

export function createDetailIndex(catalogue){
 const entries=new Map(),bySource=new Map(),byMeasure=new Map(),factAliases=new Map();
 const reqIndex=new Map(catalogue.requirements.map((r,i)=>[r.id,i]));
 const relIndex=new Map(catalogue.relations.map((r,i)=>[r.id,i]));
 const relationContextIndex=new Map((catalogue.relation_contexts?.contexts||[]).map((context,i)=>[context.id,i]));
 const add=(measureId,fieldId,entry)=>{
  const id=key(measureId,fieldId);if(entries.has(id))return entries.get(id);
  const value={measureId,fieldId,...entry,refs:unique(entry.refs)};
  entries.set(id,value);if(!byMeasure.has(measureId))byMeasure.set(measureId,[]);byMeasure.get(measureId).push(value);
  for(const ref of value.refs){const k=key(measureId,ref);if(!bySource.has(k))bySource.set(k,[]);bySource.get(k).push(value);}
  return value;
 };
 for(const m of catalogue.measures){
  const file=`data/measures/${m.id}.json`;
  add(m.id,'measure',{file,pointer:'',kind:'measure',label:m.title,refs:m.title_source_refs,section:'main'});
  for(const field of ['title','code','summary']){
   if(!Object.hasOwn(m,field))continue;
   add(m.id,field,{file,pointer:`/${field}`,kind:field,label:({title:'Titel',code:'Code',summary:'Beschreibung'}[field])+': '+(m[field]||'ohne Angabe'),claim:m[field],refs:m[field+'_source_refs'],section:'main'});
  }
  (m.payments||[]).forEach((p,i)=>add(m.id,p.id,{file,pointer:`/payments/${i}`,kind:'payment',label:'Förderprämie: '+(p.label||'Variante'),claim:p.label,refs:p.source_refs,section:'premiums'}));
  for(const r of m.requirements||[]){
   const pointer='/'+reqIndex.get(r.id),reqFile='data/requirements.json',view=requirementStructuredView(r),context=r.role==='source_context';
   const assignment=requirementScope(m,r);
   const addRequirement=(fieldId,entry)=>add(m.id,fieldId,{section:'requirements',requirementId:r.id,requirementTab:assignment.scope,...entry});
   if(assignment.index!=null)addRequirement('scope:'+r.id,{file:'data/requirement_applicability.json',pointer:`/assignments/${assignment.index}`,kind:'requirement_scope',label:'Geltungsbereich: '+(assignment.group?.label||assignment.label||assignment.scope),refs:assignment.source_refs||r.source_refs});
   addRequirement(r.id,{file:reqFile,pointer,kind:context?'source_context':'requirement',label:(context?'Quellenkontext: ':'Auflage: ')+r.text,claim:r.text,refs:r.source_refs,section:'requirements'});
   for(const old of m.requirementHistory?.get(r.id)||[]){
    addRequirement('history:'+old.id,{file:reqFile,pointer:'/'+reqIndex.get(old.id),kind:'requirement_history',label:'Abgelöster Datensatz: '+old.id,refs:[],anchorField:r.id,historyRequirementId:old.id});
   }
   if(r.review)addRequirement('review:'+r.id,{file:reqFile,pointer:pointer+'/review',kind:'review',label:'Prüfstatus: '+(REVIEW_LABELS[reviewState(r)]||reviewState(r)),refs:[],section:'requirements',anchorField:r.id});
   (r.structured?.facts||[]).forEach((f,i)=>addRequirement(f.id,{file:reqFile,pointer:pointer+`/structured/facts/${i}`,kind:'structured_fact',label:view.facts[i].label,claim:view.facts[i].label,refs:view.facts[i].source_refs?.length?view.facts[i].source_refs:r.source_refs,section:'requirements',requirementId:r.id}));
   (r.structured?.fact_history||[]).forEach((record,i)=>{
    const oldId=record.original_fact?.id,target=entries.get(key(m.id,record.replacement_fact_id));
    if(!oldId||!target)return;
    factAliases.set(key(m.id,oldId),{...target,redirectedFrom:oldId,replacementIds:[target.fieldId]});
    addRequirement('fact-history:'+oldId,{file:reqFile,pointer:pointer+`/structured/fact_history/${i}`,kind:'fact_history',label:'Zusammengeführter Fakt: '+oldId,refs:[],anchorField:target.fieldId});
   });
   (r.structured?.rules||[]).forEach((rule,i)=>addRequirement(rule.id,{file:reqFile,pointer:pointer+`/structured/rules/${i}`,kind:'structured_rule',label:view.rules[i].label,refs:view.rules[i].source_refs?.length?view.rules[i].source_refs:r.source_refs,section:'requirements',requirementId:r.id}));
   (r.constraints||[]).forEach((c,i)=>{if(!c.fact_id)addRequirement(`constraint:${r.id}:${i}`,{file:reqFile,pointer:pointer+`/constraints/${i}`,kind:'constraint',label:c.context||c.subject,refs:c.source_refs||r.source_refs,section:'requirements',requirementId:r.id,anchorField:r.id});});
  }
  (catalogue.classification_context_index?[]:m.classifications||[]).forEach((c,i)=>{
   add(m.id,`classification-${c.scheme}`,{file,pointer:`/classifications/${i}`,kind:'classification',label:(CLASSIFICATION_SCHEMES.find(s=>s.id===c.scheme)?.label||c.scheme)+' · Zuordnung und Begründung',claim:c.rationale,refs:c.source_refs,section:'classifications'});
   (c.class_ids||[]).forEach((code,j)=>add(m.id,'classification-'+code,{file,pointer:`/classifications/${i}/class_ids/${j}`,kind:'classification',label:code,claim:code+' · '+c.rationale,refs:c.evidence_by_class?.find(e=>e.class_id===code)?.source_refs||c.source_refs,section:'classifications'}));
  });
  for(const evidence of [...(m._classificationEvidence||[])].sort(compareClassificationEvidence)){
   add(m.id,evidence.fieldId,{file:'data/classification_assertions.json',pointer:`/assertions/${evidence.assertion_index}`,
    kind:'classification_assertion',label:[evidence.code,evidence.claim].filter(Boolean).join(' · '),claim:evidence.claim,
    refs:evidence.source_refs,section:'classifications',classificationScheme:evidence.scheme,classificationId:evidence.class_id,
    ...(evidence.context?{context:evidence.context,contextText:evidence.contextText}: {})});
   const contextField=evidence._assertion?.context?'context':evidence._assertion?.animal_context?'animal_context':null;
   if(evidence.context)for(const field of ['class_id',...(evidence._assertion?.taxonomy_version?['taxonomy_version']:[]),...(contextField?[contextField]:[])]){
    add(m.id,evidence.fieldId+':'+field,{file:'data/classification_assertions.json',pointer:`/assertions/${evidence.assertion_index}/${field}`,
     kind:'classification_assertion',label:evidence.claim,claim:evidence.claim,refs:evidence.source_refs,section:'classifications',
     anchorField:evidence.fieldId,classificationScheme:evidence.scheme,classificationId:evidence.class_id});
   }
   // Old class-only links resolve to one current assertion, preserving its exact
   // PDF references and canonical JSON pointer after the clean migration.
   if(catalogue.classification_context_index&&evidence.class_id){
    const descriptor=entries.get(key(m.id,evidence.fieldId));
    const alias=key(m.id,'classification-'+evidence.class_id),existing=factAliases.get(alias);
    if(!existing)factAliases.set(alias,descriptor);
   }
  }
  if(catalogue.classification_review)add(m.id,'classification-review:'+m.id,{file:'data/classification_review.json',pointer:'',
   kind:'classification_review',label:'Aktueller Prüfstand der Klassifikationen',refs:[],section:'classifications'});
  (catalogue.classification_review?.open_contexts||[]).forEach((issue,i)=>{
   if(issue.measure_ids?.includes(m.id)||!issue.measure_ids?.length&&issue.requirement_ids?.some(id=>(m.requirements||[]).some(requirement=>requirement.id===id)))add(m.id,'classification-review-open:'+issue.id,{file:'data/classification_review.json',pointer:`/open_contexts/${i}`,
    kind:'classification_review',label:'Offene Klassifikationsfrage: '+issue.reason,claim:issue.reason,refs:issue.source_refs,section:'classifications'});
  });
  (catalogue.animal_review?.measure_contexts||[]).forEach((group,i)=>{
   if(group.measure_ids?.includes(m.id))add(m.id,'animal-review:'+m.id,{file:'data/animal_review.json',pointer:`/measure_contexts/${i}`,
    kind:'animal_review',label:'Prüfstand des Tierkontexts',refs:[],section:'classifications'});
  });
  (catalogue.animal_review?.open_contexts||[]).forEach((issue,i)=>{
   if(issue.measure_ids?.includes(m.id))add(m.id,'animal-review-open:'+issue.id,{file:'data/animal_review.json',pointer:`/open_contexts/${i}`,
    kind:'animal_review',label:'Offene Tierfrage: '+issue.reason,claim:issue.reason,refs:issue.source_refs,section:'classifications'});
  });
  for(const r of catalogue.related?.get(m.id)||[]){
   const contextIndex=relationContextIndex.get(r.context_ref);
   const relatedContext=contextIndex==null?null:{file:'data/relation_contexts.json',pointer:`/contexts/${contextIndex}`,kind:'relation_context',fieldId:'context:'+r.context_ref,measureId:m.id,label:'Gemeinsame Regel: '+r.description,refs:r.source_refs};
   add(m.id,r.id,{file:'data/relations.json',pointer:'/'+relIndex.get(r.id),kind:'relation',label:r.description,claim:r.description,refs:r.source_refs,relatedContext,section:['same_measure','successor'].includes(r.type)?'history':['extends','modifies'].includes(r.type)?'extensions':'combinations'});
  }
  (m.animal_types||[]).forEach((animal,i)=>add(m.id,'animal-'+animal,{file,pointer:`/animal_types/${i}`,kind:'animal',label:'Tierbezug: '+animal,refs:m.animal_source_refs?.[animal]||[],section:'main'}));
 }
 catalogue.documents.forEach((d,i)=>add('',d.id,{file:'data/documents.json',pointer:'/'+i,kind:'document',label:d.title,refs:[]}));
 (catalogue.source_supplements?.sources||[]).forEach((source,i)=>add('','source-supplement:'+source.document_id,{
  file:'data/source_supplements.json',pointer:'/sources/'+i,kind:'source_supplement',
  label:'Quellenergänzungen und vorgemerkte Maßnahmen',refs:[]}));
 if(catalogue.animal_review)add('','animal-review',{file:'data/animal_review.json',pointer:'',kind:'animal_review',label:'Gesamter Tier-Prüfstand',refs:[]});
 if(catalogue.classification_review)add('','classification-review',{file:'data/classification_review.json',pointer:'',kind:'classification_review',label:'Aktueller Klassifikations-Prüfstand',refs:[]});
 const targets=({measureId,annotationIds=[]})=>{
  const matches=new Map();for(const ref of annotationIds)for(const e of bySource.get(key(measureId,ref))||[])if(e.kind!=='measure')matches.set(e.fieldId,e);
  const order={structured_fact:0,structured_rule:1,requirement:2,payment:3,code:4,title:5,summary:6,classification:7,classification_assertion:7,relation:8};
  return [...matches.values()].sort((a,b)=>(order[a.kind]??9)-(order[b.kind]??9)||a.label.localeCompare(b.label,'de'));
 };
 function resolve({measureId,fieldId,annotationIds,refs,kind,label,documentId}={}){
  if(fieldId&&entries.has(key(measureId,fieldId)))return entries.get(key(measureId,fieldId));
  if(fieldId&&factAliases.has(key(measureId,fieldId)))return factAliases.get(key(measureId,fieldId));
  const replacements=catalogue.byId?.get(measureId)?.retiredRequirementTargets?.get(fieldId);
  if(replacements?.length){
   const target=entries.get(key(measureId,replacements[0]));
   if(target)return {...target,redirectedFrom:fieldId,replacementIds:replacements.slice()};
  }
  const sourceIds=unique(annotationIds||refs);
  const candidates=targets({measureId,annotationIds:sourceIds});
  if(label){const exact=candidates.find(e=>e.claim===label||e.label===label);if(exact)return exact;}
  if(kind){const exact=candidates.find(e=>e.kind===kind);if(exact)return exact;}
  if(candidates.length)return candidates[0];
  if(measureId&&entries.has(key(measureId,'measure')))return entries.get(key(measureId,'measure'));
  const docId=documentId||catalogue.annotationById?.get(sourceIds[0])?.doc;
  const di=catalogue.documents.findIndex(d=>d.id===docId);
  if(di>=0)return {file:'data/documents.json',pointer:'/'+di,fieldId:docId,kind:'document',label:catalogue.documents[di].title,refs:sourceIds};
  return null;
 }
 return {entries,byMeasure,targets,resolve,get:(mid,fid)=>entries.get(key(mid,fid))||factAliases.get(key(mid,fid))};
}

/** Opens every disclosure ancestor, scrolls in the real dashboard, then pulses. */
export function revealDashboardDetail(root,descriptor,{reducedMotion=false}={}){
 if(!root||!descriptor)return null;
 const field=descriptor.anchorField||descriptor.fieldId;
 const nodes=[...root.querySelectorAll('[data-detail-anchor]')];
 let target=nodes.find(n=>n.dataset.detailAnchor===field);
 if(!target&&descriptor.requirementId)target=nodes.find(n=>n.dataset.detailAnchor===descriptor.requirementId);
 if(!target&&descriptor.section)target=root.querySelector('#'+descriptor.section);
 if(!target)return null;
 for(let parent=target.parentElement;parent&&parent!==root;parent=parent.parentElement){
  if(parent.dataset?.requirementPanel)activateRequirementTab(root,parent.dataset.requirementPanel);
  if(parent.tagName==='DETAILS')parent.open=true;
 }
 target.scrollIntoView({block:'center',behavior:reducedMotion?'auto':'smooth'});
 target.classList.remove('detail-highlight');void target.offsetWidth;target.classList.add('detail-highlight');
 clearTimeout(target._detailHighlightTimer);target._detailHighlightTimer=setTimeout(()=>target.classList.remove('detail-highlight'),2400);
 if(!target.hasAttribute('tabindex'))target.setAttribute('tabindex','-1');target.focus?.({preventScroll:true});
 return target;
}
