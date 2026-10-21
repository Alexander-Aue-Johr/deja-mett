import {createFactSearchLookup} from './fact-search.js';

/** Shared semantic search and progressively constrained facets.
 * A row always matches one applicable source fact; AND/OR connects whole rows.
 * Vocabulary aliases affect lookup/display only, never the canonical source data.
 */
export function createFilterEngine({norm, valueSatisfies, constraintUnit, labels}) {
  const modalities = [
    {id:'obligation',label:'Pflicht'}, {id:'prohibition',label:'Verbot'},
    {id:'condition',label:'Voraussetzung'}, {id:'exception',label:'Ausnahme'},
    {id:'consequence',label:'Folge'}, {id:'permission',label:'Erlaubnis'},
    {id:'definition',label:'Definition'}
  ];
  const fields = ['modality','dimension','animal','unit','topic','action','object','property','reference','material','method','event','basis','mapping','position','context'];
  const optionKeys = {modality:'modalities',dimension:'dimensions',animal:'animals',unit:'units',topic:'topics',action:'actions',object:'objects',property:'properties',reference:'references',material:'materials',method:'methods',event:'events',basis:'bases',mapping:'mappings',position:'positions',context:'contexts'};
  const conceptFields=['topic','action','object','property','reference','material','method','event','basis'];
  const mappingLabels={mapped:'Begrifflich zugeordnet',partial:'Teilweise zugeordnet',unresolved:'Zuordnung offen'};
  const positionLabels={statement:'Einzelaussage',condition:'Bedingung einer Regel',consequent:'Folge einer Bedingung',body:'Teil einer Regel',exception:'Ausnahme',alternative:'ODER-Alternative',negated:'Negation im Regelzusammenhang'};
  let vocabulary = {}, signature = null;
  let maps = {}, requirementCache = new WeakMap(), measureCache = new WeakMap();
  let searchIndex=null, searchLookup=createFactSearchLookup(null);
  const nonempty = value => value !== '' && value != null;
  const scalar = value => ['string','number'].includes(typeof value) ? String(value) : '';
  function rows(key) { return maps[key]?.rows || []; }
  function makeMap(items) {
    const byId = new Map(), aliases = new Map();
    for (const row of items || []) {
      byId.set(row.id,row);
      for (const alias of [row.id,row.label,...(row.aliases || []),...(row.hidden_aliases||[])]) {
        const key=norm(alias);
        // Malformed legacy dictionaries must not silently select one of two
        // meanings. Current builds reject ambiguous aliases during validation.
        aliases.set(key,aliases.has(key)&&aliases.get(key)!==row.id?null:row.id);
      }
    }
    return {rows:[...byId.values()],byId,aliases};
  }
  function configureFilterVocabulary(vocab = {}) {
    if (!vocab.filter_vocabulary && !vocab.subject_model && vocabulary.filter_vocabulary) return;
    const key = JSON.stringify([vocab.filter_vocabulary || {},vocab.subject_model || {}]);
    if (key === signature) return;
    signature = key; vocabulary = vocab;
    const filters = vocab.filter_vocabulary || {};
    const fallback = (object, extra=[]) => [...Object.entries(object).map(([id,label])=>({id,label})),...extra];
    maps = {
      modalities:makeMap(modalities),
      dimensions:makeMap(filters.dimensions || fallback(labels.dimensions,[{id:'action',label:'Tätigkeiten'},{id:'category',label:'Kategorien / Merkmale'}])),
      animals:makeMap(filters.animals || fallback(labels.animals)),
      units:makeMap(filters.units || fallback(labels.units)),
      topics:makeMap(vocab.subject_model?.topics || [{id:'other',label:'Weitere Originalbezüge'}]),
      actions:makeMap(vocab.subject_model?.actions || []),
      objects:makeMap(vocab.subject_model?.objects || []),
      properties:makeMap(vocab.subject_model?.properties || []),
      references:makeMap(vocab.subject_model?.references || []),
      materials:makeMap(vocab.subject_model?.materials || []),
      methods:makeMap(vocab.subject_model?.methods || []),
      events:makeMap(vocab.subject_model?.events || []),
      bases:makeMap(vocab.subject_model?.bases || []),
      mappings:makeMap(Object.entries(mappingLabels).map(([id,label])=>({id,label}))),
      positions:makeMap(Object.entries(positionLabels).map(([id,label])=>({id,label})))
    };
    for (const [key,target] of [['dimensions',labels.dimensions],['animals',labels.animals],['units',labels.units]]) {
      for (const item of rows(key)) for (const alias of [item.id,...(item.aliases||[])]) target[alias]=item.label;
    }
    requirementCache = new WeakMap(); measureCache = new WeakMap();
  }
  function configureFactSearch(index){
    if(index===searchIndex)return;
    searchIndex=index;searchLookup=createFactSearchLookup(index);
    requirementCache=new WeakMap();measureCache=new WeakMap();
  }
  function factSearchStatus(requirementId,factId){return searchLookup.fact(requirementId,factId)||null;}
  function canonical(key,value) {
    const raw=scalar(value);
    return raw ? maps[key]?.aliases.get(norm(raw)) || raw : '';
  }
  function display(key,value) {
    return maps[key]?.byId.get(canonical(key,value))?.label || scalar(value);
  }
  function filterOptionLabel(field,value) {
    if (field==='context') {const label=scalar(value).replace(/^@exact:/,'');return label==='date'?'Datum':label;}
    return display(optionKeys[field]||field,value);
  }
  function subjectConcept(field,value){
    const key=optionKeys[field]||field;
    return maps[key]?.byId.get(canonical(key,value))||null;
  }
  function searchSubjectConcepts(query){
    const text=norm(query);
    if(!text)return [];
    const found=[];
    for(const field of conceptFields)for(const row of rows(optionKeys[field])){
      const names=[row.id,row.label,...(row.aliases||[]),...(row.hidden_aliases||[])];
      const exact=names.some(value=>norm(value)===text);
      if(exact||names.some(value=>norm(value).includes(text)))found.push({...row,field,value:row.id,exact});
    }
    return found.sort((a,b)=>Number(b.exact)-Number(a.exact)||a.label.localeCompare(b.label,'de')||a.field.localeCompare(b.field));
  }
  function createRule() {
    return {...Object.fromEntries(fields.map(field=>[field,''])),value:'',mode:'satisfies',connector:'and'};
  }
  function normalizeRule(rule={}) {
    const result=createRule();
    if (!rule || typeof rule!=='object' || Array.isArray(rule)) return result;
    for (const field of fields) result[field]=scalar(rule[field]);
    for (const field of fields.filter(field=>field!=='context')) result[field]=canonical(optionKeys[field],result[field]);
    result.value=scalar(rule.value);
    result.mode=['satisfies','threshold_eq','threshold_gte','threshold_lte'].includes(rule.mode)?rule.mode:'satisfies';
    result.connector=String(rule.connector||'and').toLowerCase()==='or'?'or':'and';
    return result;
  }
  function ruleIsActive(rule) {
    return !!rule && ([...fields,'value'].some(field=>nonempty(rule[field])));
  }
  function ruleGroups(rules=[]) {
    const groups=[];
    for (const [index,input] of (Array.isArray(rules)?rules:[]).entries()) {
      const rule=normalizeRule(input);
      if (!ruleIsActive(rule)) continue;
      if (!groups.length || rule.connector==='or') groups.push([]);
      groups.at(-1).push({rule,index});
    }
    return groups;
  }
  function ruleExpressionSummary(rules=[]) {
    const groups=ruleGroups(rules);
    return groups.length ? groups.map(group=>{
      const text=group.map(item=>String(item.index+1)).join(' UND ');
      return group.length>1 && groups.length>1 ? '('+text+')' : text;
    }).join(' ODER ') : 'Noch keine Bedingung ausgewählt';
  }
  function animalIds(input={}) {
    const raw=[...(input.animal_types||[]),...(input.animal_labels||[])];
    for (const a of input.animals||[]) raw.push(a.id,a.label);
    return [...new Set(raw.filter(Boolean).map(value=>canonical('animals',value)))];
  }
  function animalAncestors(value,seen=new Set()) {
    const id=canonical('animals',value);
    if (seen.has(id)) return seen;
    seen.add(id);
    for (const parent of maps.animals?.byId.get(id)?.parents || []) animalAncestors(parent,seen);
    // Backward-compatible hierarchy for a V6 catalogue without the new vocabulary.
    const fallback={carp:'fish',tench:'fish',mother_sheep:'sheep',mother_goat:'goat',dairy_cow:'cattle',suckler_cow:'cattle'};
    if (fallback[id]) animalAncestors(fallback[id],seen);
    return seen;
  }
  function animalMatches(input,animal) {
    if (!animal) return true;
    const target=canonical('animals',animal);
    return animalIds(input).some(id=>animalAncestors(id).has(target));
  }
  function appliesTo(record,measure) {
    const full=String(measure.code||'');
    const codes=[...new Set(full.match(/[A-Za-z]*\d+[A-Za-z]?/g)||[full].filter(Boolean))];
    const apply=record.raw.applies_to || {};
    if(apply.measure_ids?.length&&!apply.measure_ids.includes(measure.id)||apply.excluded_measure_ids?.includes(measure.id))return false;
    if(record.relatedRaw&&!appliesTo({raw:record.relatedRaw},measure))return false;
    const yes=apply.measure_codes,no=apply.excluded_measure_codes;
    return (!yes?.length || yes.includes(full) || codes.some(code=>yes.includes(code))) &&
      (!no?.length || !(no.includes(full) || (codes.length && codes.every(code=>no.includes(code)))));
  }
  function makeRecord(req,fact,facet=null) {
    const raw={...(fact||{}),...(facet||{})};
    // A numeric facet carries its own range, but context/roles belong to that fact.
    raw.applies_to=fact?.applies_to || facet?.applies_to;
    raw.modality=facet?.modality || fact?.modality || '';
    raw.dimension=canonical('dimensions',facet?.dimension || fact?.dimension || fact?.kind || '');
    raw.unit=canonical('units',facet?.unit || fact?.unit || '');
    raw.animal_types=[...new Set([...(fact?.animal_types||[]),...(facet?.animal_types||[])])];
    raw.animal_labels=[...new Set([...(fact?.animal_labels||[]),...(facet?.animal_labels||[])])];
    const texts=[fact?.subject?.label,typeof facet?.subject==='string'?facet.subject:facet?.subject?.label,fact?.context,facet?.context].filter(value=>typeof value==='string'&&value.trim());
    const subjectModel=fact?.subject?.normalized || facet?.subject_model || {};
    const indexed=searchLookup.fact(req.id,fact?.id||facet?.fact_id);
    const knownValues=(group,values)=>[...new Set(values.filter(value=>typeof value==='string').map(value=>canonical(group,value)).filter(value=>maps[group]?.byId.has(value)))];
    const temporal=fact?.temporal||{},scope=fact?.scope||{};
    const positions=[];
    for(const position of indexed?.rule_positions||[]){
      if(position.branch==='condition')positions.push('condition');
      if(position.branch==='then')positions.push('consequent');
      if(position.branch==='body'||position.branch==='args')positions.push('body');
      if(position.branch==='exception')positions.push('exception');
      if(position.alternative)positions.push('alternative');
      if(position.negated)positions.push('negated');
    }
    if(fact?.modality==='exception')positions.push('exception');
    return {req,raw,kind:fact?.kind || (raw.dimension==='date'?'date':'quantity'),
      dimensions:[...new Set([raw.dimension,...(['action','category'].includes(fact?.kind)?[fact.kind]:[])].filter(Boolean))],
      unit:raw.unit,modality:raw.modality,animals:animalIds(raw),
      texts:[...new Set(texts)],displayTexts:[...new Set(texts.map(text=>subjectModel.display_label && text===fact?.subject?.label?subjectModel.display_label:text))],
      normalizedTexts:[...new Set([...texts,...(subjectModel.display_label?[subjectModel.display_label]:[])].map(norm))],
      model:subjectModel,topic:subjectModel.topic || 'other',
      events:indexed?indexed.events||[]:knownValues('events',['event','anchor','relative_to','start_event','end_event','reference_event','deadline_event'].map(key=>temporal[key])),
      bases:indexed?indexed.bases||[]:knownValues('bases',['area_basis','basis','reference_area','denominator'].map(key=>scope[key])),
      mapping:indexed?.mapping_status||subjectModel.mapping_status||'',
      positions:[...new Set(positions.length?positions:['statement'])],
      numeric:raw.value!=null && !!raw.unit,
      pseudo:false};
  }
  function animalRecord(req,input,measurePseudo=false) {
    const animals=animalIds(input);
    return animals.length?{req,raw:{dimension:'animal_count',unit:'head'},kind:'quantity',dimensions:['animal_count'],unit:'head',modality:'',animals,texts:[],normalizedTexts:[],model:{},topic:'',numeric:false,pseudo:true,measurePseudo}:null;
  }
  function requirementRecords(req) {
    if (requirementCache.has(req)) return requirementCache.get(req);
    const facts=req.structured?.facts||[], facets=req.constraints||[];
    const used=new Set(); const records=[],byId=new Map(facts.map(fact=>[fact.id,fact]));
    for (const fact of facts) {
      const linked=facets.filter(c=>c.fact_id===fact.id);
      // A rejected fact must not re-enter through its compatibility facet.
      linked.forEach(facet=>used.add(facet));
      if(!searchLookup.indexable(req.id,fact.id))continue;
      if (linked.length) for (const facet of linked) records.push(makeRecord(req,fact,facet));
      else records.push(makeRecord(req,fact));
      // A compound action applies independently to every explicitly named
      // subject. The group remains canonical; these are search views of its
      // members, not new facts or implicit cross-products with other actions.
      for(const item of fact.subject?.items||[]){
        if(!item?.id||!item.label)continue;
        records.push(makeRecord(req,{...fact,subject:item,context:item.label}));
      }
      // The build resolves explicit exception edges once. Their role belongs
      // to the exception, not to the main prohibited/required activity.
      const exceptions=searchLookup.active?searchLookup.exceptions(req.id,fact.id):
        fact.exception_status==='documented'?fact.exceptions||[]:[];
      for(const exception of exceptions){
        if(!exception?.id)continue;
        const authored=(fact.exceptions||[]).find(item=>item.id===exception.id);
        const exceptionFact=byId.get(exception.exception_fact_id);
        if(exception.exception_fact_id&&(!exceptionFact||!searchLookup.indexable(req.id,exceptionFact.id)))continue;
        const concept=exception.concept,role=concept?.role;
        const label=[authored?.label||exception.label||exceptionFact?.subject?.label||
          (concept?display(optionKeys[role],concept.id):exception.id),authored?.qualifier||exception.qualifier].filter(Boolean).join(' ');
        const model={topic:fact.subject?.normalized?.topic||'other'};
        if(concept&&['action','material','method'].includes(role))model[role]=concept.id;
        const record=makeRecord(req,{id:fact.id,kind:role==='action'?'action':'category',modality:'exception',
          subject:{id:exception.id,label,normalized:model},context:label,
          conditional:exception.conditional===true,evidence:authored?.evidence||exceptionFact?.evidence,
          applies_to:fact.applies_to});
        record.events=[];record.bases=[];record.positions=['exception'];record.mapping=concept?'mapped':'partial';
        if(exceptionFact)record.relatedRaw=exceptionFact;
        records.push(record);
      }
      // V1 compatibility is read-only. Current V2 catalogues exclusively use
      // the build index above and canonical fact.exceptions.
      if(!searchLookup.active)for(const exception of fact.subject?.normalized?.exceptions||[]){
        if(!exception.action||exceptions.some(item=>item.concept?.role==='action'&&item.concept.id===exception.action))continue;
        const label=display('actions',exception.action);
        const record=makeRecord(req,{id:fact.id,kind:'action',modality:'exception',
          subject:{label,normalized:{topic:fact.subject.normalized.topic,action:exception.action}},applies_to:fact.applies_to});
        record.events=[];record.bases=[];record.positions=['exception'];records.push(record);
      }
      // Only a typed, explicit time-to-action edge may combine a date/period
      // with an action. Sharing an Auflage is never such an edge.
      for(const edge of searchLookup.links(req.id,fact.id)){
        if(edge.relation!=='time_constrains_action'||!['date','duration','frequency'].includes(fact.kind))continue;
        const target=byId.get(edge.target_fact_id);
        if(!target||target.kind!=='action'||!searchLookup.indexable(req.id,target.id))continue;
        for(const subject of target.subject?.items||[target.subject]){
          if(!subject?.normalized?.action)continue;
          for(const facet of linked.length?linked:[null]){
            const record=makeRecord(req,fact,facet);
            // This additional view asks about the explicitly timed activity.
            // The original time fact has its own unchanged record above.
            record.model={...subject.normalized};record.topic=subject.normalized.topic||'other';
            record.relatedRaw=target;
            record.positions=[...new Set([...record.positions,...(searchLookup.fact(req.id,target.id)?.rule_positions||[]).filter(position=>position.alternative).map(()=> 'alternative')])];
            records.push(record);
          }
        }
      }
    }
    for (const facet of facets) if (!used.has(facet)) records.push(makeRecord(req,null,facet));
    const animal=animalRecord(req,req); if (animal) records.push(animal);
    requirementCache.set(req,records); return records;
  }
  function recordsFor(measure) {
    if (measureCache.has(measure)) return measureCache.get(measure);
    const result=[];
    for (const req of measure.requirements||[]) {
      if (req.lifecycle?.status==='superseded') continue;
      for (const record of requirementRecords(req)) if (appliesTo(record,measure)) result.push(record);
    }
    const synthetic={id:measure.id+'-animal-facet',text:measure.title+' · Tierart im Quelltext',source_refs:measure.title_source_refs||[]};
    const animal=animalRecord(synthetic,measure,true); if (animal) result.push(animal);
    measureCache.set(measure,result); return result;
  }
  function contextMatches(record,context) {
    if (!context) return true;
    if (context.startsWith('@exact:')) return record.normalizedTexts.includes(norm(context.slice(7)));
    const query=norm(context);
    return record.normalizedTexts.some(text=>text.includes(query));
  }
  function fieldMatches(record,field,value) {
    if (!nonempty(value)) return true;
    switch (field) {
      case 'modality':return record.modality===value;
      case 'dimension':return record.dimensions.includes(canonical('dimensions',value));
      case 'animal':return record.animals.some(id=>animalAncestors(id).has(canonical('animals',value)));
      case 'unit':return constraintUnit(1,canonical('units',value),record.raw)!=null;
      case 'topic':return record.topic===canonical('topics',value);
      case 'action':case 'object':case 'property':case 'reference':case 'material':case 'method':return record.model[field]===canonical(optionKeys[field],value);
      case 'event':return (record.events||[]).includes(canonical('events',value));
      case 'basis':return (record.bases||[]).includes(canonical('bases',value));
      case 'mapping':return record.mapping===value;
      case 'position':return (record.positions||[]).includes(value);
      case 'context':return contextMatches(record,value);
      default:return true;
    }
  }
  function recordMatches(record,rule) {
    if (!fields.every(field=>fieldMatches(record,field,rule[field]))) return false;
    if (!nonempty(rule.value)) return true;
    return !record.pseudo && record.numeric && valueSatisfies(record.raw,rule.value,canonical('units',rule.unit)||record.unit,rule.mode||'satisfies');
  }
  function matchingRequirements(measure,input={}) {
    const rule=normalizeRule(input);
    if (!ruleIsActive(rule)) return [];
    const matches=new Map(),fallback=[];
    for (const record of recordsFor(measure)) {
      if (!recordMatches(record,rule)) continue;
      if (record.measurePseudo) fallback.push({...record.req,text:record.req.text+': '+display('animals',rule.animal||record.animals[0]),source_refs:measure.animal_source_refs?.[rule.animal]||record.req.source_refs});
      else matches.set(record.req.id,record.req);
    }
    return matches.size?[...matches.values()]:fallback;
  }
  function compileRuleMatcher(rules=[]) {
    const groups=ruleGroups(rules);
    if (!groups.length) return ()=>true;
    const compiled=groups.map(group=>group.map(({rule})=>{
      const cache=new WeakMap();
      return record=>{
        if (!cache.has(record)) cache.set(record,recordMatches(record,rule));
        return cache.get(record);
      };
    }));
    return measure=>{
      const records=recordsFor(measure);
      return compiled.some(group=>group.every(match=>records.some(match)));
    };
  }
  function measureMatchesRules(measure,rules=[]) {
    return compileRuleMatcher(rules)(measure);
  }
  function fieldValues(record,field) {
    switch (field) {
      case 'modality':return record.modality?[record.modality]:[];
      case 'dimension':return record.dimensions;
      case 'animal':return [...new Set(record.animals.flatMap(id=>[...animalAncestors(id)]))];
      case 'unit':return record.unit?[record.unit]:[];
      case 'topic':return record.topic?[record.topic]:[];
      case 'action':case 'object':case 'property':case 'reference':case 'material':case 'method':return record.model[field]?[record.model[field]]:[];
      case 'event':return record.events||[];
      case 'basis':return record.bases||[];
      case 'mapping':return record.mapping?[record.mapping]:[];
      case 'position':return record.positions||[];
      case 'context':return (record.displayTexts||record.texts).map(text=>'@exact:'+text);
      default:return [];
    }
  }
  function makeOptions(records,field) {
    const key=optionKeys[field], unique=new Map();
    for (const record of records) for (const value of fieldValues(record,field)) {
      const label=field==='context'?value.slice(7):display(key,value);
      const identity=field==='context'?norm(label):canonical(key,value);
      if (!unique.has(identity)) {
        const concept=subjectConcept(field,identity);
        unique.set(identity,{value:field==='context'?'@exact:'+label:identity,label,count:0,
          definition:concept?.definition||'',scope_note:concept?.scope_note||'',aliases:concept?.aliases||[]});
      }
      unique.get(identity).count++;
    }
    return [...unique.values()].sort((a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  }
  function allRecords(measures,catalogue) {
    if (catalogue?.vocabularies) configureFilterVocabulary(catalogue.vocabularies);
    if(catalogue)configureFactSearch(catalogue.fact_search_index);
    const seen=new Set(), records=[];
    for (const measure of measures||[]) for (const record of recordsFor(measure)) {
      if (!seen.has(record)) {seen.add(record);records.push(record);}
    }
    return records;
  }
  function ruleOptions(measures,input={},catalogue) {
    let remaining=allRecords(measures,catalogue);
    const rule=normalizeRule(input), result={};
    // Each field is constrained only by preceding selections, so a user can
    // change an earlier decision without being locked into a downstream value.
    for (const field of fields) {
      result[optionKeys[field]]=makeOptions(remaining,field);
      if (nonempty(rule[field])) remaining=remaining.filter(record=>fieldMatches(record,field,rule[field]));
    }
    return result;
  }
  function sanitizeRule(input,measures,changedField='',catalogue) {
    let remaining=allRecords(measures,catalogue);
    const result=normalizeRule(input);
    const changed=fields.indexOf(changedField);
    for (const [index,field] of fields.entries()) {
      if (!nonempty(result[field])) continue;
      const next=remaining.filter(record=>fieldMatches(record,field,result[field]));
      if (!next.length && (changed<0 || index>changed)) result[field]='';
      else remaining=next;
    }
    return result;
  }
  function normalizedSubjectParts(fact) {
    const model=fact?.subject?.normalized||fact?.subject_model;
    if (!model) return [];
    const result=[];
    for (const [key,title,group] of [['topic','Bezug','topics'],['action','Tätigkeit','actions'],['object','Gegenstand','objects'],['property','Eigenschaft','properties'],['reference','Bezugspunkt','references'],['material','Material','materials'],['method','Verfahren','methods']]) {
      if (model[key]) result.push({label:title,value:display(group,model[key]),id:model[key],definition:subjectConcept(group,model[key])?.definition||'',scope_note:subjectConcept(group,model[key])?.scope_note||''});
    }
    if (model.aggregation) result.push({label:'Zusammenfassung',value:{mean:'Durchschnitt',annual_average:'Jahresdurchschnitt'}[model.aggregation]||model.aggregation});
    for (const q of model.qualifiers||[]) {
      const ops={lte:'höchstens',lt:'weniger als',gte:'mindestens',gt:'mehr als',eq:'genau',between:'zwischen'};
      const number=value=>new Intl.NumberFormat('de-DE').format(value);
      const text=q.operator==='between'?number(q.value)+' bis '+number(q.max_value):[ops[q.operator],number(q.value)].filter(Boolean).join(' ');
      result.push({label:{assessment_distance:'Messbereich',measurement_height:'Messhöhe',spatial_distance:'Abstand',distance_band:'Abstandszone'}[q.role]||'Räumliche Eingrenzung',value:text+' '+display('units',q.unit)+(q.reference?' · '+display('references',q.reference):'')});
    }
    for (const exception of fact?.exceptions||[]) {
      if(!exception.concept)continue;
      const {role,id}=exception.concept,group=optionKeys[role];
      result.push({label:'Ausnahme · '+({action:'Tätigkeit',material:'Material',method:'Verfahren'}[role]||'Bezug'),value:display(group,id),id,
        definition:subjectConcept(group,id)?.definition||'',scope_note:exception.conditional?'Zusätzliche Bedingung; siehe den gebundenen Quellenbeleg.':''});
    }
    if(model.version!=='2')for (const exception of model.exceptions||[]) if (exception.action) result.push({label:'Ausgenommene Tätigkeit',value:display('actions',exception.action)});
    if(model.mapping_status)result.push({label:'Begriffszuordnung',value:mappingLabels[model.mapping_status]||model.mapping_status,
      definition:'Beschreibt die Zuordnung zu kontrollierten Begriffen. Quellenprüfung und menschliche Freigabe werden separat dokumentiert.'});
    return result;
  }
  configureFilterVocabulary();
  return {configureFilterVocabulary,configureFactSearch,factSearchStatus,subjectConcept,searchSubjectConcepts,filterOptionLabel,createRule,normalizeRule,ruleIsActive,ruleExpressionSummary,ruleGroups,animalMatches,matchingRequirements,measureMatchesRules,compileRuleMatcher,ruleOptions,sanitizeRule,normalizedSubjectParts};
}
