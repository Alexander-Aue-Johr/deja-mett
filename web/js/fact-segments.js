/** Small, addressable parts of a canonical fact. Never infer a JSON path from text. */
import {escapeHTML as h,UNIT_LABELS,ANIMALS,DIMENSIONS,displayDate,subjectConcept} from './model.js';
import {pointerTokens,jsonPointer,valueAtPointer} from './json-viewer.js';

const numberFormat=new Intl.NumberFormat('de-DE',{maximumFractionDigits:10});
const roles={obligation:'Verpflichtung',prohibition:'Verbot',permission:'Erlaubnis',condition:'Bedingung',consequence:'Folge',definition:'Definition',exception:'Ausnahme'};
const operators={gte:'mindestens',gt:'mehr als',lte:'höchstens',lt:'weniger als',eq:'genau',neq:'ungleich',between:'zwischen',in:'aus',not_in:'nicht aus',required:'erforderlich',prohibited:'nicht zulässig',permitted:'zulässig'};
const concepts={annual_average:'Jahresdurchschnitt',annual:'jährlich',yearly:'jährlich',monthly:'monatlich',daily:'täglich',once:'einmalig',calendar_year:'Kalenderjahr',commitment_year:'Verpflichtungsjahr',commitment_period:'Verpflichtungszeitraum',following_year:'Folgejahr',operation_year:'Bewirtschaftungsjahr',entire_farm:'gesamter Betrieb',agricultural_area:'landwirtschaftlich genutzte Fläche',arable_area:'Ackerfläche',permanent_grassland:'Dauergrünland',main_fodder_area:'Hauptfutterfläche',funded_area:'Förderfläche',eligible_pond_area:'förderfähige Teichfläche',written:'schriftlich',oral:'mündlich',before:'vor',after:'nach',immediately_after:'unmittelbar nach'};
Object.assign(concepts,{holding:'Betrieb',operation:'Betrieb',parcel:'Feldstück',field:'Feldstück',measure_area:'Maßnahmenfläche',area:'Fläche',whole:'gesamte Fläche',full:'gesamte Fläche',partial:'Teilfläche',entire_enrolled_plot:'gesamte Verpflichtungsfläche',unmown_enrolled_area:'nicht gemähte Förderfläche',entire_plot_area:'Gesamtfläche des Feldstücks',old_grass_strips_or_patches:'Altgrasstreifen und Altgrasflächen',affected_commitment_year:'im betreffenden Verpflichtungsjahr',historical_relevant_baseline:'in dieser historischen Ausgabe geltende Mindestanforderungen',previous_fertilizer_year:'vorangegangenes Düngejahr',approval:'Bewilligung',payment:'Zahlung',application:'Antragstellung',approval_notice_receipt:'Zugang des Bewilligungsbescheids',last_renewal_period_end:'Ende des letzten Erneuerungszeitraums',guideline_expiry:'Außerkrafttreten der Richtlinie',sowing:'Aussaat',agreed_mowing_date:'vereinbarter Schnittzeitpunkt',preceding_action:'der vorherigen Tätigkeit',following_action:'der nachfolgenden Tätigkeit',annual_fish_harvest:'jährliches Abfischen',extension_application:'Verlängerungsantrag',fertilizer_application:'Düngemittelausbringung',fish_stocking:'Fischbesatz',winter_or_spring_planting:'Pflanzung im Winter oder Frühjahr',preceding_renewal_period:'vorangegangener Erneuerungszeitraum',event_relative:'bezogen auf den jeweiligen Vorgang',measure_and_farm:'je Maßnahme und Betrieb',per_ha:'je Hektar',per_window:'je Zeitraum',recipient_and_application:'je Empfänger und Antrag',partner:'Partnerunternehmen',linked:'verbundene Unternehmen'});
const own=(object,key)=>object!==null&&typeof object==='object'&&Object.hasOwn(object,key);
const partPath=(...keys)=>jsonPointer(keys);
const labelKey=value=>value&&typeof value==='object'?['label','name','id'].find(key=>own(value,key)&&value[key]!=null):null;
const readable=value=>typeof value==='number'?numberFormat.format(value):typeof value==='boolean'?(value?'ja':'nein'):concepts[value]||ANIMALS[value]||subjectConcept('basis',value)?.label||String(value??'');
const conditionalHint='Zusätzliche Bedingung im Auflagentext; in den Daten als bedingt gekennzeichnet.';

/** Each pointer is relative to the *whole* canonical fact, including old constraints. */
export function factSegments(fact){
 if(!fact||typeof fact!=='object')return [];
 const parts=[];
 const add=(text,pointer,options={})=>{
  if(text==null||String(text)==='')return;
  // Only real, own fields are addressable. Synthetic labels never create properties.
  try{valueAtPointer(fact,pointer);}catch{return;}
  parts.push({text:String(text),pointer,...options});
 };
 const named=(value,path,prefix='',options={})=>{
  if(Array.isArray(value)){value.forEach((item,index)=>named(item,[...path,index],index?'':prefix,options));return;}
  const key=labelKey(value),text=key?value[key]:value;
  if(text==null||typeof text==='object')return;
  add(prefix+readable(text),partPath(...path,...(key?[key]:[])),options);
 };
 const grouped=Array.isArray(fact.subject?.items)&&fact.subject.items.length>0;
 const action=['action','category'].includes(fact.kind)||grouped;
 const hasScalar=own(fact,'value')&&fact.value!=null;
 let modalityShown=false;
 if(roles[fact.modality]&&(action||fact.modality!=='obligation')){
  add(roles[fact.modality]+':','/modality',{kind:'modality'});modalityShown=true;
 }else if(action&&['required','prohibited','permitted'].includes(fact.operator)){
  add(({required:'Verpflichtung',prohibited:'Verbot',permitted:'Erlaubnis'}[fact.operator])+':','/operator',{kind:'operator'});modalityShown=true;
 }
 const subjectOptions={kind:'subject',conditional:fact.conditional===true,title:fact.conditional===true?conditionalHint:undefined};
 if(grouped)fact.subject.items.forEach((item,index)=>named(item,['subject','items',index],'',subjectOptions));
 else{
  const key=labelKey(fact.subject),text=key?fact.subject[key]:typeof fact.subject==='string'?fact.subject:null;
  if(text) add(text+(hasScalar?':':''),key?partPath('subject',key):'/subject',subjectOptions);
  else if(fact.context)named(fact.context,['context'], '',subjectOptions);
  else if(fact.dimension)add((DIMENSIONS[fact.dimension]||fact.dimension)+(hasScalar?':':''),'/dimension',subjectOptions);
 }
 const date=fact.kind==='date'||fact.dimension==='date'||fact.unit==='date',year=fact.dimension==='calendar_year';
 if(fact.operator&&!(modalityShown&&['required','prohibited','permitted'].includes(fact.operator))){
  const label=(year?{gte:'ab',gt:'nach',lte:'bis einschließlich',lt:'vor',eq:'im Jahr',between:'zwischen'}:date?{gte:'ab',gt:'nach',lte:'bis spätestens',lt:'vor',eq:'am',between:'vom'}:operators)[fact.operator]||operators[fact.operator]||fact.operator;
  add(label,'/operator',{kind:'operator'});
 }
 if(fact.value_label)named(fact.value_label,['value_label']);
 const addValue=(value,path,prefix='')=>{
  if(Array.isArray(value)){value.forEach((item,index)=>addValue(item,[...path,index],index?' / ':prefix));return;}
  const key=labelKey(value),actual=key?value[key]:value;
  if(actual==null||typeof actual==='object')return;
  const text=date?displayDate(actual):year?String(actual):readable(actual);
  add(prefix+text,partPath(...path,...(key?[key]:[])),{kind:'value'});
 };
 if(hasScalar)addValue(fact.value,['value']);
 if(fact.max_value!=null)addValue(fact.max_value,['max_value'],date?'bis ':'und ');
 if(fact.unit&&!date&&!year)add(UNIT_LABELS[fact.unit]||fact.unit,'/unit',{kind:'unit'});
 // Animal qualifiers belong to this fact and must not disappear behind a
 // generic action label. Every segment targets an actual stored JSON field.
 const speciesField=Array.isArray(fact.animal_labels)&&fact.animal_labels.length?'animal_labels':'animal_types';
 const species=fact[speciesField];
 if(Array.isArray(species)&&species.length)species.forEach((value,index)=>named(value,[speciesField,index],index?'':'Tierart: ',{kind:'species'}));
 const aggregation=fact.aggregation;
 if(aggregation)named(aggregation,['aggregation']);
 // Keep ordinary timing and frequency qualifications visible, with their own paths.
 const temporal=fact.temporal||{};
 for(const [key,prefix] of [['recurrence',''],['aggregation',''],['anchor','Bezug: '],['period_reference','Bezug: '],['reference_period','Bezug: '],['start_event','Beginn: '],['end_event','Ende: '],['event','Vorgang: ']])if(own(temporal,key))named(temporal[key],['temporal',key],prefix);
 if(temporal.relative_to){if(temporal.direction)named(temporal.direction,['temporal','direction']);named(temporal.relative_to,['temporal','relative_to'],temporal.direction?'':'Bezogen auf: ');}
 if(temporal.reference_event){if(temporal.relation)named(temporal.relation,['temporal','relation']);named(temporal.reference_event,['temporal','reference_event'],temporal.relation?'':'Bezogen auf: ');}
 if(typeof temporal.year_offset==='number'&&temporal.year_offset!==0)add(temporal.year_offset===1?'im Folgejahr':temporal.year_offset===-1?'im Vorjahr':`${Math.abs(temporal.year_offset)} Jahre ${temporal.year_offset>0?'danach':'davor'}`,'/temporal/year_offset');
 for(const key of ['period','within']){
  const period=temporal[key];
  if(period&&typeof period==='object'&&period.value!=null){
   add('innerhalb von '+readable(period.value),partPath('temporal',key,'value'),{kind:'value'});
   if(period.unit)add(UNIT_LABELS[period.unit]||period.unit,partPath('temporal',key,'unit'),{kind:'unit'});
  }else if(typeof period==='string')add(period,partPath('temporal',key));
 }
 if(temporal.end_month_day)add('Ende: '+displayDate(temporal.end_month_day),'/temporal/end_month_day');
 if(temporal.non_leap_date)add('Ohne 29. Februar: '+displayDate(temporal.non_leap_date),'/temporal/non_leap_date');
 for(const key of ['wraps_year','season_crosses_year'])if(temporal[key])add('über den Jahreswechsel',partPath('temporal',key));
 const actionData=fact.action&&typeof fact.action==='object'?fact.action:{};
 for(const [key,prefix] of [['target','Gegenstand: '],['recipient','Empfänger: '],['actor','Zuständig: '],['method','Verfahren: ']]){
  if(own(actionData,key))named(actionData[key],['action',key],prefix);
  else if(own(fact,key)){
   const methodLabel=key==='method'?(labelKey(fact.method)?fact.method[labelKey(fact.method)]:fact.method):null;
   if(!methodLabel||!String(fact.subject?.label||'').toLocaleLowerCase('de').includes(String(methodLabel).toLocaleLowerCase('de')))named(fact[key],[key],prefix);
  }
 }
 if(fact.communication?.form&&!actionData.method&&!fact.method)named(fact.communication.form,['communication','form'],'Form: ');
 // These qualifiers were already visible in the complete fact label. Keep them
 // addressable instead of losing their scope when replacing that label by parts.
 const scope=fact.scope||{};
 const scopeLabels={entity:'',basis:'Bezug: ',coverage:'',holding:'',area:'',area_basis:'Bezugsfläche: ',extent:'Geltungsbereich: ',excluded_area_type:'ausgenommen ',numerator:'Anteil: ',denominator:'Bezugsgröße: ',measure_codes:'gilt für ',measure_code:'gilt für ',applies_to:'Bezug: ',applies_when:'gilt, wenn: ',contracting_party:'Vertragspartner: ',action:'Tätigkeit: ',crop_group:'Kulturgruppe: ',delivery_form:'Ausbringungsform: ',extension:'Verlängerung: ',object:'Gegenstand: ',organism:'Organismus: ',property:'Eigenschaft: ',recipient:'Empfänger: ',form:'Form: ',timing:'Zeitpunkt: ',within:'Zeitraum: ',role:'Geltung: ',interpretation:'Einordnung: ',unresolved:'Offener Bezug: ',company_type:'Unternehmensart: ',time_basis:'Zeitbezug: ',aggregation:'Aggregation: ',stocking_region:'Besatzregion: ',age_stage:'Altersstufe: ',rule_scope:'Regelungsbezug: '};
 for(const [key,prefix] of Object.entries(scopeLabels))if(own(scope,key))named(scope[key],['scope',key],prefix);
 if(scope.measurement_height?.value!=null){
  add('Messhöhe: '+readable(scope.measurement_height.value),'/scope/measurement_height/value');
  if(scope.measurement_height.unit)add(UNIT_LABELS[scope.measurement_height.unit]||scope.measurement_height.unit,'/scope/measurement_height/unit',{kind:'unit'});
 }
 for(const [key,prefix,unit] of [['assessment_distance_m','Beurteilung über ','m'],['reference_period_years','Bezugszeitraum: ','year'],['bracket_min_exclusive_ha','Flächenstaffel: über ','ha'],['bracket_min_ha','Flächenstaffel: ab ','ha'],['bracket_max_ha','Flächenstaffel: bis einschließlich ','ha'],['distance_min_m','Entfernung: mindestens ','m'],['distance_max_m','Entfernung: höchstens ','m']])if(scope[key]!=null)add(prefix+readable(scope[key])+' '+(UNIT_LABELS[unit]||unit),partPath('scope',key));
 if(scope.not_field_minimum)add('keine Mindestgröße des Feldstücks','/scope/not_field_minimum');
 for(const [key,prefix] of [['measure_codes','gilt für '],['excluded_measure_codes','ausgenommen ']])if(fact.applies_to?.[key])named(fact.applies_to[key],['applies_to',key],prefix);
 if(Array.isArray(fact.exceptions))fact.exceptions.forEach((exception,index)=>{
  const prefix=index?', ':'Ausnahmen: ',options={kind:'exception',conditional:exception?.conditional===true,title:exception?.conditional===true?conditionalHint:undefined};
  named(exception,['exceptions',index],prefix,options);
  if(exception?.qualifier)named(exception.qualifier,['exceptions',index,'qualifier'],'',{kind:'qualifier',conditional:exception.conditional===true,title:options.title});
 });
 // The display is useful even for unusual legacy facts, without inventing structure.
 if(!parts.length){const key=['context','id','kind'].find(key=>own(fact,key));if(key)add(readable(fact[key]),partPath(key));}
 return parts;
}

/** Markup stays a single rounded group. Only the children are interactive. */
export function factSegmentsHTML(fact,{descriptor,label=''}={}){
 const parts=factSegments(fact),base=descriptor&&typeof descriptor.pointer==='string'?pointerTokens(descriptor.pointer):null;
 const buttons=parts.map(part=>{
  const suffix=pointerTokens(part.pointer),focusPointer=base?jsonPointer([...base,...suffix]):null;
  const title=part.title||'Dieses Teilfeld im JSON-Datensatz anzeigen';
  const content=h(part.text)+(part.conditional?'<span class="fact-conditional-mark" aria-hidden="true">ⓘ</span>':'');
  const cls='fact-segment'+(part.conditional?' fact-segment-conditional':'');
  if(!base||!descriptor.fieldId)return `<span class="${cls}"${part.title?` title="${h(part.title)}"`:''}>${content}</span>`;
  return `<button type="button" class="${cls}" data-fact-json-field="${h(descriptor.fieldId)}" data-measure="${h(descriptor.measureId||'')}" data-fact-focus="${h(focusPointer)}" title="${h(title)}" aria-label="${h(part.text+' – '+title)}">${content}</button>`;
 }).join('');
 return `<span class="constraint fact-segments" role="group" aria-label="${h('Filterbarer Fakt: '+(label||parts.map(part=>part.text).join(' ')))}">${buttons||h(label)}</span>`;
}

/** Preview never opens a pane or another fact. Keyboard focus mirrors pointer hover. */
export function bindFactSegmentPreview(host,{resolveDetail,focusJsonField}){
 const preview=event=>{
  const segment=event.target?.closest?.('[data-fact-json-field][data-fact-focus]');
  if(!segment||!host.contains(segment)||event.relatedTarget&&segment.contains(event.relatedTarget))return;
  const descriptor=resolveDetail(segment.dataset.measure,segment.dataset.factJsonField);
  if(descriptor)focusJsonField({...descriptor,focusPointer:segment.dataset.factFocus});
 };
 host.addEventListener('pointerover',preview);host.addEventListener('focusin',preview);
 return ()=>{host.removeEventListener('pointerover',preview);host.removeEventListener('focusin',preview);};
}
