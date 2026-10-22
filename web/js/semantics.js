/** Render structured obligations without relying on requirement text or evidence quotes. */
const numberFormat = new Intl.NumberFormat('de-DE', {maximumFractionDigits: 5});
const units = {ha:'ha',ar:'ar',m2:'m²',m3:'m³',m:'m',cm:'cm',mm:'mm',km:'km',head:'Tiere / Stück',animal:'Tiere',count:'Stück',tree:'Bäume',gv:'GV',rgv:'RGV',percent:'%',day:'Tage',week:'Wochen',month:'Monate',year:'Jahre',hour:'Stunden',minute:'Minuten',kg:'kg',t:'t','kg/ha':'kg/ha','kgN/ha':'kg N/ha','t/ha':'t/ha','gv/ha':'GV/ha','rgv/ha':'RGV/ha','head/ha':'Tiere/ha','tree/ha':'Bäume/ha',operation:'Betrieb',event:'Vorgänge',cut:'Schnitte',working_day:'Arbeitstage',EUR:'€',EMZ:'EMZ'};
Object.assign(units, {factor:'Faktor',period:'Perioden',summer:'Sommer',crop_species:'Kulturarten',person:'Personen',calendar_year:'Kalenderjahr',daily_fine_unit:'Tagessätze','kg_P2O5/ha/year':'kg P₂O₅/ha/Jahr','kg_N/ha/year':'kg N/ha/Jahr','kg_N/year':'kg N/Jahr','EUR/year':'€/Jahr','EUR/ha/year':'€/ha/Jahr','EUR/ha':'€/ha'});
Object.assign(units, {'m2/head':'m²/Tier','ha/rgv':'ha/RGV','kg/m2':'kg/m²','head/m2':'Tiere/m²','g/day':'g/Tag',degree:'°','m/1000head':'m/1000 Tiere','100_head':'100 Tiere',species:'Arten'});
Object.assign(units, {V:'V',Volt:'V',litter:'Würfe','mm/day':'mm/Tag',ha_variety:'(ha × Sorte/Art)',workday:'Werktage'});
Object.assign(units, {lvz:'LVZ',percentage_point:'Prozentpunkte',contract:'Vertrag',calendar_week:'Kalenderwoche'});
const roles = {obligation:'Pflicht',prohibition:'Verbot',permission:'Erlaubnis',condition:'Voraussetzung',consequence:'Folge',definition:'Bezug',exception:'Ausnahme'};
const ops = {gte:'mindestens',gt:'mehr als',lte:'höchstens',lt:'weniger als',eq:'genau',between:'zwischen',neq:'ungleich',in:'aus',not_in:'nicht aus'};
const asList = value => value == null ? [] : Array.isArray(value) ? value : [value];
const label = value => value == null ? '' : typeof value === 'object' ? value.label || value.name || value.id || '' : String(value);
let basisLabels = new Map();
/** Use the catalogue's controlled bases while retaining contextual phrase forms below. */
export function configureSemanticVocabulary(vocabularies={}) {
 basisLabels=new Map((vocabularies.subject_model?.bases||[]).map(term=>[term.id,term.label]));
}
function date(value) {const s=String(value ?? ''),p=s.split('-');return /^\d{2}-\d{2}$/.test(s)?`${p[1]}.${p[0]}.`:/^\d{4}-\d{2}-\d{2}$/.test(s)?`${p[2]}.${p[1]}.${p[0]}`:s;}
function amount(value) {return typeof value==='number'?numberFormat.format(value):asList(value).map(concept).join(' / ');}
function unitLabel(unit,value,dative=false) {return (value===1?{person:'Person',calendar_year:'Kalenderjahr',period:'Periode',crop_species:'Kulturart',daily_fine_unit:'Tagessatz',day:'Tag',working_day:'Arbeitstag',workday:'Werktag',week:'Woche',month:'Monat',year:'Jahr',hour:'Stunde',minute:'Minute',event:'Vorgang',cut:'Schnitt',tree:'Baum'}[unit]:dative?{calendar_year:'Kalenderjahren',daily_fine_unit:'Tagessätzen',day:'Tagen',working_day:'Arbeitstagen',workday:'Werktagen',month:'Monaten',year:'Jahren',event:'Vorgängen',cut:'Schnitten',tree:'Bäumen'}[unit]:null)||units[unit]||unit||'';}
function quantity(value,unit,dative=false) {return [amount(value),unitLabel(unit,value,dative)].filter(Boolean).join(' ');}
const conceptLabels = {entire_farm:'gesamter Betrieb',main_fodder_area:'Hauptfutterfläche',permanent_grassland:'Dauergrünland',agricultural_area:'landwirtschaftlich genutzte Fläche',entire_enrolled_plot:'gesamte Verpflichtungsfläche',unmown_enrolled_area:'nicht gemähte Förderfläche',entire_plot_area:'Gesamtfläche des Feldstücks',old_grass_strips_or_patches:'Altgrasstreifen und Altgrasflächen',affected_commitment_year:'im betreffenden Verpflichtungsjahr',commitment_year:'je Verpflichtungsjahr',sowing:'Aussaat',agreed_mowing_date:'vereinbarter Schnittzeitpunkt',preceding_action:'der vorherigen Tätigkeit',following_action:'der nachfolgenden Tätigkeit'};
Object.assign(conceptLabels, {arable_area:'Ackerfläche',eligible_pond_area:'förderfähige Teichfläche',previous_fertilizer_year:'vorangegangenes Düngejahr',commitment_period:'Verpflichtungszeitraum',calendar_year:'Kalenderjahr',separate_species_and_age:'nach Fischart und Altersstufe getrennt',sum_old_crops_and_permitted_substitution:'Summe aus alten Kulturen und zulässigem Ersatz',historical_relevant_baseline:'in dieser historischen Ausgabe geltende Mindestanforderungen',partner:'Partnerunternehmen',linked:'verbundene Unternehmen'});
Object.assign(conceptLabels, {cattle:'Rinder',sheep:'Schafe',annual_average:'Jahresdurchschnitt',event_relative:'bezogen auf den jeweiligen Vorgang',approval_notice_receipt:'Zugang des Bewilligungsbescheids',last_renewal_period_end:'Ende des letzten Erneuerungszeitraums',guideline_expiry:'Außerkrafttreten der Richtlinie',payment:'Zahlung',approval:'Bewilligung',application:'Antragstellung',annual_fish_harvest:'jährliches Abfischen',extension_application:'Verlängerungsantrag',fertilizer_application:'Düngemittelausbringung',fish_stocking:'Fischbesatz',winter_or_spring_planting:'Pflanzung im Winter oder Frühjahr',preceding_renewal_period:'vorangegangener Erneuerungszeitraum',measure_and_farm:'je Maßnahme und Betrieb',per_ha:'je Hektar',per_window:'je Zeitraum',recipient_and_application:'je Empfänger und Antrag'});
Object.assign(conceptLabels, {goat:'Ziegen',horse:'Pferde',donkey:'Esel',fish:'Fische',carp:'Karpfen',tench:'Schleien',water_buffalo:'Wasserbüffel',buffalo:'Wasserbüffel',camel:'Kamelartige',camelid:'Kamelartige',camelids:'Kamelartige',bee:'Bienen',ewe:'Mutterschafe',mother_goat:'Mutterziegen'});
const concept = value => conceptLabels[value] || basisLabels.get(value) || label(value);
function temporalText(temporal={},lookup=new Map()) {
 const result=[];
 if(temporal.year_offset===1)result.push('im Folgejahr');
 else if(temporal.year_offset===-1)result.push('im Vorjahr');
 else if(typeof temporal.year_offset==='number'&&temporal.year_offset!==0)result.push(`${Math.abs(temporal.year_offset)} Jahre ${temporal.year_offset>0?'danach':'davor'}`);
 if(temporal.recurrence)result.push({annual:'jährlich',yearly:'jährlich',monthly:'monatlich',daily:'täglich',once:'einmalig'}[temporal.recurrence]||concept(temporal.recurrence));
 if(temporal.period?.value!=null)result.push('innerhalb von '+quantity(temporal.period.value,temporal.period.unit,true));
 if(temporal.within?.value!=null)result.push('innerhalb von '+quantity(temporal.within.value,temporal.within.unit,true));
 else if(typeof temporal.within==='string')result.push(temporal.within);
 if(temporal.anchor)result.push({commitment_period:'im Verpflichtungszeitraum',calendar_year:'im Kalenderjahr',following_year:'im Folgejahr',operation_year:'im Bewirtschaftungsjahr'}[temporal.anchor]||concept(temporal.anchor));
 if(temporal.period_reference)result.push(concept(temporal.period_reference));
 if(temporal.reference_period)result.push(concept(temporal.reference_period));
 if(temporal.relative_to)result.push(({before:'vor',after:'nach'}[temporal.direction]||'bezogen auf')+' '+concept(temporal.relative_to));
 if(temporal.start_event)result.push('Beginn: '+concept(temporal.start_event));
 if(temporal.end_event)result.push('Ende: '+concept(temporal.end_event));
 if(temporal.wraps_year||temporal.season_crosses_year)result.push('über den Jahreswechsel');
 if(temporal.event)result.push('Vorgang: '+concept(temporal.event));
 if(temporal.reference_event)result.push(({before:'vor',after:'nach',immediately_after:'unmittelbar nach'}[temporal.relation]||'bezogen auf')+' '+concept(temporal.reference_event));
 if(temporal.end_month_day)result.push('Ende: '+(temporal.end_inclusive?'bis einschließlich ':'')+date(temporal.end_month_day));
 if(temporal.non_leap_date)result.push('in Jahren ohne 29. Februar: '+date(temporal.non_leap_date));
 if(temporal.relation==='exception_window')result.push('Zeitraum einer Ausnahme');
 const actions=asList(temporal.related_action_ids).map(id=>label(lookup.get(id)?.subject)).filter(Boolean);
 if(actions.length)result.push('Terminbezug: '+actions.join(' und '));
 if(temporal.aggregation)result.push(concept(temporal.aggregation));
 return [...new Set(result)].join(' · ');
}
function scopeText(fact) {
 const scope=fact.scope||{},parts=[];
 if(scope.entity)parts.push({holding:'Betrieb',operation:'Betrieb',parcel:'Feldstück',field:'Feldstück',measure_area:'Maßnahmenfläche',funded_area:'Förderfläche',area:'Fläche'}[scope.entity]||label(scope.entity));
 if(scope.basis)parts.push(concept(scope.basis));
 if(scope.coverage)parts.push({whole:'gesamte Fläche',full:'gesamte Fläche',partial:'Teilfläche'}[scope.coverage]||label(scope.coverage));
 if(scope.holding)parts.push(concept(scope.holding));
 if(scope.area)parts.push(concept(scope.area));
 if(scope.area_basis)parts.push('Bezugsfläche: '+concept(scope.area_basis));
 if(scope.extent)parts.push('Geltungsbereich: '+concept(scope.extent));
 if(scope.excluded_area_type)parts.push('ausgenommen '+concept(scope.excluded_area_type));
 if(scope.numerator&&scope.denominator)parts.push('Anteil: '+concept(scope.numerator)+' an '+concept(scope.denominator));
 else if(scope.denominator)parts.push('Bezugsgröße: '+concept(scope.denominator));
 if(scope.measure_codes?.length)parts.push(scope.measure_codes.join(', '));
 if(scope.measure_code)parts.push('gilt für '+label(scope.measure_code));
 const named={applies_to:'Bezug',applies_when:'gilt, wenn',contracting_party:'Vertragspartner',action:'Tätigkeit',crop_group:'Kulturgruppe',delivery_form:'Ausbringungsform',extension:'Verlängerung',object:'Gegenstand',organism:'Organismus',property:'Eigenschaft',recipient:'Empfänger',form:'Form',timing:'Zeitpunkt',within:'Zeitraum',role:'Geltung',interpretation:'Einordnung',unresolved:'Offener Bezug',company_type:'Unternehmensart',time_basis:'Zeitbezug',aggregation:'Aggregation',stocking_region:'Besatzregion',age_stage:'Altersstufe',rule_scope:'Regelungsbezug'};
 for(const [key,title] of Object.entries(named))if(scope[key]!=null)parts.push(title+': '+asList(scope[key]).map(concept).join(' / '));
 if(scope.measurement_height?.value!=null)parts.push('Messhöhe: '+quantity(scope.measurement_height.value,scope.measurement_height.unit));
 if(scope.assessment_distance_m!=null)parts.push('Beurteilung über '+quantity(scope.assessment_distance_m,'m'));
 if(scope.reference_period_years!=null)parts.push('Bezugszeitraum: '+quantity(scope.reference_period_years,'year'));
 if(scope.bracket_min_exclusive_ha!=null)parts.push('Flächenstaffel: über '+quantity(scope.bracket_min_exclusive_ha,'ha'));
 else if(scope.bracket_min_ha!=null)parts.push('Flächenstaffel: ab '+quantity(scope.bracket_min_ha,'ha'));
 if(scope.bracket_max_ha!=null)parts.push('Flächenstaffel: bis einschließlich '+quantity(scope.bracket_max_ha,'ha'));
 if(scope.distance_min_m!=null)parts.push('Entfernung: mindestens '+quantity(scope.distance_min_m,'m'));
 if(scope.distance_max_m!=null)parts.push('Entfernung: höchstens '+quantity(scope.distance_max_m,'m'));
 if(scope.not_field_minimum)parts.push('keine Mindestgröße des Feldstücks');
 if(fact.applies_to?.measure_codes?.length)parts.push('gilt für '+fact.applies_to.measure_codes.join(', '));
 if(fact.applies_to?.excluded_measure_codes?.length)parts.push('ausgenommen '+fact.applies_to.excluded_measure_codes.join(', '));
 return [...new Set(parts.filter(Boolean))].join(' · ');
}
function legalBasisText(fact) {
 const bases=asList(fact.legal_basis).map(b=>[
  b.section!=null?'§ '+b.section:'',b.article!=null?'Art. '+b.article:'',b.paragraph!=null?'Abs. '+b.paragraph:'',b.sentence!=null?'Satz '+b.sentence:'',b.number!=null?'Nr. '+b.number:'',b.law||''
 ].filter(Boolean).join(' '));
 return bases.length?'Rechtsbezug: '+bases.join(fact.legal_basis_logic==='any'?' oder ':' und '):'';
}
function factContent(fact,lookup=new Map()) {
 const subjects=asList(fact.subject?.items).map(label).filter(Boolean);
 const subject=subjects.length?subjects.join(' und '):label(fact.subject)||label(fact.context)||'Angabe';
 let detail='';
 if(['required','prohibited','permitted'].includes(fact.operator))detail={required:'erforderlich',prohibited:'nicht zulässig',permitted:'zulässig'}[fact.operator];
 else if(typeof fact.value==='boolean')detail=fact.value?'liegt vor':'liegt nicht vor';
 else if(fact.value!=null){
  const isYear=fact.dimension==='calendar_year';
  const isDate=isYear||fact.kind==='date'||fact.dimension==='date'||fact.unit==='date';
  const a=isDate?date(fact.value):fact.value_label?`${fact.value_label} (${amount(fact.value)})`:amount(fact.value),b=isDate?date(fact.max_value):amount(fact.max_value);
  if(fact.operator==='between')detail=isDate?`vom ${a} bis ${b}`:`zwischen ${a} und ${b}`;
  else detail=fact.kind==='category'&&fact.operator==='eq'?'':(isYear?{gte:'ab',gt:'nach',lte:'bis einschließlich',lt:'vor',eq:'im Jahr'}[fact.operator]:isDate?{gte:'ab',gt:'nach',lte:'bis spätestens',lt:'vor',eq:'am'}[fact.operator]:ops[fact.operator])||ops[fact.operator]||'';
  if(fact.operator!=='between')detail=[detail,a].filter(Boolean).join(' ');
  if(!isDate&&fact.unit)detail+=' '+unitLabel(fact.unit,fact.operator==='between'?fact.max_value:fact.value);
 }
 const action=fact.action||{};
 const target=label(action.target||fact.target),recipient=label(action.recipient||fact.recipient);
 const method=label(action.method||fact.method||fact.communication?.form),actor=label(action.actor||fact.actor);
 const species=asList(fact.animal_labels?.length?fact.animal_labels:fact.animal_types).map(concept);
 const affected=asList(fact.affects_fact_ids).map(id=>label(lookup.get(id)?.subject)).filter(Boolean);
 const exceptions=asList(fact.exceptions).map(exception=>[label(exception),exception.qualifier||'',exception.conditional?'[bedingt; siehe Auflagentext]':''].filter(Boolean).join(' '));
 const modifiers=[target?'Gegenstand: '+target:'',recipient?'Empfänger: '+recipient:'',actor?'Zuständig: '+actor:'',method&&!subject.toLocaleLowerCase('de').includes(method.toLocaleLowerCase('de'))?((fact.communication?.form||['written','oral'].includes(method))?'Form: ':'Verfahren: ')+({written:'schriftlich',oral:'mündlich'}[method]||method):'',species.length?'Tierart: '+species.join(' / '):'',affected.length?'betrifft: '+affected.join(' und '):'',temporalText(fact.temporal,lookup),scopeText(fact),fact.aggregation?concept(fact.aggregation):'',legalBasisText(fact),exceptions.length?'Ausnahmen: '+exceptions.join('; '):'',fact.conditional?'Zusätzliche Bedingung im Auflagentext':''].filter(Boolean);
 return subject+(detail?' – '+detail:'')+(modifiers.length?' ('+modifiers.join('; ')+')':'');
}
export function factText(fact,options={}) {const lookup=options.lookup||new Map((options.structured?.facts||[]).map(f=>[f.id,f]));return (options.includeModality===false?'':(roles[fact.modality]?roles[fact.modality]+': ':''))+factContent(fact,lookup);}
export function astFactIds(node) {
 if(!node||typeof node!=='object')return [];
 if(node.op==='fact')return node.fact_id?[node.fact_id]:[];
 if(node.op==='not')return astFactIds(node.arg);
 return asList(node.args).flatMap(astFactIds);
}
export function ruleFactIds(rule) {return [...new Set(['condition','then','body','exception'].flatMap(k=>astFactIds(rule[k])).concat(asList(rule.args).flatMap(astFactIds)))];}
export function structuredRuleText(rule,structured) {
 const lookup=new Map((structured?.facts||[]).map(f=>[f.id,f]));
 function render(node) {
  if(!node)return '';
  if(node.op==='fact')return lookup.has(node.fact_id)?factContent(lookup.get(node.fact_id),lookup):'Unaufgelöster Faktenverweis';
  if(node.op==='not')return 'NICHT ('+render(node.arg)+')';
  const children=asList(node.args).map(render).filter(Boolean);
  return children.length>1?'('+children.join(node.op==='any'?' ODER ':' UND ')+')':children[0]||'';
 }
 let result;
 if(rule.kind==='if')result=(rule.implication==='necessary_condition'?'Notwendige Bedingung: ':'')+'WENN '+render(rule.condition)+', DANN '+render(rule.then||rule.body)+'.';
 else if(rule.kind==='unless')result=render(rule.body||rule.then)+'; AUSSER WENN '+render(rule.exception||rule.condition)+'.';
 else if(rule.kind==='require')result='Es gilt: '+render(rule.body||rule.then||rule.condition)+'.';
 else if(['all','any'].includes(rule.kind))result=(rule.kind==='all'?'Gemeinsam erforderlich: ':'Mindestens eine Alternative: ')+render(rule.body||{op:rule.kind,args:rule.args||[]})+'.';
 else result=render(rule.body||rule.then||rule.condition)||'Regelstruktur noch unvollständig';
 const unresolved=asList(rule.unresolved_context).map(v=>({authority_rescheduled_deadline:'ein im Einzelfall von der Behörde verschobener Ersatztermin',payment_in_permitted_exception_year:'die Zahlungsvoraussetzungen im zulässigen Ausnahmejahr'}[v]||label(v)));
 return (rule.status==='partial'||rule.evaluation==='requires_context'?'Teilweise modelliert. ':'')+result+(unresolved.length?' Noch im Kontext zu klären: '+unresolved.join('; ')+'.':'');
}
export function requirementStructuredView(requirement) {
 const structured=requirement.structured||{},facts=structured.facts||[];
 const byId=new Map(facts.map(f=>[f.id,f]));
 return {
  status:structured.status||'unstructured',partial:structured.status!=='curated'||(structured.residual_spans||[]).length>0||(structured.rules||[]).some(r=>r.status==='partial'||r.evaluation==='requires_context'),
  facts:facts.map(f=>({...f,label:factText(f,{lookup:byId}),source_refs:[...new Set([...(f.evidence?.source_refs||requirement.source_refs||[]),...(f.evidence?.context_source_refs||[]),...(f.exceptions||[]).flatMap(exception=>exception.evidence?.source_refs||[])])]})),
  rules:(structured.rules||[]).map(r=>({...r,label:structuredRuleText(r,structured),source_refs:r.evidence?.source_refs?.length?r.evidence.source_refs:[...new Set(ruleFactIds(r).flatMap(id=>byId.get(id)?.evidence?.source_refs||[]))]})),
  residualCount:(structured.residual_spans||[]).length,
 };
}

/** Kleene three-valued AST evaluation. It evaluates supplied atom results, not grant eligibility. */
export function evaluateAst(node,values={}) {
 if(!node)return null;
 if(node.op==='fact')return typeof values[node.fact_id]==='boolean'?values[node.fact_id]:null;
 if(node.op==='not'){const v=evaluateAst(node.arg,values);return v==null?null:!v;}
 const v=asList(node.args).map(n=>evaluateAst(n,values));
 if(!v.length)return null;
 if(node.op==='all')return v.includes(false)?false:v.includes(null)?null:true;
 if(node.op==='any')return v.includes(true)?true:v.includes(null)?null:false;
 return null;
}
