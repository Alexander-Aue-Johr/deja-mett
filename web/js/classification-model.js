/** Classifications describe a topic/category; an evidence bundle preserves its meaning.
 * Original facts remain canonical. No modality, number or date is copied into a
 * second editable record, and facets never join unrelated requirements.
 */
export const CLASSIFICATION_SCHEMES = Object.freeze([
  {id:'capri',label:'CAPRI – Modellkategorien',shortLabel:'CAPRI'},
  {id:'jrc',label:'JRC – Landwirtschaftliche Praktiken',shortLabel:'JRC'},
  {id:'jrc_csp',label:'JRC-CSP – Flächen- und Tierkategorien',shortLabel:'JRC-CSP'},
]);
const FACET_LABELS = Object.freeze({
  modality:'Bedeutung der Aussage',action:'Konkrete Tätigkeit',method:'Verfahren',
  species:'Tierart',object:'Gegenstand / Fläche',temporal:'Zeitraum / Termin',
  quantity:'Menge / Grenzwert',frequency:'Häufigkeit',exception:'Ausnahme',logic:'Regelzusammenhang',
});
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
    for(const key of Object.keys(FACET_LABELS))if(own(raw,key)&&typeof raw[key]==='string'&&raw[key].trim()&&raw[key].length<=4096)values[key]=raw[key];
    if(Object.keys(values).length)result[id]=values;
  }
  return result;
}

export function createClassificationEngine({norm,factText,displayDate,filterMeasures,labels={}}) {
  const cache=new WeakMap();
  const termValue=(kind,label)=>kind+':'+norm(label);
  const sortValues=values=>values.sort((a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  const classCode=id=>String(id||'').split(':').at(-1);
  const matchesCode=(record,selected)=>record.class_id===selected||record.code===selected;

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
    const values=new Map(),contexts=assertion.rule_context||[];
    function add(key,value,label=value){
      if(!FACET_LABELS[key]||!value||!label)return;
      if(!values.has(key))values.set(key,new Map());
      const entries=values.get(key);
      if(!entries.has(String(value)))entries.set(String(value),{value:String(value),label:String(label)});
    }
    const term=(key,label)=>{if(label)add(key,termValue(key,label),label);};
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
      if(['date','duration'].includes(fact.kind))term('temporal',factSummary(fact,lookup));
      else if(fact.kind==='quantity')term('quantity',factSummary(fact,lookup));
      else if(fact.kind==='frequency')term('frequency',factSummary(fact,lookup));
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
    for(const context of contexts){
      if(context.branch==='condition')add('logic','condition','Bedingung einer Regel');
      if(context.branch==='then')add('logic','consequent','Folge einer Bedingung');
      if(context.branch==='exception')add('logic','exception','Ausnahme einer Regel');
      if(context.branch==='body')add('logic','rule_body','Teil einer Regel');
      if(context.alternative)add('logic','alternative','ODER-Alternative');
      if(context.negated)add('logic','negated','Negation im Regelzusammenhang');
    }
    const def=definitions.get(assertion.scheme+'\0'+assertion.class_id);
    const claim=main?((MODALITIES[modality]||'Aussage')+': '+factText(main,{includeModality:false,lookup})):
      assertion.rationale||def?.label||assertion.class_id;
    return {
      id:assertion.id,fieldId:'classification-assertion:'+assertion.id,scheme:assertion.scheme,class_id:assertion.class_id,
      code:def?.code||classCode(assertion.class_id),label:def?.label||assertion.class_id,
      relation:assertion.relation,status:assertion.status||'proposed',requirement_id:assertion.requirement_id,
      fact_id:assertion.fact_id,source_refs:unique(assertion.source_refs||[]),claim,
      assertion_index:index,_values:values,_assertion:assertion,
      facets:Object.keys(FACET_LABELS).filter(key=>values.has(key)).map(key=>({key,label:FACET_LABELS[key],values:sortValues([...values.get(key).values()])})),
    };
  }

  function prepare(data,measures) {
    const definitions=new Map();
    for(const {id}of CLASSIFICATION_SCHEMES)for(const def of data.vocabularies?.[id]||[])definitions.set(id+'\0'+def.id,def);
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
        records.push({scheme:assignment.scheme,class_id:id,code:def?.code||classCode(id),label:def?.label||id,
          relation:'main_assignment',status:assignment.status,_values:new Map()});
      }
      cache.set(measure,records);measure._classificationEvidence=[];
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
  const valuesMatch=(record,facets,ignore='')=>Object.entries(facets||{}).every(([key,value])=>key===ignore||!value||record._values.get(key)?.has(value));
  function compileMatcher(state={}) {
    const facets=normalizeClassificationFacets(state.classFacets);
    const selected=CLASSIFICATION_SCHEMES.filter(s=>state[s.id]);
    if(!selected.length&&!state.classStatus)return ()=>true;
    return measure=>{
      const records=recordsFor(measure);
      if(state.classStatus&&!(measure.classifications||[]).some(c=>c.status===state.classStatus)&&!records.some(c=>c.status===state.classStatus))return false;
      return selected.every(({id})=>records.some(record=>record.scheme===id&&matchesCode(record,state[id])&&
        (!state.classStatus||record.status===state.classStatus)&&valuesMatch(record,facets[id])));
    };
  }

  function classificationFacetOptions(measures,state={},scheme) {
    if(!knownSchemes.has(scheme)||!state[scheme])return [];
    const facets=normalizeClassificationFacets(state.classFacets),selected=facets[scheme]||{};
    const baseState={...state,[scheme]:'',classFacets:{...facets,[scheme]:{}}};
    const eligible=filterMeasures(measures,baseState),candidates=[];
    for(const measure of eligible)for(const record of recordsFor(measure)){
      if(record.scheme===scheme&&matchesCode(record,state[scheme])&&(!state.classStatus||record.status===state.classStatus))candidates.push({measure,record});
    }
    const result=[];
    for(const [key,label]of Object.entries(FACET_LABELS)){
      const options=new Map();
      for(const {measure,record}of candidates){
        if(!valuesMatch(record,selected,key))continue;
        for(const item of record._values.get(key)?.values()||[]){
          if(!options.has(item.value))options.set(item.value,{...item,measures:new Set()});
          options.get(item.value).measures.add(measure.id||measure);
        }
      }
      if(options.size||selected[key])result.push({key,label,options:sortValues([...options.values()].map(({measures,...item})=>({...item,count:measures.size})))});
    }
    return result;
  }

  function classificationCodes(measure,scheme) {
    return unique(recordsFor(measure).filter(r=>r.scheme===scheme).map(r=>r.code)).sort((a,b)=>a.localeCompare(b,'de',{numeric:true}));
  }
  function classificationEvidence(measure,scheme,classId='') {
    return (measure._classificationEvidence||[]).filter(r=>(!scheme||r.scheme===scheme)&&(!classId||matchesCode(r,classId)));
  }
  return {prepare,compileMatcher,classificationFacetOptions,classificationCodes,classificationEvidence};
}
