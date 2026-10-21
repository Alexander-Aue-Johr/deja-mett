/** Classifications describe a topic/category; an evidence bundle preserves its meaning.
 * Original facts remain canonical. No modality, number or date is copied into a
 * second editable record, and facets never join unrelated requirements.
 */
import {ANIMAL_SCHEME,UNMAPPED_ANIMAL,selectedAnimalClasses,animalViewMatches,normalizeAnimalView} from './animal-model.js';
import {CONTEXT_FACET_LABELS,LEGACY_CONTEXT_FACETS,contextFacetValue,withClassificationContext} from './classification-context.js';
import {createFactSearchLookup} from './fact-search.js';
export const CLASSIFICATION_SCHEMES = Object.freeze([
  {id:'capri',label:'CAPRI – Modellkategorien',shortLabel:'CAPRI'},
  {id:'jrc',label:'JRC – Landwirtschaftliche Praktiken',shortLabel:'JRC'},
  {id:'jrc_csp',label:'JRC-CSP – Flächen- und Tierkategorien',shortLabel:'JRC-CSP'},
  {id:ANIMAL_SCHEME,label:'Eurostat – Tierkategorien',shortLabel:'Eurostat'},
]);
export const CLASSIFICATION_FACET_LABELS = Object.freeze({
  modality:'Bedeutung der Aussage',action:'Konkrete Tätigkeit',method:'Verfahren',
  species:'Tierart',object:'Gegenstand / Fläche',temporal:'Zeitraum / Termin',
  quantity:'Menge / Grenzwert',frequency:'Häufigkeit',exception:'Ausnahme',logic:'Regelzusammenhang',
  material:'Düngemittel',practice:'Konkrete Unterkategorie',
  ...CONTEXT_FACET_LABELS,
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
    for(const inputKey of Object.keys(raw)){
      const key=LEGACY_CONTEXT_FACETS[inputKey]||inputKey;
      if(!own(FACET_LABELS,key))continue;
      const items=unique(list(raw[inputKey]).filter(value=>typeof value==='string'&&value.trim()&&value.length<=4096).map(value=>contextFacetValue(inputKey,value.trim()))).slice(0,128);
      if(items.length)values[key]=unique([...(values[key]||[]),...items]);
    }
    if(Object.keys(values).length)result[id]=values;
  }
  return result;
}

/** Only JRC has the reviewed tier edges used here. CAPRI aggregates and CSP
 * groups are not silently interpreted as hierarchical classification parents. */
export function normalizeClassificationHierarchy(input) {
  const result={jrc:input&&typeof input==='object'&&own(input,'jrc')&&input.jrc==='direct'?'direct':'descendants'};
  if(input&&typeof input==='object'&&own(input,ANIMAL_SCHEME))result[ANIMAL_SCHEME]=input[ANIMAL_SCHEME]==='direct'?'direct':'descendants';
  return result;
}

export function createClassificationEngine({norm,factText,displayDate,filterMeasures,labels={}}) {
  const cache=new WeakMap();
  const catalogueContexts=new WeakMap();
  const termValue=(kind,label)=>kind+':'+norm(label);
  const sortValues=values=>values.sort((a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  const classCode=id=>String(id||'').split(':').at(-1);
  const matchesExact=(record,selected)=>record.class_id===selected||record.code===selected;
  const selectedValues=value=>selectedAnimalClasses(value);
  const selectedClass=(state,scheme)=>selectedValues(state[scheme]).length>0;
  const matchesSelection=(record,selected,measure,state)=>!selectedValues(selected).length||selectedValues(selected).some(value=>value===UNMAPPED_ANIMAL?record.scheme===ANIMAL_SCHEME&&!record.class_id:matchesCode(record,value,measure,state));

  function contextFor(measure){return catalogueContexts.get(measure)||{definitions:new Map(),policy:null,parents:new Map()};}
  function canonicalClass(context,scheme,id){
    return context.definitions.get(scheme+'\0'+id)?.id||[...context.definitions.values()].find(d=>d.scheme===scheme&&d.code===id)?.id||id;
  }
  function parentIds(context,id){return context.parentSets?.get(id)||[context.parents.get(id)].filter(Boolean);}
  function ancestors(context,id){
    const seen=new Set(),pending=[...parentIds(context,id)];
    while(pending.length){const current=pending.pop();if(current===id||seen.has(current))continue;seen.add(current);pending.push(...parentIds(context,current));}
    return seen;
  }
  function isDescendant(context,id,parent){return ancestors(context,id).has(parent);}
  function matchesCode(record,selected,measure,state={}){
    if(matchesExact(record,selected))return true;
    if(!['jrc',ANIMAL_SCHEME].includes(record.scheme)||normalizeClassificationHierarchy(state.classHierarchy)[record.scheme]==='direct')return false;
    const context=contextFor(measure),parent=canonicalClass(context,record.scheme,selected);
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

  function makeRecord(assertion,index,requirement,facts,definitions,roleLabels,animalAliases,derivedTerms={},searchLookup=createFactSearchLookup(null),measure=null) {
    const authoredMain=facts[0]||null;
    const main=authoredMain&&searchLookup.indexable(requirement?.id,authoredMain.id)?authoredMain:null;
    facts=facts.filter(fact=>searchLookup.indexable(requirement?.id,fact.id));
    const lookup=new Map((requirement?.structured?.facts||facts).map(f=>[f.id,f]));
    const values=new Map(),origins=new Map(),valueAliases=new Map(),exceptionBindings=new Map(),contexts=assertion.rule_context||[];
    function bindException(value,fact,targets){
      if(!exceptionBindings.has(value))exceptionBindings.set(value,[]);
      exceptionBindings.get(value).push({fact_id:fact.id,applies_to:list(targets)});
    }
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
    // A reviewed assertion may be bound directly to a heading/source without
    // an atomic fact. Only an explicitly rejected fact suppresses its terms.
    for(const key of !authoredMain||main?['action','method','species','object','exception']:[]){
      if(key==='exception'&&searchLookup.active)continue;
      for(const item of list(assertion.facet_terms?.[key]||derivedTerms[key]))if(item&&typeof item==='object')add(key,item.id,item.label||item.id);
    }
    const model=main?.subject?.normalized||{};
    for(const [key,group]of [['action','actions'],['object','objects'],['material','materials'],['method','methods']]){
      if(!values.has(key)&&model[key])add(key,key+':'+model[key],roleLabels[group]?.get(model[key])||model[key],
        key==='material'?{reviewed:true,kind:'normalized_material',fact_id:main.id,subject_id:main.subject?.id}:null);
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
      if(!searchLookup.active){
        for(const exception of fact.subject?.normalized?.exceptions||[])if(exception.action)add('exception','exception:'+exception.action,roleLabels.actions?.get(exception.action)||exception.action);
        if(fact.modality==='exception')term('exception',factSummary(fact,lookup));
      }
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
        const material=item.normalized?.material;
        const value='material:'+(material||item.id);
        add('material',value,material?roleLabels.materials?.get(material)||item.label:item.label,{reviewed:true,kind:'subject_item',fact_id:fact.id,subject_id:item.id});
        if(material){
          if(!valueAliases.has('material'))valueAliases.set('material',new Map());
          valueAliases.get('material').set('material:'+item.id,value);
        }
        const roles=item.normalized||{};
        for(const [key,group]of [['action','actions'],['object','objects']])if(roles[key])add(key,key+':'+roles[key],roleLabels[group]?.get(roles[key])||roles[key]);
      }
      if(!searchLookup.active&&fact.exception_status==='documented')for(const item of fact.exceptions||[]){
        if(!item?.id||!item.label)continue;
        const qualifier=typeof item.qualifier==='string'?item.qualifier.trim():'';
        const label=[item.label,qualifier].filter(Boolean).join(' ');
        // K51 records the same liming exception in both representations on
        // this fact. Neither a neighbouring fact nor a label resemblance is
        // sufficient to join exceptions. Keep old URLs local to this record.
        const sameLiming=item.concept?.role==='action'&&item.concept.id==='lime'||!qualifier&&['lime','liming'].includes(item.id)&&
          (fact.subject?.normalized?.exceptions||[]).some(exception=>exception.action==='lime');
        const value=item.concept?'exception:'+(item.concept.role==='action'?'':item.concept.role+':')+item.concept.id:sameLiming?'exception:lime':'exception:documented:'+item.id;
        add('exception',value,label,{reviewed:true,conditional:item.conditional===true,kind:'documented_exception'});
        bindException(value,fact,item.applies_to);
        if(sameLiming||item.concept){
          if(!valueAliases.has('exception'))valueAliases.set('exception',new Map());
          valueAliases.get('exception').set('exception:documented:'+item.id,value);
          if(sameLiming)for(const id of ['lime','liming'])valueAliases.get('exception').set('exception:documented:'+id,value);
        }
      }
    }
    if(searchLookup.active)for(const fact of exceptionFacts)for(const item of searchLookup.exceptions(requirement?.id,fact.id)){
      const authored=(fact.exceptions||[]).find(exception=>exception.id===item.id);
      const exceptionFact=lookup.get(item.exception_fact_id),concept=item.concept;
      if(item.exception_fact_id&&(!exceptionFact||!searchLookup.indexable(requirement?.id,exceptionFact.id)))continue;
      if(exceptionFact&&measure&&!factApplies(exceptionFact,measure))continue;
      const groups={action:'actions',material:'materials',method:'methods'};
      const qualifier=authored?.qualifier||'';
      const label=(concept?roleLabels[groups[concept.role]]?.get(concept.id):null)||
        [authored?.label||exceptionFact?.subject?.label||item.id,qualifier].filter(Boolean).join(' ');
      const value=concept?'exception:'+(concept.role==='action'?'':concept.role+':')+concept.id:'exception:documented:'+item.id;
      add('exception',value,label,{reviewed:true,conditional:item.conditional===true,kind:'documented_exception',
        requirement_id:requirement?.id,fact_id:fact.id,exception_id:item.id,source_refs:item.source_refs||[],
        source_label:[authored?.label||exceptionFact?.subject?.label||item.label,qualifier].filter(Boolean).join(' ')});
      bindException(value,fact,item.applies_to);
      if(!valueAliases.has('exception'))valueAliases.set('exception',new Map());
      valueAliases.get('exception').set('exception:documented:'+item.id,value);
      if(concept?.id==='lime')for(const legacy of ['lime','liming'])valueAliases.get('exception').set('exception:documented:'+legacy,value);
    }
    if(exceptionFacts.length&&exceptionFacts.every(fact=>fact.exception_status==='reviewed_none'&&!(fact.exceptions||[]).length&&
      (!searchLookup.active||!searchLookup.exceptions(requirement?.id,fact.id).length))){
      add('exception','exception:reviewed_none','Keine dokumentierten Ausnahmen',{reviewed:true,kind:'reviewed_none'});
      for(const fact of exceptionFacts)bindException('exception:reviewed_none',fact,(fact.subject?.items||[fact.subject]).map(item=>item?.id).filter(Boolean));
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
      assertion_index:index,_values:values,_origins:origins,_valueAliases:valueAliases,_exceptionBindings:exceptionBindings,_indexed:searchLookup.active,_assertion:assertion,
      facets:Object.keys(FACET_LABELS).filter(key=>key!=='practice'&&values.has(key)).map(key=>({key,label:FACET_LABELS[key],values:sortValues([...values.get(key).values()])})),
    };
  }

  function prepare(data,measures) {
    const definitions=new Map();
    for(const {id}of CLASSIFICATION_SCHEMES)for(const def of data.vocabularies?.[id]||[])definitions.set(id+'\0'+def.id,{...def,scheme:id});
    const policy=data.classification_filter_policy||null,parents=new Map(),parentSets=new Map();
    for(const node of policy?.hierarchy?.jrc?.nodes||[]){
      if(typeof node.id!=='string'||!node.id.startsWith('jrc:'))continue;
      if(node.parent&&typeof node.parent==='string')parents.set(node.id,node.parent);
    }
    for(const node of data.taxonomies?.schemes?.jrc?.nodes||[]){
      if(node.parent_id)parents.set(node.id,node.parent_id);
    }
    // Only evidence-backed subclasses enter descendant search. Statistical
    // membership, aggregates, reporting units and layout parents never do.
    for(const relation of data.taxonomies?.schemes?.[ANIMAL_SCHEME]?.graph?.relations||[]){
      if(relation.type!=='subclass_of')continue;
      if(!parentSets.has(relation.from))parentSets.set(relation.from,new Set());
      parentSets.get(relation.from).add(relation.to);
    }
    for(const [id,all] of parentSets)parents.set(id,[...all].sort()[0]);
    const context={definitions,policy,parents,parentSets};
    const roleLabels={},searchLookup=createFactSearchLookup(data.fact_search_index);
    for(const group of ['actions','objects','materials','methods'])roleLabels[group]=new Map((data.vocabularies?.subject_model?.[group]||[]).map(v=>[v.id,v.label]));
    const animalAliases=new Map();
    for(const animal of data.vocabularies?.filter_vocabulary?.animals||[])for(const alias of [animal.id,animal.label,...(animal.aliases||[])])animalAliases.set(norm(alias),animal);
    const requirements=new Map((data.requirements||[]).filter(r=>r.lifecycle?.status!=='superseded').map(r=>[r.id,r]));
    const byMeasure=new Map(measures.map(m=>[m.id,m]));
    // The build owns inheritance. Reverse its compact index once; do not copy
    // inherited measure IDs into authored statements or walk ancestry in UI.
    const projectedOwners=new Map();
    for(const [mid,entries]of Object.entries(data.classification_context_index?.by_measure||{}))for(const aid of Object.keys(entries)){
      if(!projectedOwners.has(aid))projectedOwners.set(aid,[]);projectedOwners.get(aid).push(mid);
    }
    for(const measure of measures){
      const records=[];
      // Current builds derive every code from individual assertions. A legacy
      // standalone measure can still be searched, but cannot bypass a reviewed
      // statement through a second, uncontextualized assignment.
      for(const assignment of data.classification_context_index?.by_measure?.[measure.id]?[]:measure.classifications||[])for(const id of assignment.class_ids||[]){
        const def=definitions.get(assignment.scheme+'\0'+id);
        const code=def?.code||classCode(id),label=def?.label||id;
        records.push({scheme:assignment.scheme,class_id:id,code,label,
          relation:'main_assignment',status:assignment.status,_values:new Map([['practice',new Map([[id,{value:id,label:code+' · '+label}]])]])});
      }
      cache.set(measure,records);catalogueContexts.set(measure,context);measure._classificationEvidence=[];
    }
    const assertions=Array.isArray(data.classification_assertions)?data.classification_assertions:data.classification_assertions?.assertions||[];
    assertions.forEach((assertion,index)=>{
      if(!knownSchemes.has(assertion.scheme))return;
      const requirement=assertion.requirement_id?requirements.get(assertion.requirement_id):null;
      if(assertion.requirement_id&&!requirement)return;
      const factsById=new Map((requirement?.structured?.facts||[]).map(f=>[f.id,f]));
      const factIds=unique([assertion.fact_id,...(assertion.facet_fact_ids||[])]);
      if(factIds.some(id=>!factsById.has(id)))return;
      const facts=factIds.map(id=>factsById.get(id));
      const record=makeRecord(assertion,index,requirement,facts,definitions,roleLabels,animalAliases,
        data.classification_context_index?.fact_terms?.[assertion.id],searchLookup);
      const scopedException=facts.some(fact=>searchLookup.exceptions(requirement?.id,fact.id).some(exception=>
        factsById.get(exception.exception_fact_id)?.applies_to));
      const owners=projectedOwners.get(assertion.id)||(data.classification_context_index&&assertion.context?[]:unique(assertion.measure_ids||[]));
      for(const id of owners){
        const measure=byMeasure.get(id);if(!measure)continue;
        const projection=data.classification_context_index?.by_measure?.[id]?.[assertion.id];
        // The build deliberately retains source-qualified non-applicability
        // for details and explicit context searches. Do not discard that
        // evidence before its authoritative context can reach those views.
        // Normal code searches/exports exclude not_applicable below. Imported
        // records without a projection still need the original fact guards.
        if(!projection){
          if(requirement&&!(measure.requirements||[]).some(r=>r.id===requirement.id))continue;
          if(facts.some(f=>!factApplies(f,measure)))continue;
        }
        const scopedRecord=scopedException?makeRecord(assertion,index,requirement,facts,definitions,roleLabels,animalAliases,
          data.classification_context_index?.fact_terms?.[assertion.id],searchLookup,measure):record;
        const entry=withClassificationContext(scopedRecord,assertion,requirement,facts,measure,projection,norm);
        cache.get(measure).push(entry);measure._classificationEvidence.push(entry);
      }
    });
  }

  function recordsFor(measure) {
    if(cache.has(measure))return cache.get(measure);
    // Legacy callers can still query a measure without preparing a catalogue.
    return (measure.classifications||[]).flatMap(a=>(a.class_ids||[]).map(id=>({scheme:a.scheme,class_id:id,code:classCode(id),status:a.status,_values:new Map()})));
  }
  const facetValue=(record,key,value)=>record._values.get(key)?.get(value)||
    record._values.get(key)?.get(record._valueAliases?.get(key)?.get(value));
  function valuesMatch(record,facets,ignore=''){
    if(!Object.entries(facets||{}).every(([key,values])=>key===ignore||!list(values).length||list(values).some(value=>facetValue(record,key,value))))return false;
    if(['material','exception'].includes(ignore)||!facets?.material?.length||!facets?.exception?.length)return true;
    // An exception to one material in a compound fact cannot be combined with
    // another material solely because both occur in the same assertion.
    const materials=list(facets.material).flatMap(value=>{
      const item=facetValue(record,'material',value);
      return item?record._origins?.get('material\0'+item.value)||[]:[];
    });
    return list(facets.exception).some(value=>{
      const item=facetValue(record,'exception',value);if(!item)return false;
      const bindings=record._exceptionBindings?.get(item.value);
      if(!bindings?.length)return !record._indexed;
      return bindings.some(binding=>materials.some(material=>binding.fact_id===material.fact_id&&
        (!binding.applies_to.length||binding.applies_to.includes(material.subject_id))));
    });
  }
  const openCandidate=record=>!!record._assertion?.context&&record.context?.mapping_status==='open';
  const searchableContext=(record,state,scheme,selected={},ignore='')=>
    (ignore==='contextMapping'||!selectedClass(state,scheme)||!openCandidate(record)||selected.contextMapping?.includes('open'))&&
    (ignore==='contextApplicability'||record.context?.applicability!=='not_applicable'||selected.contextApplicability?.includes('not_applicable'));
  const recordMatches=(record,measure,state,scheme,facets)=>record.scheme===scheme&&matchesSelection(record,state[scheme],measure,state)&&
    searchableContext(record,state,scheme,facets[scheme])&&
    (scheme!==ANIMAL_SCHEME||animalViewMatches(record,state.animalView,contextFor(measure).policy?.animal))&&
    (!state.classStatus||record.status===state.classStatus)&&valuesMatch(record,facets[scheme]);
  function compileMatcher(state={}) {
    const facets=normalizeClassificationFacets(state.classFacets);
    const selected=CLASSIFICATION_SCHEMES.filter(s=>selectedClass(state,s.id)||Object.keys(facets[s.id]||{}).length||s.id===ANIMAL_SCHEME&&normalizeAnimalView(state.animalView,''));
    if(!selected.length&&!state.classStatus)return ()=>true;
    return measure=>{
      const records=recordsFor(measure);
      if(state.classStatus&&!(measure.classifications||[]).some(c=>c.status===state.classStatus)&&!records.some(c=>c.status===state.classStatus))return false;
      return selected.every(({id})=>records.some(record=>recordMatches(record,measure,state,id,facets)));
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
    if(scheme===ANIMAL_SCHEME){
      const mode=normalizeClassificationHierarchy(state.classHierarchy)[scheme]||'descendants';
      return {mode,options:[['descendants','Mit belegten Unterklassen'],['direct','Nur direkte Klassenzuordnung']].map(([value,label])=>({value,label,
        count:filterMeasures(measures,{...state,classHierarchy:{...state.classHierarchy,[scheme]:value}}).length})),
        note:'Nur belegte Unterklassen werden eingeschlossen. Sammelgruppen werden nicht rückwärts in Tierarten zerlegt; statistische Gruppenmitgliedschaft ist keine Unterklasse.'};
    }
    if(scheme!=='jrc'||!state.jrc)return null;
    const measure=measures.find(m=>contextFor(m).policy),context=measure?contextFor(measure):null;
    if(!context)return null;
    const parent=canonicalClass(context,'jrc',state.jrc);
    const descendants=[...context.definitions.values()].filter(def=>def.scheme==='jrc'&&isDescendant(context,def.id,parent)).map(def=>def.id);
    if(!descendants.length)return null;
    const mode=normalizeClassificationHierarchy(state.classHierarchy).jrc;
    const options=[['descendants','Mit Unterkategorien'],['direct','Nur direkte Zuordnung']].map(([value,label])=>({value,label,
      count:filterMeasures(measures,{...state,classHierarchy:{...state.classHierarchy,jrc:value}}).length}));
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
      if(!['jrc',ANIMAL_SCHEME].includes(scheme))parent=null;
      rows.set(def.id,{...def,parent_id:parent,...(scheme===ANIMAL_SCHEME?{}:{official_parent_id:context.parents.get(def.id)||null})});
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
    if(scheme===ANIMAL_SCHEME)result.push({id:UNMAPPED_ANIMAL,code:'—',label:'Tiernennung ohne passende Klasse',labels:{de:'Tiernennung ohne passende Klasse',en:'Animal mention without a matching class'},aliases:['Abdeckungslücke','unmapped','Fische','Wildtiere','Naturschutzziel'],depth:0,kind:'coverage_gap'});
    return result;
  }

  /** Category changes retain the common contexts and clear category-specific
   * detail facets. Counts follow that same transition. Eurostat's additive
   * checkbox selection keeps all its facets. Each measure counts only once. */
  function classificationCountOptions(measures,state={},scheme){
    if(!measures.length)return [];
    const facets={...normalizeClassificationFacets(state.classFacets)};
    const selected=Object.fromEntries(Object.entries(facets[scheme]||{}).filter(([key])=>scheme===ANIMAL_SCHEME||Object.hasOwn(CONTEXT_FACET_LABELS,key)));
    delete facets[scheme];
    const scope=filterMeasures(measures,{...state,[scheme]:'',classFacets:facets,...(scheme===ANIMAL_SCHEME?{animalView:''}:{})});
    const context=contextFor(measures[0]),counts=new Map();
    const descend=['jrc',ANIMAL_SCHEME].includes(scheme)&&normalizeClassificationHierarchy(state.classHierarchy)[scheme]!=='direct';
    for(const measure of scope){
      const ids=new Set();
      for(const record of recordsFor(measure)){
        if(record.scheme!==scheme||state.classStatus&&record.status!==state.classStatus)continue;
        if(!valuesMatch(record,selected))continue;
        if(openCandidate(record)&&!selected.contextMapping?.includes('open'))continue;
        if(record.context?.applicability==='not_applicable'&&!selected.contextApplicability?.includes('not_applicable'))continue;
        if(scheme===ANIMAL_SCHEME&&!animalViewMatches(record,state.animalView,context.policy?.animal))continue;
        ids.add(record.class_id||(scheme===ANIMAL_SCHEME?UNMAPPED_ANIMAL:null));
        if(descend)for(const parent of ancestors(context,record.class_id))ids.add(parent);
      }
      for(const id of ids)counts.set(id,(counts.get(id)||0)+1);
    }
    return classificationDefinitionOptions(measures,scheme).map(d=>({...d,count:counts.get(d.id)||0,disabled:scheme===ANIMAL_SCHEME?false:!counts.get(d.id)}));
  }

  function classificationFacetOptions(measures,state={},scheme) {
    if(!knownSchemes.has(scheme))return [];
    const facets=normalizeClassificationFacets(state.classFacets),selected=facets[scheme]||{};
    const baseState={...state,[scheme]:'',classFacets:{...facets,[scheme]:{}},...(scheme===ANIMAL_SCHEME?{animalView:''}:{})};
    const eligible=filterMeasures(measures,baseState),candidates=[];
    const context=measures.length?contextFor(measures[0]):{policy:null,definitions:new Map(),parents:new Map()};
    const policy=policyFor(context,scheme,state[scheme]);
    for(const measure of eligible)for(const record of recordsFor(measure)){
      if(record.scheme===scheme&&matchesSelection(record,state[scheme],measure,state)&&(!state.classStatus||record.status===state.classStatus)&&
        (scheme!==ANIMAL_SCHEME||animalViewMatches(record,state.animalView,context.policy?.animal)))candidates.push({measure,record});
    }
    const baseCount=new Set(candidates.map(row=>row.measure.id||row.measure)).size;
    const threshold=context.policy?.minimum_category_results??0;
    const showNormal=scheme===ANIMAL_SCHEME||baseCount>=threshold;
    const sharedRules=Object.keys(CONTEXT_FACET_LABELS).map(key=>({key}));
    const detailRules=scheme===ANIMAL_SCHEME?['quantity','temporal','frequency','action','method'].map(key=>({key})):
      context.policy?(policy?.facets||[]):Object.keys(FACET_LABELS).filter(key=>!['material','practice'].includes(key)&&!CONTEXT_FACET_LABELS[key]).map(key=>({key}));
    const rules=[...sharedRules,...detailRules.filter(rule=>rule.key!=='modality'||!measures.some(measure=>measure._classificationEvidence?.some(record=>record._assertion?.context)))];
    const allowed=new Map(rules.map(rule=>[rule.key,rule]));
    const result=[];
    const orderedKeys=unique([...rules.map(rule=>rule.key),...Object.keys(selected)]);
    for(const key of orderedKeys){
      const rule=allowed.get(key),active=list(selected[key]),normal=(showNormal||!!CONTEXT_FACET_LABELS[key])&&!!rule&&
        (key!=='practice'||!!classificationHierarchyOptions(measures,{...state,classFacets:{...facets,[scheme]:{}}},scheme)&&normalizeClassificationHierarchy(state.classHierarchy).jrc!=='direct');
      if(!normal&&!active.length)continue;
      const label=rule?.label||FACET_LABELS[key];
      const options=new Map();
      const facetCandidates=candidates.filter(({record})=>
        searchableContext(record,state,scheme,selected,key)&&valuesMatch(record,selected,key));
      // Collapse selected aliases only when they resolve to the same value on
      // exactly the same statements. An alias with additional documentation on
      // another fact has a different binding and remains a separate option.
      const selectionGroups=new Map(),representative=new Map();
      if(key==='exception'&&active.length>1&&facetCandidates.some(({record})=>
        active.some(value=>record._valueAliases?.get(key)?.has(value)))){
        const byBinding=new Map();
        for(const value of active){
          const bindings=facetCandidates.flatMap(({record},index)=>{
            const item=facetValue(record,key,value);return item?[[index,item.value]]:[];
          });
          const signature=bindings.length?JSON.stringify(bindings):value;
          if(!byBinding.has(signature))byBinding.set(signature,{bindings,values:[]});
          byBinding.get(signature).values.push(value);
        }
        for(const {bindings,values}of byBinding.values()){
          const value=values.find(token=>bindings.length&&bindings.every(([,id])=>id===token))||values[0];
          selectionGroups.set(value,values);
          for(const token of values)representative.set(token,value);
        }
      }
      const displayedActive=unique(active.map(value=>representative.get(value)||value));
      // Render a saved alias under its original token so the existing checkbox
      // can remove it. Its count still includes only records that recognise
      // that alias, never every occurrence of the canonical exception value.
      const activeAliases=new Map();
      for(const value of displayedActive)for(const {record}of facetCandidates){
        const canonical=record._valueAliases?.get(key)?.get(value);
        if(canonical&&!displayedActive.includes(canonical)&&!activeAliases.has(canonical))activeAliases.set(canonical,value);
      }
      for(const {measure,record}of facetCandidates){
        for(const item of record._values.get(key)?.values()||[]){
          const value=activeAliases.get(item.value)||item.value;
          if(value!==item.value&&facetValue(record,key,value)?.value!==item.value)continue;
          if(!valuesMatch(record,{...selected,[key]:[item.value]}))continue;
          if(!displayedActive.includes(value)&&(!normal||!optionAllowed(rule,record,key,item)))continue;
          if(!options.has(value))options.set(value,{...item,value,details:[],measures:new Set()});
          const option=options.get(value);option.measures.add(measure.id||measure);
          for(const origin of record._origins?.get(key+'\0'+item.value)||[]){
            if(origin.source_label&&origin.source_label!==option.label&&!option.details.includes(origin.source_label))option.details.push(origin.source_label);
          }
        }
      }
      // A saved selection stays visible and removable even if another filter
      // currently removes all its matches. It never gains new irrelevant peers.
      for(const value of displayedActive){
        const item=options.get(value)||candidates.map(row=>facetValue(row.record,key,value)).find(Boolean)||{value,label:value};
        const matching=facetCandidates.filter(({record})=>facetValue(record,key,value)&&valuesMatch(record,{...selected,[key]:[value]}));
        options.set(value,{...item,value,measures:new Set(matching.map(({measure})=>measure.id||measure))});
      }
      const choices=sortValues([...options.values()].map(({measures,...item})=>({...item,count:measures.size,
        selected:displayedActive.includes(item.value),unavailable:measures.size===0,
        ...(selectionGroups.get(item.value)?.length>1?{selectedValues:selectionGroups.get(item.value)}:{})})));
      // A single value that describes every candidate adds no narrowing power.
      // Active values are exempt so a refinement can always be undone.
      // An all-open category has no established matches. Its one open value
      // still changes the implicit search policy and must remain selectable.
      const explicitOptIn=choices.some(item=>key==='contextMapping'&&item.value==='open'&&candidates.some(({record})=>openCandidate(record))||key==='contextApplicability'&&item.value==='not_applicable');
      const useful=!context.policy||choices.length>1||choices.some(item=>item.count<baseCount)||explicitOptIn;
      if(choices.length&&(active.length||useful))result.push({key,label,options:choices,selected:active,retained:!normal,baseCount,
        reason:!normal?'Gespeicherte Einschränkung':rule?.reason||policy?.reason||''});
    }
    return result;
  }

  function classificationCodes(measure,scheme) {
    return unique(recordsFor(measure).filter(r=>r.scheme===scheme&&r.class_id&&r.context?.applicability!=='not_applicable'&&!openCandidate(r)).map(r=>r.code)).sort((a,b)=>a.localeCompare(b,'de',{numeric:true}));
  }
  function classificationEvidence(measure,scheme,classId='') {
    return (measure._classificationEvidence||[]).filter(r=>(!scheme||r.scheme===scheme)&&(!classId||matchesExact(r,classId)));
  }
  function matchingClassificationEvidence(measure,state={},scheme=ANIMAL_SCHEME){
    const facets=normalizeClassificationFacets(state.classFacets);
    return classificationEvidence(measure,scheme).filter(record=>recordMatches(record,measure,state,scheme,facets));
  }
  return {prepare,compileMatcher,classificationFacetOptions,classificationHierarchyOptions,classificationDefinitionOptions,classificationCountOptions,classificationCodes,classificationEvidence,matchingClassificationEvidence};
}
