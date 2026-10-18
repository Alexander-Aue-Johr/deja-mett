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
  const fields = ['modality','dimension','animal','unit','topic','action','object','context'];
  const optionKeys = {modality:'modalities',dimension:'dimensions',animal:'animals',unit:'units',topic:'topics',action:'actions',object:'objects',context:'contexts'};
  let vocabulary = {}, signature = null;
  let maps = {}, requirementCache = new WeakMap(), measureCache = new WeakMap();
  const nonempty = value => value !== '' && value != null;
  const scalar = value => ['string','number'].includes(typeof value) ? String(value) : '';
  function rows(key) { return maps[key]?.rows || []; }
  function makeMap(items) {
    const byId = new Map(), aliases = new Map();
    for (const row of items || []) {
      byId.set(row.id,row);
      for (const alias of [row.id,row.label,...(row.aliases || [])]) aliases.set(norm(alias),row.id);
    }
    return {rows:[...byId.values()],byId,aliases};
  }
  function configureFilterVocabulary(vocab = {}) {
    if (!vocab.filter_vocabulary && vocabulary.filter_vocabulary) return;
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
      references:makeMap(vocab.subject_model?.references || [])
    };
    for (const [key,target] of [['dimensions',labels.dimensions],['animals',labels.animals],['units',labels.units]]) {
      for (const item of rows(key)) for (const alias of [item.id,...(item.aliases||[])]) target[alias]=item.label;
    }
    requirementCache = new WeakMap(); measureCache = new WeakMap();
  }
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
  function createRule() {
    return {modality:'',dimension:'',animal:'',unit:'',topic:'',action:'',object:'',context:'',value:'',mode:'satisfies',connector:'and'};
  }
  function normalizeRule(rule={}) {
    const result=createRule();
    if (!rule || typeof rule!=='object' || Array.isArray(rule)) return result;
    for (const field of fields) result[field]=scalar(rule[field]);
    for (const [field,key] of [['dimension','dimensions'],['animal','animals'],['unit','units']]) result[field]=canonical(key,result[field]);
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
    return {req,raw,kind:fact?.kind || (raw.dimension==='date'?'date':'quantity'),
      dimensions:[...new Set([raw.dimension,...(['action','category'].includes(fact?.kind)?[fact.kind]:[])].filter(Boolean))],
      unit:raw.unit,modality:raw.modality,animals:animalIds(raw),
      texts:[...new Set(texts)],displayTexts:[...new Set(texts.map(text=>subjectModel.display_label && text===fact?.subject?.label?subjectModel.display_label:text))],
      normalizedTexts:[...new Set([...texts,...(subjectModel.display_label?[subjectModel.display_label]:[])].map(norm))],
      model:subjectModel,topic:subjectModel.topic || 'other',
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
    const used=new Set(); const records=[];
    for (const fact of facts) {
      const linked=facets.filter(c=>c.fact_id===fact.id);
      if (linked.length) for (const facet of linked) { used.add(facet); records.push(makeRecord(req,fact,facet)); }
      else records.push(makeRecord(req,fact));
      // A compound action applies independently to every explicitly named
      // subject. The group remains canonical; these are search views of its
      // members, not new facts or implicit cross-products with other actions.
      for(const item of fact.subject?.items||[]){
        if(!item?.id||!item.label)continue;
        records.push(makeRecord(req,{...fact,subject:item,context:item.label}));
      }
      // A documented material exception is not promoted to an unconditional
      // permission. Generic condition filters can still locate its own label.
      if(fact.exception_status==='documented')for(const exception of fact.exceptions||[]){
        if(!exception?.id||!exception.label)continue;
        const label=[exception.label,exception.qualifier].filter(Boolean).join(' ');
        records.push(makeRecord(req,{id:fact.id,kind:'category',modality:'exception',
          subject:{id:exception.id,label,normalized:{topic:fact.subject?.normalized?.topic||'other'}},
          context:label,conditional:exception.conditional===true,evidence:exception.evidence,
          applies_to:fact.applies_to}));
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
      case 'topic':return record.topic===value;
      case 'action':return record.model.action===value;
      case 'object':return record.model.object===value;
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
      case 'action':return record.model.action?[record.model.action]:[];
      case 'object':return record.model.object?[record.model.object]:[];
      case 'context':return (record.displayTexts||record.texts).map(text=>'@exact:'+text);
      default:return [];
    }
  }
  function makeOptions(records,field) {
    const key=optionKeys[field], unique=new Map();
    for (const record of records) for (const value of fieldValues(record,field)) {
      const label=field==='context'?value.slice(7):display(key,value);
      const identity=field==='context'?norm(label):canonical(key,value);
      if (!unique.has(identity)) unique.set(identity,{value:field==='context'?'@exact:'+label:identity,label,count:0});
      unique.get(identity).count++;
    }
    return [...unique.values()].sort((a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  }
  function allRecords(measures,catalogue) {
    if (catalogue?.vocabularies) configureFilterVocabulary(catalogue.vocabularies);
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
    for (const [key,title,group] of [['topic','Bezug','topics'],['action','Tätigkeit','actions'],['object','Gegenstand','objects'],['property','Eigenschaft','properties'],['reference','Bezugspunkt','references']]) {
      if (model[key]) result.push({label:title,value:display(group,model[key])});
    }
    if (model.aggregation) result.push({label:'Zusammenfassung',value:{mean:'Durchschnitt',annual_average:'Jahresdurchschnitt'}[model.aggregation]||model.aggregation});
    for (const q of model.qualifiers||[]) {
      const ops={lte:'höchstens',lt:'weniger als',gte:'mindestens',gt:'mehr als',eq:'genau',between:'zwischen'};
      const number=value=>new Intl.NumberFormat('de-DE').format(value);
      const text=q.operator==='between'?number(q.value)+' bis '+number(q.max_value):[ops[q.operator],number(q.value)].filter(Boolean).join(' ');
      result.push({label:{assessment_distance:'Messbereich',measurement_height:'Messhöhe',spatial_distance:'Abstand',distance_band:'Abstandszone'}[q.role]||'Räumliche Eingrenzung',value:text+' '+display('units',q.unit)+(q.reference?' · '+display('references',q.reference):'')});
    }
    for (const exception of model.exceptions||[]) if (exception.action) result.push({label:'Ausgenommene Tätigkeit',value:display('actions',exception.action)});
    return result;
  }
  configureFilterVocabulary();
  return {configureFilterVocabulary,filterOptionLabel,createRule,normalizeRule,ruleIsActive,ruleExpressionSummary,ruleGroups,animalMatches,matchingRequirements,measureMatchesRules,compileRuleMatcher,ruleOptions,sanitizeRule,normalizedSubjectParts};
}
