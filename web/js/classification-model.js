/** Classifications describe a topic/category; an evidence bundle preserves its meaning.
 * Original facts remain canonical. No modality, number or date is copied into a
 * second editable record, and facets never join unrelated requirements.
 */
export const CLASSIFICATION_SCHEMES = Object.freeze([
  {id:'capri',label:'CAPRI – Modellkategorien',shortLabel:'CAPRI'},
  {id:'jrc',label:'JRC – Landwirtschaftliche Praktiken',shortLabel:'JRC'},
  {id:'jrc_csp',label:'JRC-CSP – Flächen- und Tierkategorien',shortLabel:'JRC-CSP'},
]);
export const CLASSIFICATION_FACET_LABELS = Object.freeze({
  modality:'Bedeutung der Aussage',action:'Konkrete Tätigkeit',method:'Verfahren',
  species:'Tierart',object:'Gegenstand / Fläche',temporal:'Zeitraum / Termin',
  quantity:'Menge / Grenzwert',frequency:'Häufigkeit',exception:'Ausnahme',logic:'Regelzusammenhang',
  material:'Düngemittel',practice:'Konkrete Unterkategorie',
});
const FACET_LABELS=CLASSIFICATION_FACET_LABELS;
const MODALITIES = Object.freeze({
  obligation:'Verpflichtung',prohibition:'Verbot',permission:'Erlaubnis',condition:'Voraussetzung',
  consequence:'Folge',definition:'Beschriebener Bezug',exception:'Ausnahme',
  timing_requirement:'Verbindliche Zeitvorgabe',quantity_requirement:'Verbindliche Mengen- oder Häufigkeitsvorgabe',
  rule_context:'Aussage im Regelzusammenhang',
});
const RECURRENCES = {annual:'Jährlich',yearly:'Jährlich',monthly:'Monatlich',daily:'Täglich',once:'Einmalig'};
const TEMPORAL_CONCEPTS = {
  commitment_period:'im Verpflichtungszeitraum',commitment_year:'je Verpflichtungsjahr',calendar_year:'im Kalenderjahr',following_year:'im Folgejahr',
  operation_year:'im Bewirtschaftungsjahr',sowing:'Aussaat',agreed_mowing_date:'vereinbarter Schnittzeitpunkt',
  preceding_action:'vorherige Tätigkeit',following_action:'folgende Tätigkeit',event_relative:'bezogen auf den Vorgang',
  application:'Antragstellung',approval:'Bewilligung',payment:'Zahlung',annual_fish_harvest:'jährliches Abfischen',
  fish_stocking:'Fischbesatz',fertilizer_application:'Düngemittelausbringung',annual_average:'Jahresdurchschnitt',
};
const list=value=>value==null?[]:Array.isArray(value)?value:[value];
const text=value=>value==null?'':typeof value==='object'?String(value.label||value.name||value.id||''):String(value);
const unique=values=>[...new Set(values.filter(Boolean))];
const knownSchemes=new Set(CLASSIFICATION_SCHEMES.map(s=>s.id));
const own=(object,key)=>Object.prototype.hasOwnProperty.call(object||{},key);

export function normalizeClassificationFacets(input) {
  const result={};
  if(!input||typeof input!=='object'||Array.isArray(input))return result;
  for(const {id} of CLASSIFICATION_SCHEMES){
    const raw=own(input,id)?input[id]:null;
    if(!raw||typeof raw!=='object'||Array.isArray(raw))continue;
    const values={};
    for(const key of Object.keys(FACET_LABELS)){
      if(!own(raw,key))continue;
      const items=unique(list(raw[key]).filter(value=>typeof value==='string'&&value.trim()&&value.length<=4096).map(value=>value.trim())).slice(0,128);
      if(items.length)values[key]=items;
    }
    if(Object.keys(values).length)result[id]=values;
  }
  return result;
}

/** Only JRC has the reviewed tier edges used here. CAPRI aggregates and CSP
 * groups are not silently interpreted as hierarchical classification parents. */
export function normalizeClassificationHierarchy(input) {
  return {jrc:input&&typeof input==='object'&&own(input,'jrc')&&input.jrc==='direct'?'direct':'descendants'};
}

export function createClassificationEngine({norm,factText,displayDate,filterMeasures,labels={}}) {
  const cache=new WeakMap();
  const catalogueContexts=new WeakMap();
  const termValue=(kind,label)=>kind+':'+norm(label);
  const sortValues=values=>values.sort((a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  const classCode=id=>String(id||'').split(':').at(-1);
  const matchesExact=(record,selected)=>record.class_id===selected||record.code===selected;

  function contextFor(measure){return catalogueContexts.get(measure)||{definitions:new Map(),policy:null,parents:new Map()};}
  function canonicalClass(context,scheme,id){
    return context.definitions.get(scheme+'\0'+id)?.id||[...context.definitions.values()].find(d=>d.scheme===scheme&&d.code===id)?.id||id;
  }
  function isDescendant(context,id,parent){
    const seen=new Set();let current=id;
    while(context.parents.has(current)&&!seen.has(current)){
      seen.add(current);current=context.parents.get(current);
      if(current===parent)return true;
    }
    return false;
  }
  function matchesCode(record,selected,measure,state={}){
    if(matchesExact(record,selected))return true;
    if(record.scheme!=='jrc'||normalizeClassificationHierarchy(state.classHierarchy).jrc==='direct')return false;
    const context=contextFor(measure),parent=canonicalClass(context,'jrc',selected);
    return isDescendant(context,record.class_id,parent);
  }

  function factApplies(fact,measure) {
    const full=String(measure.code||''),codes=unique(full.match(/[A-Za-z]*\d+[A-Za-z]?/g)||[full]);
    const scope=fact?.applies_to||{};
    const include=scope.measure_ids,exclude=scope.excluded_measure_ids;
    if(include?.length&&!include.includes(measure.id)||exclude?.includes(measure.id))return false;
    const yes=scope.measure_codes,no=scope.excluded_measure_codes;
    return (!yes?.length||yes.includes(full)||codes.some(code=>yes.includes(code)))&&
      (!no?.length||!(no.includes(full)||(codes.length&&codes.every(code=>no.includes(code)))));
  }

  function effectiveModality(fact,contexts) {
    if(!fact)return '';
    if(contexts.length){
      if(contexts.some(c=>c.negated))return 'rule_context';
      if(contexts.every(c=>c.branch==='condition'))return 'condition';
      if(contexts.every(c=>c.branch==='exception'))return 'exception';
      if(contexts.some(c=>['condition','exception'].includes(c.branch)))return 'rule_context';
    }
    if(fact.modality==='obligation'){
      if(['date','duration'].includes(fact.kind))return 'timing_requirement';
      if(['quantity','frequency'].includes(fact.kind))return 'quantity_requirement';
    }
    return fact.modality||'';
  }

  function factSummary(fact,lookup) {
    // The subject, comparison and relevant temporal context remain visible.
    // Unrelated actor/legal boilerplate is still available in the detail/JSON.
    const subject=fact.subject?.normalized?.display_label?{...fact.subject,label:fact.subject.normalized.display_label}:fact.subject;
    return factText({...fact,subject,scope:{},legal_basis:undefined,legalBasis:undefined},{includeModality:false,lookup});
  }

  function makeRecord(assertion,index,requirement,facts,definitions,roleLabels,animalAliases) {
    const main=facts[0]||null,lookup=new Map((requirement?.structured?.facts||facts).map(f=>[f.id,f]));
    const values=new Map(),origins=new Map(),contexts=assertion.rule_context||[];
    function add(key,value,label=value,origin=null){
      if(!FACET_LABELS[key]||!value||!label)return;
      if(!values.has(key))values.set(key,new Map());
      const entries=values.get(key);
      if(!entries.has(String(value)))entries.set(String(value),{value:String(value),label:String(label)});
      if(origin){const oid=key+'\0'+String(value);if(!origins.has(oid))origins.set(oid,[]);origins.get(oid).push(origin);}
    }
    const term=(key,label,origin=null)=>{if(label)add(key,termValue(key,label),label,origin);};
    const modality=effectiveModality(main,contexts);
    if(modality)add('modality',modality,MODALITIES[modality]||modality);
    for(const key of ['action','method','species','object','exception']){
      for(const item of list(assertion.facet_terms?.[key]))if(item&&typeof item==='object')add(key,item.id,item.label||item.id);
    }
    const model=main?.subject?.normalized||{};
    for(const [key,group]of [['action','actions'],['object','objects']]){
      if(!values.has(key)&&model[key])add(key,key+':'+model[key],roleLabels[group]?.get(model[key])||model[key]);
    }
    // Procedure terms are explicitly reviewed in the assertion. Legacy method
    // strings also contain document/appendix references, which are not methods.
    if(!values.has('species'))for(const fact of facts){
      const animals=[...list(fact.animal_types),...list(fact.animal_labels),...list(fact.animals).flatMap(a=>typeof a==='object'?[a.id||a.label]:[a])];
      for(const animal of animals){const canonical=animalAliases.get(norm(animal))||{id:animal,label:labels.animals?.[animal]||animal};add('species','species:'+canonical.id,canonical.label);}
    }
    for(const fact of facts){
      if(['date','duration'].includes(fact.kind))term('temporal',factSummary(fact,lookup),fact);
      else if(fact.kind==='quantity')term('quantity',factSummary(fact,lookup),fact);
      else if(fact.kind==='frequency')term('frequency',factSummary(fact,lookup),fact);
      const temporal=fact.temporal||{};
      if(RECURRENCES[temporal.recurrence])term('frequency',RECURRENCES[temporal.recurrence]);
      else if(temporal.recurrence==='event_relative')term('temporal','Vorgangsbezogen');
      if(temporal.anchor)term('temporal',TEMPORAL_CONCEPTS[temporal.anchor]||text(temporal.anchor));
      if(!['date','duration'].includes(fact.kind)){
        if(temporal.start||temporal.end)term('temporal',[temporal.start?'ab '+displayDate(temporal.start):'',temporal.end?'bis '+displayDate(temporal.end):''].filter(Boolean).join(' · '));
        if(temporal.within?.value!=null)term('temporal','innerhalb von '+temporal.within.value+' '+(labels.units?.[temporal.within.unit]||temporal.within.unit||''));
      }
      for(const exception of fact.subject?.normalized?.exceptions||[])if(exception.action)add('exception','exception:'+exception.action,roleLabels.actions?.get(exception.action)||exception.action);
      if(fact.modality==='exception')term('exception',factSummary(fact,lookup));
    }
    // V10 compound subjects share one action/modality. Older atomic fertiliser
    // clauses can be joined only by explicit facet_fact_ids in their reviewed
    // assertion. We never collect exceptions from an entire requirement or
    // from another measure. Quantity/date companions cannot become materials.
    const fertiliserBan=fact=>fact&&
      (fact.modality==='prohibition'||fact.operator==='prohibited')&&
      (fact.subject?.normalized?.topic==='fertilisation'||(fact.subject?.items||[]).some(item=>item.normalized?.topic==='fertilisation'));
    const exceptionFacts=main?(fertiliserBan(main)?facts.filter(fact=>fact===main||fertiliserBan(fact)):[main]):[];
    for(const fact of exceptionFacts){
      const members=fact.subject?.items||[];
      const materialItems=members.length?members:(exceptionFacts.length>1&&fertiliserBan(fact)?[fact.subject]:[]);
      for(const item of materialItems){
        if(!item?.id||!item.label)continue;
        add('material','material:'+item.id,item.label,{reviewed:true,kind:'subject_item'});
        const roles=item.normalized||{};
        for(const [key,group]of [['action','actions'],['object','objects']])if(roles[key])add(key,key+':'+roles[key],roleLabels[group]?.get(roles[key])||roles[key]);
      }
      if(fact.exception_status==='documented')for(const item of fact.exceptions||[]){
        if(!item?.id||!item.label)continue;
        const qualifier=typeof item.qualifier==='string'?item.qualifier.trim():'';
        const label=[item.label,qualifier].filter(Boolean).join(' ');
        add('exception','exception:documented:'+item.id,label,{reviewed:true,conditional:item.conditional===true,kind:'documented_exception'});
      }
    }
    if(exceptionFacts.length&&exceptionFacts.every(fact=>fact.exception_status==='reviewed_none'&&!(fact.exceptions||[]).length)){
      add('exception','exception:reviewed_none','Keine dokumentierten Ausnahmen',{reviewed:true,kind:'reviewed_none'});
    }
    for(const context of contexts){
      if(context.branch==='condition')add('logic','condition','Bedingung einer Regel');
      if(context.branch==='then')add('logic','consequent','Folge einer Bedingung');
      if(context.branch==='exception')add('logic','exception','Ausnahme einer Regel');
      if(context.branch==='body')add('logic','rule_body','Teil einer Regel');
      if(context.alternative)add('logic','alternative','ODER-Alternative');
      if(context.negated)add('logic','negated','Negation im Regelzusammenhang');
    }
    const def=definitions.get(assertion.scheme+'\0'+assertion.class_id);
    add('practice',assertion.class_id,(def?.code||classCode(assertion.class_id))+' · '+(def?.label||assertion.class_id));
    const claim=main?((MODALITIES[modality]||'Aussage')+': '+factText(main,{includeModality:false,lookup})):
      assertion.rationale||def?.label||assertion.class_id;
    return {
      id:assertion.id,fieldId:'classification-assertion:'+assertion.id,scheme:assertion.scheme,class_id:assertion.class_id,
      code:def?.code||classCode(assertion.class_id),label:def?.label||assertion.class_id,
      relation:assertion.relation,status:assertion.status||'proposed',requirement_id:assertion.requirement_id,
      fact_id:assertion.fact_id,source_refs:unique(assertion.source_refs||[]),claim,
      assertion_index:index,_values:values,_origins:origins,_assertion:assertion,
      facets:Object.keys(FACET_LABELS).filter(key=>key!=='practice'&&values.has(key)).map(key=>({key,label:FACET_LABELS[key],values:sortValues([...values.get(key).values()])})),
    };
  }

  function prepare(data,measures) {
    const definitions=new Map();
    for(const {id}of CLASSIFICATION_SCHEMES)for(const def of data.vocabularies?.[id]||[])definitions.set(id+'\0'+def.id,{...def,scheme:id});
    const policy=data.classification_filter_policy||null,parents=new Map();
    for(const node of policy?.hierarchy?.jrc?.nodes||[]){
      if(typeof node.id!=='string'||!node.id.startsWith('jrc:'))continue;
      if(node.parent&&typeof node.parent==='string')parents.set(node.id,node.parent);
    }
    for(const node of data.taxonomies?.schemes?.jrc?.nodes||[]){
      if(node.parent_id)parents.set(node.id,node.parent_id);
    }
    const context={definitions,policy,parents};
    const roleLabels={};
    for(const group of ['actions','objects'])roleLabels[group]=new Map((data.vocabularies?.subject_model?.[group]||[]).map(v=>[v.id,v.label]));
    const animalAliases=new Map();
    for(const animal of data.vocabularies?.filter_vocabulary?.animals||[])for(const alias of [animal.id,animal.label,...(animal.aliases||[])])animalAliases.set(norm(alias),animal);
    const requirements=new Map((data.requirements||[]).filter(r=>r.lifecycle?.status!=='superseded').map(r=>[r.id,r]));
    const byMeasure=new Map(measures.map(m=>[m.id,m]));
    for(const measure of measures){
      const records=[];
      for(const assignment of measure.classifications||[])for(const id of assignment.class_ids||[]){
        const def=definitions.get(assignment.scheme+'\0'+id);
        const code=def?.code||classCode(id),label=def?.label||id;
        records.push({scheme:assignment.scheme,class_id:id,code,label,
          relation:'main_assignment',status:assignment.status,_values:new Map([['practice',new Map([[id,{value:id,label:code+' · '+label}]])]])});
      }
      cache.set(measure,records);catalogueContexts.set(measure,context);measure._classificationEvidence=[];
    }
    const assertions=Array.isArray(data.classification_assertions)?data.classification_assertions:data.classification_assertions?.assertions||[];
    assertions.forEach((assertion,index)=>{
      if(!knownSchemes.has(assertion.scheme)||!assertion.class_id)return;
      const requirement=assertion.requirement_id?requirements.get(assertion.requirement_id):null;
      if(assertion.requirement_id&&!requirement)return;
      const factsById=new Map((requirement?.structured?.facts||[]).map(f=>[f.id,f]));
      const factIds=unique([assertion.fact_id,...(assertion.facet_fact_ids||[])]);
      if(factIds.some(id=>!factsById.has(id)))return;
      const facts=factIds.map(id=>factsById.get(id));
      const record=makeRecord(assertion,index,requirement,facts,definitions,roleLabels,animalAliases);
      for(const id of unique(assertion.measure_ids||[])){
        const measure=byMeasure.get(id);if(!measure)continue;
        if(requirement&&!(measure.requirements||[]).some(r=>r.id===requirement.id))continue;
        if(facts.some(f=>!factApplies(f,measure)))continue;
        cache.get(measure).push(record);measure._classificationEvidence.push(record);
      }
    });
  }

  function recordsFor(measure) {
    if(cache.has(measure))return cache.get(measure);
    // Legacy callers can still query a measure without preparing a catalogue.
    return (measure.classifications||[]).flatMap(a=>(a.class_ids||[]).map(id=>({scheme:a.scheme,class_id:id,code:classCode(id),status:a.status,_values:new Map()})));
  }
  const valuesMatch=(record,facets,ignore='')=>Object.entries(facets||{}).every(([key,values])=>key===ignore||!list(values).length||list(values).some(value=>record._values.get(key)?.has(value)));
  function compileMatcher(state={}) {
    const facets=normalizeClassificationFacets(state.classFacets);
    const selected=CLASSIFICATION_SCHEMES.filter(s=>state[s.id]);
    if(!selected.length&&!state.classStatus)return ()=>true;
    return measure=>{
      const records=recordsFor(measure);
      if(state.classStatus&&!(measure.classifications||[]).some(c=>c.status===state.classStatus)&&!records.some(c=>c.status===state.classStatus))return false;
      return selected.every(({id})=>records.some(record=>record.scheme===id&&matchesCode(record,state[id],measure,state)&&
        (!state.classStatus||record.status===state.classStatus)&&valuesMatch(record,facets[id])));
    };
  }

  function policyFor(context,scheme,selected){
    const id=canonicalClass(context,scheme,selected);
    return context.policy?.categories?.find(row=>row.scheme===scheme&&row.class_id===id)||null;
  }
  function optionAllowed(rule,record,key,item){
    if(!rule)return false;
    if(rule.allow_values&&!rule.allow_values.includes(item.value))return false;
    if(rule.exclude_values?.includes(item.value))return false;
    const origins=record._origins?.get(key+'\0'+item.value)||[];
    if(rule.reviewed_only&&!origins.some(origin=>origin.reviewed===true))return false;
    if(rule.fact_kinds&&!origins.some(origin=>rule.fact_kinds.includes(origin.kind)))return false;
    if(rule.fact_units&&!origins.some(origin=>rule.fact_units.includes(origin.unit)))return false;
    if(rule.fact_dimensions&&!origins.some(origin=>rule.fact_dimensions.includes(origin.dimension)))return false;
    return true;
  }

  function classificationHierarchyOptions(measures,state={},scheme='jrc'){
    if(scheme!=='jrc'||!state.jrc)return null;
    const measure=measures.find(m=>contextFor(m).policy),context=measure?contextFor(measure):null;
    if(!context)return null;
    const parent=canonicalClass(context,'jrc',state.jrc);
    const descendants=[...context.definitions.values()].filter(def=>def.scheme==='jrc'&&isDescendant(context,def.id,parent)).map(def=>def.id);
    if(!descendants.length)return null;
    const mode=normalizeClassificationHierarchy(state.classHierarchy).jrc;
    const options=[['descendants','Mit Unterkategorien'],['direct','Nur direkte Zuordnung']].map(([value,label])=>({value,label,
      count:filterMeasures(measures,{...state,classHierarchy:{jrc:value}}).length}));
    const note=context.policy?.hierarchy?.jrc?.direct_assignment_note||'Die Suche im Kategorienzweig ändert keine gespeicherten Zuordnungen.';
    return {mode,options,note,descendants};
  }

  /** Display only available taxonomy entries, ordered by their verified tree.
   * Unlisted intermediate nodes preserve ancestry without adding selectable
   * codes or changing any canonical vocabulary definition. */
  function classificationDefinitionOptions(measures,scheme){
    if(!knownSchemes.has(scheme)||!measures.length)return [];
    const context=contextFor(measures[0]);
    const defs=[...context.definitions.values()].filter(def=>def.scheme===scheme);
    const selected=new Set(defs.map(def=>def.id)),children=new Map(),rows=new Map();
    for(const def of defs){
      let parent=context.parents.get(def.id)||null;const seen=new Set();
      while(parent&&!selected.has(parent)&&!seen.has(parent)){seen.add(parent);parent=context.parents.get(parent)||null;}
      if(scheme!=='jrc')parent=null;
      rows.set(def.id,{...def,parent_id:parent,official_parent_id:context.parents.get(def.id)||null});
      if(!children.has(parent))children.set(parent,[]);children.get(parent).push(def.id);
    }
    const result=[],seen=new Set();
    function visit(parent,depth){
      for(const id of (children.get(parent)||[]).sort((a,b)=>rows.get(a).code.localeCompare(rows.get(b).code,'de',{numeric:true}))){
        if(seen.has(id))continue;seen.add(id);
        result.push({...rows.get(id),depth,hasDescendants:!!children.get(id)?.length});visit(id,depth+1);
      }
    }
    visit(null,0);
    return result;
  }

  /** Counts keep other active filters, but remove the category/facets being
   * enumerated. One pass over measures; a measure is never counted twice. */
  function classificationCountOptions(measures,state={},scheme){
    if(!measures.length)return [];
    const facets={...normalizeClassificationFacets(state.classFacets)};delete facets[scheme];
    const scope=filterMeasures(measures,{...state,[scheme]:'',classFacets:facets});
    const context=contextFor(measures[0]),counts=new Map();
    const descend=scheme==='jrc'&&normalizeClassificationHierarchy(state.classHierarchy).jrc!=='direct';
    for(const measure of scope){
      const ids=new Set();
      for(const record of recordsFor(measure)){
        if(record.scheme!==scheme||state.classStatus&&record.status!==state.classStatus)continue;
        ids.add(record.class_id);
        if(descend){let p=context.parents.get(record.class_id);const seen=new Set();while(p&&!seen.has(p)){seen.add(p);ids.add(p);p=context.parents.get(p);}}
      }
      for(const id of ids)counts.set(id,(counts.get(id)||0)+1);
    }
    return classificationDefinitionOptions(measures,scheme).map(d=>({...d,count:counts.get(d.id)||0,disabled:!counts.get(d.id)}));
  }

  function classificationFacetOptions(measures,state={},scheme) {
    if(!knownSchemes.has(scheme)||!state[scheme])return [];
    const facets=normalizeClassificationFacets(state.classFacets),selected=facets[scheme]||{};
    const baseState={...state,[scheme]:'',classFacets:{...facets,[scheme]:{}}};
    const eligible=filterMeasures(measures,baseState),candidates=[];
    const context=measures.length?contextFor(measures[0]):{policy:null};
    const policy=policyFor(context,scheme,state[scheme]);
    for(const measure of eligible)for(const record of recordsFor(measure)){
      if(record.scheme===scheme&&matchesCode(record,state[scheme],measure,state)&&(!state.classStatus||record.status===state.classStatus))candidates.push({measure,record});
    }
    const baseCount=new Set(candidates.map(row=>row.measure.id||row.measure)).size;
    const threshold=context.policy?.minimum_category_results??0;
    const showNormal=baseCount>=threshold;
    const rules=context.policy?(policy?.facets||[]):Object.keys(FACET_LABELS).filter(key=>!['material','practice'].includes(key)).map(key=>({key}));
    const allowed=new Map(rules.map(rule=>[rule.key,rule]));
    const result=[];
    const orderedKeys=unique([...rules.map(rule=>rule.key),...Object.keys(selected)]);
    for(const key of orderedKeys){
      const rule=allowed.get(key),active=list(selected[key]),normal=showNormal&&!!rule&&
        (key!=='practice'||!!classificationHierarchyOptions(measures,{...state,classFacets:{...facets,[scheme]:{}}},scheme)&&normalizeClassificationHierarchy(state.classHierarchy).jrc!=='direct');
      if(!normal&&!active.length)continue;
      const label=rule?.label||FACET_LABELS[key];
      const options=new Map();
      for(const {measure,record}of candidates){
        if(!valuesMatch(record,selected,key))continue;
        for(const item of record._values.get(key)?.values()||[]){
          if(!active.includes(item.value)&&(!normal||!optionAllowed(rule,record,key,item)))continue;
          if(!options.has(item.value))options.set(item.value,{...item,measures:new Set()});
          options.get(item.value).measures.add(measure.id||measure);
        }
      }
      // A saved selection stays visible and removable even if another filter
      // currently removes all its matches. It never gains new irrelevant peers.
      for(const value of active)if(!options.has(value)){
        const item=candidates.map(row=>row.record._values.get(key)?.get(value)).find(Boolean)||{value,label:value};
        options.set(value,{...item,measures:new Set()});
      }
      const choices=sortValues([...options.values()].map(({measures,...item})=>({...item,count:measures.size,selected:active.includes(item.value),unavailable:measures.size===0})));
      // A single value that describes every candidate adds no narrowing power.
      // Active values are exempt so a refinement can always be undone.
      const useful=!context.policy||choices.length>1||choices.some(item=>item.count<baseCount);
      if(choices.length&&(active.length||useful))result.push({key,label,options:choices,selected:active,retained:!normal,baseCount,
        reason:!normal?'Gespeicherte Einschränkung':rule?.reason||policy?.reason||''});
    }
    return result;
  }

  function classificationCodes(measure,scheme) {
    return unique(recordsFor(measure).filter(r=>r.scheme===scheme).map(r=>r.code)).sort((a,b)=>a.localeCompare(b,'de',{numeric:true}));
  }
  function classificationEvidence(measure,scheme,classId='') {
    return (measure._classificationEvidence||[]).filter(r=>(!scheme||r.scheme===scheme)&&(!classId||matchesExact(r,classId)));
  }
  return {prepare,compileMatcher,classificationFacetOptions,classificationHierarchyOptions,classificationDefinitionOptions,classificationCountOptions,classificationCodes,classificationEvidence};
}
