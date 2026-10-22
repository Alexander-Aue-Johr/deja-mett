/** Pure catalogue queries. Monetary bases and biological units remain distinct. */
import {prepareRequirementScopes} from './requirement-scope.js';
import {createFilterEngine} from './filter-model.js';
import {createClassificationEngine,CLASSIFICATION_SCHEMES,CLASSIFICATION_FACET_LABELS,normalizeClassificationFacets,normalizeClassificationHierarchy} from './classification-model.js';
import {factText,configureSemanticVocabulary} from './semantics.js';
import {isActiveRequirement,prepareRequirementHistory} from './requirement-lifecycle.js';
import {measureMatchesDeveloperFilters,buildDeveloperFilterOptions} from './developer-filters.js';
export {DEVELOPER_FILTER_KEYS,developerFilterDefaults,normalizeDeveloperFilters,coverageNoteValue,coverageNoteLabel,matchingDeveloperRequirements} from './developer-filters.js';
export {isActiveRequirement} from './requirement-lifecycle.js';
export {requirementScope,partitionRequirements,REQUIREMENT_SCOPE_LABELS,REQUIREMENT_SCOPE_ORDER,activateRequirementTab} from './requirement-scope.js';
export {factText,structuredRuleText,requirementStructuredView,evaluateAst,astFactIds,ruleFactIds} from './semantics.js';
export {CLASSIFICATION_SCHEMES,CLASSIFICATION_FACET_LABELS,normalizeClassificationFacets,normalizeClassificationHierarchy};
export * from './classification-context.js';
export * from './classification-labels.js';
export const DE = new Intl.NumberFormat('de-DE', { maximumFractionDigits: 2 });
export const UNIT_LABELS = { ha:'ha', ar:'ar', m2:'m²', head:'Tiere / Stück', animal:'Tier', rgv:'RGV', gv:'GV', 'rgv/ha':'RGV/ha', 'gv/ha':'GV/ha', tree:'Baum', m:'m', cm:'cm', mm:'mm', km:'km', operation:'Betrieb', percent:'%', cost:'förderfähige Kosten', day:'Tage', week:'Wochen', month:'Monate', year:'Jahre', date:'Datum', count:'Stück', hour:'Stunden', minute:'Minuten', 'kg/ha':'kg/ha', 'kgN/ha':'kg N/ha', 't/ha':'t/ha', m3:'m³', l:'Liter', 'tree/ha':'Bäume/ha', 'head/ha':'Tiere/ha', 'head/100m2':'Tiere/100 m²', kg:'kg', t:'t', 'kg/rgv':'kg/RGV', 'g/m2':'g/m²', 'kg/m3':'kg/m³', 'cut':'Schnitte', 'event':'Vorgänge', working_day:'Arbeitstage', EUR:'€', EMZ:'EMZ' };
export const DIMENSIONS = { animal_count:'Tierzahl', animal_equivalent:'Großvieheinheiten', area:'Fläche', stocking_density:'Besatzdichte', date:'Datum', duration:'Dauer', percentage:'Anteil', length:'Länge / Breite', count:'Anzahl', frequency:'Häufigkeit', nutrient:'Nährstoffmenge', mass:'Masse', volume:'Volumen', crop_count:'Zahl der Hauptfruchtarten', crop_species_count:'Zahl der Hauptfruchtarten', soil_quality:'Ertragsmesszahl', application_count:'Zahl der Anträge', funding_amount:'Mindestförderbetrag', investment_amount:'Investitionsbetrag', distance:'Entfernung' };
Object.assign(UNIT_LABELS, {factor:'Faktor', period:'Perioden', summer:'Sommer', crop_species:'Kulturarten', person:'Personen', calendar_year:'Kalenderjahr', daily_fine_unit:'Tagessätze', 'kg_P2O5/ha/year':'kg P₂O₅/ha/Jahr', 'kg_N/ha/year':'kg N/ha/Jahr', 'kg_N/year':'kg N/Jahr', 'EUR/year':'€/Jahr', 'EUR/ha/year':'€/ha/Jahr', 'EUR/ha':'€/ha'});
Object.assign(UNIT_LABELS, {'m2/head':'m²/Tier','ha/rgv':'ha/RGV','kg/m2':'kg/m²','head/m2':'Tiere/m²','g/day':'g/Tag',degree:'°','m/1000head':'m/1000 Tiere','100_head':'100 Tiere',species:'Arten'});
Object.assign(UNIT_LABELS, {V:'V',Volt:'V',litter:'Wurf','mm/day':'mm/Tag',ha_variety:'(ha × Sorte/Art)',workday:'Werktage'});
Object.assign(UNIT_LABELS, {point:'Punkte',ha_point:'(ha × Punkt)','EUR/ha_point':'€/(ha × Punkt)',g:'g','count/ha':'Stück/ha'});
Object.assign(DIMENSIONS, {electric_voltage:'Elektrische Spannung'});
Object.assign(UNIT_LABELS, {lvz:'LVZ',percentage_point:'Prozentpunkte',contract:'Vertrag',calendar_week:'Kalenderwoche'});
Object.assign(DIMENSIONS, {agricultural_comparative_value:'Landwirtschaftliche Vergleichszahl (LVZ)'});
Object.assign(DIMENSIONS, {calendar_year:'Kalenderjahr eines Vorgangs', administrative_publication:'Veröffentlichung von Förderangaben', width_ratio:'Breitenverhältnis', area_share:'Flächenanteil', density:'Dichte / Aufwand je Fläche', grant_amount:'Zuwendungsbetrag', livestock_units:'Großvieheinheiten', machine_capability:'Technische Eignung der Maschine', manure_equivalent_density:'Wirtschaftsdünger je Fläche', manure_reference_stocking:'Tierbesatz als Bezug für Wirtschaftsdünger', mass_per_area:'Menge je Fläche', organism_density:'Nützlinge je Fläche', payment_threshold:'Zahlungsgrenze', quantity:'Menge', species_growth_capability:'Wuchseigenschaft der Art', tree_density:'Baumdichte', employee_count:'Beschäftigtenzahl', feed_composition:'Futterzusammensetzung', fertilizer_composition:'Düngemittelzusammensetzung', money:'Geldbetrag', nutrient_application:'Nährstoffausbringung', payment_discrepancy:'Abweichung beim Zahlungsbetrag', payment_rate:'Fördersatz', payment_reduction:'Kürzung der Zahlung', slope:'Hangneigung'});
export const ANIMALS = { sheep:'Schaf', goat:'Ziege', cattle:'Rind', cow:'Kuh', horse:'Pferd', pony:'Pony', pig:'Schwein', chicken:'Huhn', poultry:'Geflügel', goose:'Gans', duck:'Ente', turkey:'Pute', deer:'Wild / Gehegewild', donkey:'Esel', buffalo:'Wasserbüffel', bee:'Biene', fish:'Fisch', carp:'Karpfen', tench:'Schleie', water_buffalo:'Wasserbüffel', camel:'Kamelartige',camelid:'Kamelartige',camelids:'Kamelartige',ewe:'Mutterschaf',mother_goat:'Mutterziege' };
export const REL_LABELS = { combinable:'Kombinierbar', incompatible:'Nicht kombinierbar', extends:'Ergänzung', modifies:'Anpassung', requires:'Voraussetzung', same_measure:'Weitere Förderperiode', successor:'Nachfolgende Maßnahme' };
export function relationLabel(relation) { return relation.type==='incompatible'&&relation.conditional?'Bedingter Ausschluss':REL_LABELS[relation.type]||relation.type; }
export function norm(value='') { return String(value).normalize('NFKD').replace(/[\u0300-\u036f\u00ad]/g,'').replace(/ß/g,'ss').toLowerCase().replace(/\s+/g,' ').trim(); }
export function num(value) { if (value === '' || value == null) return null; const n = Number(String(value).replace(',','.')); return Number.isFinite(n) ? n : null; }
export function escapeHTML(value) { return String(value ?? '').replace(/[&<>"']/g, x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x])); }
export function displayDate(value) { if (!value) return ''; const p=String(value).split('-'); return p.length===2?`${p[1]}.${p[0]}.`:p.length===3?`${p[2]}.${p[1]}.${p[0]}`:String(value); }
export function paymentText(p) { if(p.amount==null) return p.amount_max!=null?'Bis zu '+DE.format(p.amount_max)+' € / '+(UNIT_LABELS[p.unit]||p.unit)+(p.period==='year'?' / Jahr':'')+(p.kind==='cap'?'':' · Einzelfallbetrag'):p.display_text || (p.kind==='calculated'?'Förderbetrag nach individueller Berechnung':'Betrag nicht beziffert'); const range=p.amount_max!=null && p.amount_max!==p.amount?`–${DE.format(p.amount_max)}`:''; if(p.unit==='percent'||p.unit==='cost') return `${DE.format(p.amount)}${range} % der förderfähigen Kosten`; return `${DE.format(p.amount)}${range} € / ${UNIT_LABELS[p.unit]||p.unit||'Einheit'}${p.period==='year'?' / Jahr':p.period==='once'?' · einmalig':''}`; }
export function isPayable(p) { return !['cap','deduction','reduction','calculation_coefficient'].includes(p.kind) && p.amount!=null; }
export function mainPayments(measure) { const main=measure.payments.filter(p=>isPayable(p)&&p.kind!=='addon');return main.length||measure.payments.some(p=>p.kind==='calculated')?main:measure.payments.filter(isPayable); }
export function paymentSummary(measure) { const pay=mainPayments(measure); if(!pay.length) {if(measure.payments.some(p=>p.kind==='calculated'))return ['Förderbetrag nach Berechnung'];const caps=measure.payments.filter(p=>p.kind==='cap'&&p.amount!=null);return caps.length?caps.map(p=>'Höchstbetrag: '+paymentText(p)):'Prämie siehe Details';} const groups=new Map(); for(const p of pay) { const k=p.unit+'|'+p.period; if(!groups.has(k))groups.set(k,[]); groups.get(k).push(p); } return [...groups.values()].map(g=>paymentText({...g[0],amount:Math.min(...g.map(p=>p.amount)),amount_max:Math.max(...g.map(p=>p.amount_max??p.amount))})); }
export function constraintText(c) {
 const year=c.dimension==='calendar_year',date=c.dimension==='date';
 const ops=year?{gte:'ab',gt:'nach',lte:'bis einschließlich',lt:'vor',eq:'im Jahr',between:'zwischen'}:{gte:'mindestens',gt:'mehr als',lte:'höchstens',lt:'weniger als',eq:'genau',between:'zwischen'};
 const display=value=>year?String(value):date?displayDate(value):DE.format(value);
 const val=display(c.value),mx=c.max_value==null?'':display(c.max_value);
 return `${c.subject||DIMENSIONS[c.dimension]||c.dimension}: ${ops[c.operator]||c.operator} ${val}${mx?' und '+mx:''} ${date||year?'':UNIT_LABELS[c.unit]||c.unit||''}${c.aggregation?' · '+({annual_average:'Jahresdurchschnitt'}[c.aggregation]||c.aggregation):''}`.trim();
}
const unitFamilies=[{ha:1,ar:0.01,m2:0.0001},{m:1,cm:.01,mm:.001,km:1000},{g:0.001,kg:1,t:1000},{m3:1,l:.001},{day:1,week:7,hour:1/24,minute:1/1440},{'kg/ha':1,'t/ha':1000,'g/m2':10}];
export function convertUnit(value, from, to) { if(from===to) return value; if(['head','animal'].includes(from)&&['head','animal'].includes(to))return value;for(const factors of unitFamilies)if(factors[from]&&factors[to])return value*factors[from]/factors[to];return null; }
function leapYear(year) {return year%4===0&&(year%100!==0||year%400===0);}
function dateOrdinal(value) {
 if(!value)return null;
 const s=String(value);if(!/^(?:\d{4}-)?\d{2}-\d{2}$/.test(s))return null;
 const p=s.split('-').map(Number),[year,month,day]=p.length===3?p:[2000,...p];
 const max=[31,leapYear(year)?29:28,31,30,31,30,31,31,30,31,30,31][month-1];
 if(!max||day<1||day>max)return null;
 return p.length===3?Date.UTC(year,month-1,day)/86400000:month*32+day;
}
function constraintUnit(value,from,c) {
 if(c.dimension==='animal_count'&&['count','head','animal'].includes(from)&&['count','head','animal'].includes(c.unit))return value;
 if((c.dimension==='duration'||c.kind==='duration')&&['year','month'].includes(from)&&['year','month'].includes(c.unit))return value*(from==='year'?12:1)/(c.unit==='year'?12:1);
 return convertUnit(value,from,c.unit);
}

export function valueSatisfies(c, input, unit=c.unit, mode='satisfies') {
  if(input==='' || input==null) return true;
  let v, low, high;
  const isDate=c.dimension==='date'||(c.kind==='date'&&c.unit==='date');
  if(isDate) {
   const raw=String(input),recurring=String(c.value).length===5;
   if(dateOrdinal(raw)==null)return false;
   const year=raw.length===10?Number(raw.slice(0,4)):null;
   const bound=value=>recurring&&year!=null&&value==='02-29'&&!leapYear(year)&&c.temporal?.non_leap_date?c.temporal.non_leap_date:value;
   const i=recurring&&raw.length===10?raw.slice(5):raw;
   if(!recurring&&i.length!==10)return false;
   v=dateOrdinal(i);low=dateOrdinal(bound(c.value));high=dateOrdinal(bound(c.max_value));
  }
  else { const numeric=num(input);if(numeric==null)return false;v=constraintUnit(numeric,unit||c.unit,c);low=num(c.value);high=num(c.max_value); }
  if(v==null || low==null)return false;
  const eps=1e-8;
  if(mode==='threshold_eq')return Math.abs(low-v)<eps;
  if(mode==='threshold_gte')return low>=v-eps;
  if(mode==='threshold_lte')return low<=v+eps;
  let result;
  switch(c.operator){case 'gte':result=v>=low-eps;break;case 'gt':result=v>low+eps;break;case 'lte':result=v<=low+eps;break;case 'lt':result=v<low-eps;break;case 'eq':result=Math.abs(v-low)<eps;break;case 'between':if(high==null)return false;result=isDate&&high<low?v>=low||v<=high:v>=low-eps&&v<=high+eps;break;default:return false;}
  return c.predicate_role==='prohibited_window'?!result:result;
}
const semanticFilters=createFilterEngine({norm,valueSatisfies,constraintUnit,labels:{dimensions:DIMENSIONS,animals:ANIMALS,units:UNIT_LABELS}});
const classificationFilters=createClassificationEngine({norm,factText,displayDate,filterMeasures,labels:{animals:ANIMALS,units:UNIT_LABELS}});
export const {filterOptionLabel,subjectConcept,searchSubjectConcepts,factSearchStatus,createRule,normalizeRule,ruleIsActive,ruleExpressionSummary,ruleGroups,animalMatches,matchingRequirements,ruleOptions,sanitizeRule,normalizedSubjectParts}=semanticFilters;
export const {classificationFacetOptions,classificationHierarchyOptions,classificationDefinitionOptions,classificationCountOptions,classificationCodes,classificationEvidence,matchingClassificationEvidence}=classificationFilters;
export function developerFilterOptions(measures,filters) {return buildDeveloperFilterOptions(measures,filters,filterMeasures);}
/** One canonical measure can explicitly apply in several countries. */
export function measureRegionIds(measure) {
 const ids=Array.isArray(measure?.region_ids)?measure.region_ids:[measure?.region];
 return [...new Set(ids.filter(id=>typeof id==='string'&&id))];
}
export function measureHasRegion(measure,region) {return measureRegionIds(measure).includes(region);}
export function filterMeasures(measures, f) {
 const q=norm(f.q||'');
 const matchesRules=semanticFilters.compileRuleMatcher(f.rules||[]);
 const matchesClasses=classificationFilters.compileMatcher(f);
 return measures.filter(m=>{
  if(f.region && !measureHasRegion(m,f.region))return false;
  if(f.period && m.period_id!==f.period)return false;
  if(f.program && m.program!==f.program)return false;
  if(f.edition && m.edition!==f.edition)return false;
  if(!measureMatchesDeveloperFilters(m,f))return false;
  if(f.reviewStatus && !m.requirements.some(r=>(r.review?.status||'unreviewed')===f.reviewStatus))return false;
  if(q){const fields={code:m._searchCode??norm(m.code),title:m._searchTitle??norm(m.title),requirements:m._searchRequirements??norm((m.requirements||[]).map(r=>r.text).join(' '))};const haystack=Object.hasOwn(fields,f.searchMode)?fields[f.searchMode]:m._search||'';if(!haystack.includes(q))return false;}
  if(!matchesClasses(m))return false;
  const hasPaymentFilter=f.payKind||f.payBasis||f.payUnit||f.payPeriod||num(f.payMin)!=null||num(f.payMax)!=null;
  const paymentCandidates=f.payKind==='cap'?m.payments.filter(p=>p.kind==='cap'):f.payKind==='addon'?m.payments.filter(p=>p.kind==='addon'):f.payKind==='deduction'?m.payments.filter(p=>['deduction','reduction'].includes(p.kind)):mainPayments(m);
  if(hasPaymentFilter && !paymentCandidates.some(p=>{
   if(p.amount==null)return false;
   if(f.payBasis&&p.basis!==f.payBasis)return false;
   if(f.payUnit&&p.unit!==f.payUnit)return false;
   if(f.payPeriod&&p.period!==f.payPeriod)return false;
   const lo=num(f.payMin),hi=num(f.payMax);return (lo==null||(p.amount_max??p.amount)>=lo) && (hi==null||p.amount<=hi);
  }))return false;
  if(!matchesRules(m))return false;
  return true;
 });
}
export function prepareCatalogue(data) {
 configureSemanticVocabulary(data.vocabularies||{});
 semanticFilters.configureFilterVocabulary(data.vocabularies||{});
 semanticFilters.configureFactSearch(data.fact_search_index);
 const requirementMap=new Map((data.requirements||[]).map(r=>[r.id,r]));
 const activeRequirements=(data.requirements||[]).filter(isActiveRequirement);
 const measures=data.measures.map(m=>({...m,requirements:(m.requirements||(m.requirement_ids||[]).map(id=>requirementMap.get(id)).filter(Boolean)).filter(isActiveRequirement),payments:m.payments||[],classifications:m.classifications||[],quality_notes:m.quality_notes||[]}));
 const requirementHistory=prepareRequirementHistory(data.requirements||[],measures);
 const applicability=prepareRequirementScopes(data,measures);
 classificationFilters.prepare(data,measures);
 for(const m of measures){m._searchCode=norm(m.code||'');m._searchTitle=norm(m.title||'');m._searchRequirements=norm(m.requirements.map(r=>r.text).join(' '));}
 for(const m of measures) m._search=norm([m.title,m.code,m.program,m.summary,...m.requirements.map(r=>r.text),...m.payments.map(p=>p.label),...m.classifications.flatMap(c=>c.class_ids||[]),...CLASSIFICATION_SCHEMES.flatMap(s=>classificationCodes(m,s.id)),...classificationEvidence(m).flatMap(r=>[r.label,r.context?.mention,r.contextText])].join(' '));
 const byId=new Map(measures.map(m=>[m.id,m]));
 const byDoc=new Map(data.documents.map(d=>[d.id,d]));
 const annotations=new Map(data.annotations.map(a=>[a.id,a]));
 const related=new Map(measures.map(m=>[m.id,[]]));
 for(const r of data.relations){ if(related.has(r.from))related.get(r.from).push(r);if(r.to!==r.from&&related.has(r.to))related.get(r.to).push(r); }
 const classificationCoverageByMeasure=new Map((data.classification_coverage?.measures||[]).map(row=>[row.measure_id,row]));
 const classificationCoverageByDocument=new Map((data.classification_coverage?.documents||[]).map(row=>[row.document_id,row]));
 return {...data,measures,byId,byDoc,annotationById:annotations,related,applicability,activeRequirements,requirementHistory,classificationCoverageByMeasure,classificationCoverageByDocument};
}
export function relationCategory(catalogue,currentId,ownerId) {
 if(ownerId===currentId)return 'current';
 const rs=(catalogue.related.get(currentId)||[]).filter(r=>r.from===ownerId||r.to===ownerId).filter(r=>r.status==='documented');
 if(rs.some(r=>['extends','modifies'].includes(r.type)&&r.to===currentId))return 'extends';
 if(rs.some(r=>['extends','modifies'].includes(r.type)&&r.from===currentId))return 'base';
 if(rs.some(r=>r.type==='combinable')&&!rs.some(r=>r.type==='incompatible'))return 'compatible';
 return 'other';
}
/** A conditional exclusion is not an unconditional refusal or a permission. */
export function pairState(relations) {
 if(!relations.length)return 'unknown';
 const documented=relations.filter(r=>r.status==='documented');
 const yes=documented.some(r=>['combinable','extends','modifies','requires'].includes(r.type));
 const exclusions=documented.filter(r=>r.type==='incompatible');
 if(yes&&exclusions.length)return 'conditional';
 if(exclusions.length)return exclusions.some(r=>!r.conditional)?'no':'conditional';
 if(yes){
  if(relations.some(r=>r.status!=='documented'||r.conditional||r.conflict||['deduction','max','higher_only','only_higher','not_determined'].includes(r.combination?.mode)))return 'conditional';
  return 'yes';
 }
 return relations.some(r=>r.status!=='documented')?'conditional':'unknown';
}
/** Never infer a legal total solely from a compatible pair. */
export function calculateCombination(relation, pa, pb) {
 const c=relation.combination;
 if(c?.payment_ids && (pa&&!c.payment_ids.includes(pa.id)||pb&&!c.payment_ids.includes(pb.id)))return {kind:'unknown',label:'Diese Varianten sind durch die Kombinationsregel nicht gedeckt'};
 if(relation.type==='incompatible'){
  if(relation.conditional){
   const condition=relation.combination?.note||relation.description||'';
   return {kind:'conditional',label:condition?'Bedingter Ausschluss: '+condition:'Bedingter Ausschluss – Quellenbedingung prüfen',condition};
  }
  return {kind:'blocked',label:'Auf dieser Bezugsfläche ausgeschlossen'};
 }
 if(relation.status!=='documented')return {kind:'unknown',label:'Noch nicht bestätigte Paarregel – keine gesicherte Gesamtprämie'};
 if(!c || c.mode==='not_determined')return {kind:'unknown',label:'Gesamtprämie in der Quelle nicht beziffert'};
 if(c.mode==='explicit_total' && c.total!=null && relation.status==='documented')return {kind:'value',amount:c.total,unit:c.unit,period:c.period,label:paymentText({amount:c.total,unit:c.unit,period:c.period})};
 if(!pa||!pb||pa.amount==null||pb.amount==null)return {kind:'unknown',label:'Zwei bezifferte Varianten auswählen'};
 if(!isPayable(pa)||!isPayable(pb))return {kind:'unknown',label:'Berechnungskoeffizienten, Grenzen und Abzüge sind keine addierbaren Förderbeträge'};
 if(pa.unit!==pb.unit||pa.period!==pb.period||pa.currency!==pb.currency)return {kind:'unknown',label:'Unterschiedliche Prämienbasen – kein addierbarer Gesamtbetrag'};
 if(pa.amount_max!=null&&pa.amount_max!==pa.amount||pb.amount_max!=null&&pb.amount_max!==pb.amount)return {kind:'unknown',label:'Betragsspanne – kein eindeutiger Gesamtbetrag'};
 if(c.mode==='higher_only'||c.mode==='only_higher'||c.mode==='max'){const total=Math.max(pa.amount,pb.amount);return {kind:'value',amount:total,unit:pa.unit,period:pa.period,label:paymentText({...pa,amount:total})};}
 if(c.mode==='sum'||c.mode==='deduction'){
  if(c.mode==='deduction'&&c.adjustment==null)return {kind:'unknown',label:'Abzug ist in der Quelle nicht beziffert'};
  const total=pa.amount+pb.amount-(c.mode==='deduction'?Math.abs(c.adjustment):0);
  return {kind:'value',amount:total,unit:pa.unit,period:pa.period,label:paymentText({...pa,amount:total})};
 }
 return {kind:'unknown',label:'Gesamtprämie nicht bestimmt'};
}
