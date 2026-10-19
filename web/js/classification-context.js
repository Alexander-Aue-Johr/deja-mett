/** One context per assertion, shared by all four classification systems.
 * Canonical facts and rule trees stay in their original files. The catalogue
 * projection supplies applicability and measure ancestry; taxonomy parents
 * never participate in that derivation.
 */
export const CONTEXT_ORIGIN_LABELS = Object.freeze({
  measure:'Maßnahme selbst',direct_parent:'Direkter Maßnahmen-Parent',ancestor:'Weitere Maßnahmen-Vorfahren',
  shared_rule:'Allgemeine / gemeinsame Vorschrift',linked_source:'Verknüpfte Anlage / Definition',unresolved:'Herkunft oder Anwendbarkeit ungeklärt',
});
export const CONTEXT_ROLE_LABELS = Object.freeze({
  funding_object:'Fördergegenstand',management:'Geregelte Bewirtschaftung / Tätigkeit',stocking_requirement:'Besatz- / Teilnahmevoraussetzung',
  eligible_land_use:'Förderfähige Nutzungsart / Nutzcode',payment_variant:'Optionale Prämien- / Zusatzvariante',calculation:'Umrechnung / Berechnung',
  input_origin:'Herkunft eines Betriebsmittels',conservation_target:'Naturschutz-Zielart / Nutznießer',definition:'Definition / Beispiel',
  incidental:'Beiläufige Erwähnung',other:'Sonstiger / ungeklärter Bezug',
});
export const CONTEXT_MEANING_LABELS = Object.freeze({
  obligation:'Vorgeschrieben',permission:'Ausdrücklich erlaubt',prohibition:'Verboten',condition:'Voraussetzung',
  consequence:'Regelfolge',definition:'Definierend beschrieben',exception:'Ausnahme',eligibility:'Förderfähig',
  eligibility_exclusion:'Von der Förderung ausgeschlossen',description:'Beschreibend erwähnt',example:'Beispiel',
  not_excluded:'Lediglich nicht ausgeschlossen',
});
export const CONTEXT_SCOPE_LABELS = Object.freeze({
  measure:'Gesamte Maßnahme',branch:'Betriebszweig',plot:'Einzelfläche / Schlag',variant:'Bestimmte Variante',
  land_use:'Einzelne Nutzungsart / Nutzcode',option:'Zusatzoption',general:'Allgemeiner Regelungsbereich',unknown:'Geltungsbereich ungeklärt',
});
export const CONTEXT_POSITION_LABELS = Object.freeze({
  requirement:'Gesamte Auflage',fact:'Bestimmter Teilfakt',alternative:'Bewirtschaftungsalternative',condition:'Bedingung',exception:'Ausnahme',
});
export const CONTEXT_APPLICABILITY_LABELS = Object.freeze({
  applicable:'Formal anwendbar',conditional:'Anwendbar bei genannter Bedingung',not_applicable:'Nicht anwendbar',unresolved:'Anwendbarkeit ungeklärt',
});
export const CONTEXT_EVIDENCE_LABELS = Object.freeze({
  explicit_mention:'Ausdrücklich in der Quelle genannt',verified_synonym:'Geprüftes Synonym',justified_inference:'Fachlich begründete Ableitung',
  linked_context:'Verknüpfter Quellenkontext',uncertain_mapping:'Unsichere / offene Abbildung',
});
export const CONTEXT_MAPPING_LABELS = Object.freeze({
  exact:'Klasse durch Quellenbeleg gedeckt',qualified:'Eingeschränkte Abbildung',unmapped:'Keine passende Klasse',open:'Taxonomische Zuordnung offen',
});
export const CONTEXT_SOURCE_REVIEW_LABELS = Object.freeze({
  unreviewed:'Quellenprüfung offen',retained_excerpt:'Gespeicherter Quellenauszug geprüft',pdf_text:'PDF-Text geprüft',
  pdf_text_and_layout:'PDF-Text und Layout geprüft',missing:'Original-PDF fehlt für diese Prüfung',unreadable:'Originalquelle nicht lesbar',
});
export const CONTEXT_TAXONOMY_REVIEW_LABELS = Object.freeze({
  unreviewed:'Taxonomische Passung ungeprüft',machine_reviewed:'Taxonomische Passung maschinell geprüft',human_reviewed:'Taxonomische Passung menschlich geprüft',open:'Taxonomische Passung offen',
});
export const CONTEXT_HUMAN_REVIEW_LABELS = Object.freeze({
  not_reviewed:'Nicht menschlich freigegeben',approved:'Menschlich freigegeben',rejected:'Menschlich abgelehnt',
});
export const CONTEXT_DISPLAY_GROUP_LABELS = Object.freeze({
  characteristic:'Prägende Zuordnungen',land_use:'Nutzungsarten / Nutzcodes',optional:'Optionale Varianten',calculation:'Berechnungsbezüge',
  input_origin:'Betriebsmittelherkunft',conservation:'Naturschutzbezüge',other:'Weitere Regeln / Erwähnungen',unresolved:'Offene / unsichere Zuordnungen',
});
export const CONTEXT_FACET_DEFINITIONS = Object.freeze([
  ['contextOrigin','Herkunft','origin',CONTEXT_ORIGIN_LABELS],
  ['contextRole','Fachliche Rolle','role',CONTEXT_ROLE_LABELS],
  ['contextMeaning','Bedeutung der Aussage','meaning',CONTEXT_MEANING_LABELS],
  ['contextScope','Fachlicher Geltungsbereich','scope',CONTEXT_SCOPE_LABELS],
  ['contextPosition','Position im Regelzusammenhang','position',CONTEXT_POSITION_LABELS],
  ['contextApplicability','Anwendbarkeit','applicability',CONTEXT_APPLICABILITY_LABELS],
  ['contextEvidence','Evidenz','evidence_kind',CONTEXT_EVIDENCE_LABELS],
  ['contextMapping','Taxonomische Abbildung','mapping_status',CONTEXT_MAPPING_LABELS],
  ['contextSourceReview','Quellenprüfung','review.source',CONTEXT_SOURCE_REVIEW_LABELS],
  ['contextTaxonomyReview','Prüfung der taxonomischen Passung','review.taxonomy',CONTEXT_TAXONOMY_REVIEW_LABELS],
  ['contextHumanReview','Menschliche Freigabe','review.human',CONTEXT_HUMAN_REVIEW_LABELS],
].map(Object.freeze));
export const CONTEXT_FACET_LABELS = Object.freeze({
  ...Object.fromEntries(CONTEXT_FACET_DEFINITIONS.map(([key,label])=>[key,label])),
  contextLandUseCode:'Konkreter Nutzcode',contextConditional:'Bedingter Regelzusammenhang',contextMention:'Genannter Begriff',contextBasis:'Bezugsfläche / Berechnungsbasis',
});
// Read old bookmarks/imports once into the shared vocabulary. No second model
// is written and no animal-specific facet is offered in the current controls.
export const LEGACY_CONTEXT_FACETS = Object.freeze({
  animalRole:'contextRole',animalMeaning:'contextMeaning',animalScope:'contextScope',animalApplicability:'contextOrigin',
  animalEvidence:'contextEvidence',animalMapping:'contextMapping',animalReview:'contextTaxonomyReview',
  animalConditional:'contextConditional',animalMention:'contextMention',animalBasis:'contextBasis',
});
export function contextFacetValue(key,value){
  if(key==='animalRole'&&value==='husbandry')return 'funding_object';
  if(key==='animalScope'&&['shared','appendix'].includes(value))return 'general';
  if(key==='animalApplicability')return {direct:'measure',parent:'direct_parent',common:'shared_rule',shared:'shared_rule'}[value]||value;
  return value;
}
const known=(labels,value,fallback)=>Object.hasOwn(labels,value)?value:fallback;
const compact=values=>[...new Set(values.filter(Boolean))];
const legacyRole=value=>value==='husbandry'?'funding_object':value;
const legacyScope=value=>['shared','appendix'].includes(value)?'general':value;

/** Conservative reader for an older export; normal builds use the projection.
 * A heading labelled "parent" is insufficient to invent a parent measure.
 */
export function resolveClassificationContext(assertion,requirement,facts,measure,projection){
  const authored=assertion.context||assertion.animal_context||{},legacy=!assertion.context&&!!assertion.animal_context;
  const assignment=requirement&&measure.requirementScopes?.get(requirement.id);
  const contexts=assertion.rule_context||[],fact=facts[0];
  const origin=assignment?({direct:'measure',parent:assignment.parent_measure_id?'direct_parent':'shared_rule',common:'shared_rule',shared:'shared_rule'}[assignment.scope]||'unresolved'):
    !requirement&&(assertion.relation==='main_assignment'||assertion.relation==='measure_reference')?'measure':'unresolved';
  const conditional=typeof authored.conditional==='boolean'?authored.conditional:contexts.some(c=>c.alternative||['condition','exception','then'].includes(c.branch));
  const positions=compact(contexts.map(c=>c.branch==='exception'?'exception':c.branch==='condition'?'condition':c.alternative&&(!authored.position||authored.position==='alternative')?'alternative':null));
  if(authored.position)positions.push(authored.position);
  if(authored.meaning==='exception')positions.push('exception');
  if(!positions.length)positions.push(fact?'fact':'requirement');
  positions.sort((a,b)=>['exception','condition','alternative','fact','requirement'].indexOf(a)-['exception','condition','alternative','fact','requirement'].indexOf(b));
  const position=positions[0];
  const context={...authored,
    role:known(CONTEXT_ROLE_LABELS,legacyRole(authored.role),'other'),
    meaning:known(CONTEXT_MEANING_LABELS,authored.meaning||fact?.modality,'description'),
    scope:known(CONTEXT_SCOPE_LABELS,legacyScope(authored.scope),'general'),
    evidence_kind:known(CONTEXT_EVIDENCE_LABELS,authored.evidence_kind,'uncertain_mapping'),
    mapping_status:known(CONTEXT_MAPPING_LABELS,authored.mapping_status,'open'),
    origin:authored.source_kind==='linked_source'?'linked_source':origin,
    applicability:known(CONTEXT_APPLICABILITY_LABELS,authored.applicability,origin==='unresolved'?'unresolved':conditional?'conditional':'applicable'),
    position,positions:compact(positions),conditional,land_use_codes:[],
    ...(assignment?.parent_measure_id?{origin_measure_id:assignment.parent_measure_id,inheritance_path:[measure.id,assignment.parent_measure_id]}:{}),
    review:{source:legacy?'retained_excerpt':'unreviewed',taxonomy:legacy?known(CONTEXT_TAXONOMY_REVIEW_LABELS,authored.review_status,'unreviewed'):'unreviewed',human:'not_reviewed',...authored.review},
    ...(projection||{}),
  };
  // Projection overrides only derived values. It cannot invent human approval.
  context.review={source:legacy?'retained_excerpt':'unreviewed',taxonomy:legacy?known(CONTEXT_TAXONOMY_REVIEW_LABELS,authored.review_status,'unreviewed'):'unreviewed',human:'not_reviewed',...authored.review};
  if(!projection?.display_group){
    const unresolved=context.applicability==='unresolved'||['open','unmapped'].includes(context.mapping_status)||context.evidence_kind==='uncertain_mapping'||['missing','unreadable'].includes(context.review.source);
    const defining=['funding_object','management','stocking_requirement'].includes(context.role)&&
      (['obligation','condition','eligibility'].includes(context.meaning)||context.role==='funding_object'&&['description','definition'].includes(context.meaning)||context.position==='alternative');
    context.display_group=unresolved?'unresolved':defining?'characteristic':({eligible_land_use:'land_use',payment_variant:'optional',calculation:'calculation',input_origin:'input_origin',conservation_target:'conservation'}[context.role]||'other');
    context.characterizing=defining&&!unresolved;
    context.default_visible=context.characterizing&&['measure','direct_parent'].includes(context.origin)&&['applicable','conditional'].includes(context.applicability);
  }
  return context;
}

export function classificationContextText(context,{short=false}={}){
  if(!context)return '';
  return compact([CONTEXT_ROLE_LABELS[context.role],CONTEXT_MEANING_LABELS[context.meaning],
    context.position==='alternative'?'Alternative':context.position==='condition'?'Bedingung':context.position==='exception'?'Ausnahme':'',
    !short&&CONTEXT_SCOPE_LABELS[context.scope],!short&&CONTEXT_ORIGIN_LABELS[context.origin],
    !short&&context.applicability!=='applicable'&&CONTEXT_APPLICABILITY_LABELS[context.applicability],
    ...(context.land_use_codes||[]).map(code=>'Nutzcode '+(typeof code==='object'?code.code||code.value||code.id:code)),
  ]).join(' · ');
}

export function withClassificationContext(record,assertion,requirement,facts,measure,projection,norm){
  const context=resolveClassificationContext(assertion,requirement,facts,measure,projection),values=new Map(record._values);
  const add=(key,value,label)=>{if(value==null||value===''||!label)return;if(!values.has(key))values.set(key,new Map());values.get(key).set(String(value),{value:String(value),label});};
  for(const [key,,path,labels]of CONTEXT_FACET_DEFINITIONS){
    const value=path.split('.').reduce((entry,part)=>entry?.[part],context);add(key,value,labels[value]||'Unbekannter Wert');
  }
  for(const position of context.positions||[])add('contextPosition',position,CONTEXT_POSITION_LABELS[position]);
  add('contextConditional',context.conditional?'conditional':'unconditional',context.conditional?'Bedingt / Alternative':'Kein zusätzlicher Bedingungsbezug erfasst');
  if(context.mention)add('contextMention',norm(context.mention),context.mention);
  for(const code of context.land_use_codes||[]){const value=typeof code==='object'?code.code||code.value||code.id:code;add('contextLandUseCode',value,'Nutzcode '+value);}
  const bases={operation:'Betrieb',farm:'Betrieb',whole_farm:'Gesamtbetrieb',main_fodder_area:'Hauptfutterfläche',permanent_grassland:'Dauergrünland',grassland:'Grünland',plot:'Einzelfläche',measure_area:'Maßnahmenfläche',agricultural_area:'Landwirtschaftliche Fläche',eligible_area:'Förderfähige Fläche'};
  for(const fact of facts)for(const key of ['area_basis','reference_area','assessment_scope']){const value=fact.scope?.[key];if(typeof value==='string')add('contextBasis',value,bases[value]||value);}
  const contextText=classificationContextText(context);
  return {...record,context,contextText,_values:values,
    ...(record.scheme==='eurostat_animals'?{animalContext:context}:{}),
    facets:[...Object.keys(CONTEXT_FACET_LABELS).filter(key=>values.has(key)).map(key=>({key,label:CONTEXT_FACET_LABELS[key],values:[...values.get(key).values()]})),...(record.facets||[]).filter(f=>!CONTEXT_FACET_LABELS[f.key])],
  };
}

/** Mark all nonpositive or restricted statements, even when deliberately shown. */
export function classificationContextMarkers(record){
  const c=record.context||{},markers=[];
  if(c.origin==='direct_parent')markers.push({kind:'parent',label:'Parent'});
  else if(c.origin==='ancestor')markers.push({kind:'ancestor',label:'Vorfahr'});
  else if(c.origin==='shared_rule')markers.push({kind:'shared',label:'Gemeinsam'});
  else if(c.origin==='linked_source')markers.push({kind:'linked',label:'Anlage'});
  if(c.position==='alternative'||c.marker==='alternative')markers.push({kind:'alternative',label:'Alternative'});
  if(c.meaning==='prohibition'||c.marker==='prohibition')markers.push({kind:'prohibition',label:'Verbot'});
  if(c.meaning==='eligibility_exclusion')markers.push({kind:'prohibition',label:'Förderausschluss'});
  if(c.meaning==='exception'||c.position==='exception')markers.push({kind:'exception',label:'Ausnahme'});
  if(c.meaning==='not_excluded')markers.push({kind:'uncertain',label:'Nur nicht ausgeschlossen'});
  if(c.meaning==='permission'&&c.position!=='alternative')markers.push({kind:'permission',label:'Erlaubnis'});
  if(c.role==='conservation_target')markers.push({kind:'conservation',label:'Naturschutz'});
  if(c.role==='eligible_land_use')markers.push({kind:'land_use',label:'Nutzcode-Option'});
  if(c.role==='payment_variant')markers.push({kind:'optional',label:'Option'});
  if(c.role==='calculation')markers.push({kind:'calculation',label:'Berechnung'});
  if(c.role==='input_origin')markers.push({kind:'input_origin',label:'Betriebsmittel'});
  if(c.mapping_status==='qualified')markers.push({kind:'qualified',label:'Teilbezug'});
  if(c.applicability==='conditional'&&!['alternative','exception'].includes(c.position))markers.push({kind:'conditional',label:'Bedingt'});
  if(c.applicability==='not_applicable')markers.push({kind:'prohibition',label:'Nicht anwendbar'});
  if(c.origin==='unresolved'||c.applicability==='unresolved'||c.display_group==='unresolved')markers.push({kind:'uncertain',label:'Offen'});
  return markers;
}

export function classificationEvidenceTooltip(record,measureLookup){
  const c=record.context||{},parts=[record.contextText||classificationContextText(c)];
  if(c.origin_measure_id){const origin=measureLookup?.get(c.origin_measure_id);parts.push('Ursprungsmaßnahme: '+(origin?[origin.code,origin.title].filter(Boolean).join(' · '):c.origin_measure_id));}
  if(c.inheritance_path?.length>2)parts.push('Vererbung: '+c.inheritance_path.map(id=>measureLookup?.get(id)?.code||id).join(' → '));
  if(c.default_reason)parts.push(c.default_reason);
  if(c.qualification)parts.push(c.qualification);
  if(c.mapping_status)parts.push(CONTEXT_MAPPING_LABELS[c.mapping_status]);
  parts.push(CONTEXT_SOURCE_REVIEW_LABELS[c.review?.source],CONTEXT_TAXONOMY_REVIEW_LABELS[c.review?.taxonomy],CONTEXT_HUMAN_REVIEW_LABELS[c.review?.human]);
  return parts.filter(Boolean).join(' · ');
}
