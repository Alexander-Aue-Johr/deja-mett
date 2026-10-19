/** Derived animal views. All factual values stay on referenced canonical facts. */
export const ANIMAL_SCHEME='eurostat_animals';
// Search token only: never written as a taxonomy node or an assertion class ID.
export const UNMAPPED_ANIMAL='@unmapped';
export const ANIMAL_VIEW_LABELS=Object.freeze({husbandry:'Tierhaltung & Bewirtschaftung',other:'Weitere fachliche Bezüge',all:'Alle Nennungen'});
export const ANIMAL_ROLE_LABELS=Object.freeze({husbandry:'Fördergegenstand / Tierhaltung',management:'Bewirtschaftung / Beweidung',stocking_requirement:'Besatzanforderung',eligible_land_use:'Förderfähige Nutzungsart',payment_variant:'Prämien- / Zusatzvariante',calculation:'Umrechnung / Berechnung',input_origin:'Herkunft eines Betriebsmittels',conservation_target:'Naturschutz-Zielart / Nutznießer',other:'Sonstiger sachlicher Bezug',incidental:'Titel / beiläufige Nennung'});
export const ANIMAL_MEANING_LABELS=Object.freeze({obligation:'Vorgeschrieben',permission:'Erlaubt',prohibition:'Verboten',condition:'Voraussetzung',consequence:'Regelfolge',definition:'Beschreibend genannt',exception:'Von einer Regel ausgenommen',eligibility:'Förderfähig',eligibility_exclusion:'Von der Förderung ausgeschlossen',example:'Beispiel einer Aufzählung'});
export const ANIMAL_SCOPE_LABELS=Object.freeze({measure:'Gesamte Maßnahme',branch:'Betriebszweig',plot:'Einzelfläche / Schlag',variant:'Bestimmte Variante',land_use:'Einzelne Nutzungsart',option:'Zusatzoption',shared:'Gemeinsame Vorschrift',appendix:'Verknüpfte Anlage / Definition'});
export const ANIMAL_EVIDENCE_LABELS=Object.freeze({explicit_mention:'Tier / Gruppe ausdrücklich genannt',verified_synonym:'Geprüfter fachsprachlicher Begriff',linked_context:'Aus verbundenem Quellenkontext',uncertain_mapping:'Unsichere taxonomische Abbildung'});
export const ANIMAL_MAPPING_LABELS=Object.freeze({exact:'Definition durch Quelle gedeckt',qualified:'Eingeschränkte Abbildung',unmapped:'Keine passende Eurostat-Klasse',open:'Zuordnung offen'});
export const ANIMAL_REVIEW_LABELS=Object.freeze({unreviewed:'Noch nicht geprüft',machine_reviewed:'Maschinell quellengeprüft · keine menschliche Freigabe',human_reviewed:'Menschlich freigegeben'});
export const ANIMAL_APPLICABILITY_LABELS=Object.freeze({direct:'Unmittelbar zugeordnet',parent:'Von Basismaßnahme geerbt',common:'Gemeinsame Auflage',shared:'Gemeinsame Auflage',unresolved:'Anwendbarkeit offen'});
export const ANIMAL_FACET_LABELS=Object.freeze({animalMeaning:'Bedeutung der Tiernennung',animalRole:'Rolle des Tierbezugs',animalScope:'Geltungsbereich',animalApplicability:'Herkunft der Auflage',animalEvidence:'Evidenz',animalMapping:'Taxonomische Abbildung',animalReview:'Prüfstatus',animalConditional:'Bedingungen / Alternativen',animalMention:'Genannter Tierbegriff',animalBasis:'Bezugsfläche / Berechnungsbasis'});
const HOUSEHOLD_ROLES=['husbandry','management','stocking_requirement','payment_variant'];
const BASIS_LABELS={operation:'Betrieb',farm:'Betrieb',whole_farm:'Gesamtbetrieb',main_fodder_area:'Hauptfutterfläche',permanent_grassland:'Dauergrünland',grassland:'Grünland',plot:'Einzelfläche',measure_area:'Maßnahmenfläche',agricultural_area:'Landwirtschaftliche Fläche',eligible_area:'Förderfähige Fläche'};
export function normalizeAnimalView(value,fallback='all'){return Object.hasOwn(ANIMAL_VIEW_LABELS,value)?value:fallback;}
export function selectedAnimalClasses(value){return [...new Set((Array.isArray(value)?value:value?[value]:[]).filter(v=>typeof v==='string'&&v.length<=200&&v.trim()).map(v=>v.trim()))].slice(0,64);}
export function animalViewMatches(record,view,policy){
 if(record.scheme!==ANIMAL_SCHEME)return false;
 const selected=normalizeAnimalView(view);if(selected==='all')return true;
 const practical=(policy?.views?.husbandry?.roles||HOUSEHOLD_ROLES).includes(record.animalContext?.role);
 return selected==='husbandry'?practical:!practical;
}
export function animalContextText(context,{short=false}={}){
 if(!context)return '';
 return [ANIMAL_ROLE_LABELS[context.role],ANIMAL_MEANING_LABELS[context.meaning],
   !short&&ANIMAL_SCOPE_LABELS[context.scope],context.conditional?'Bedingt / Alternative':'',
   !short&&context.applicability&&ANIMAL_APPLICABILITY_LABELS[context.applicability]]
   .filter(Boolean).join(' · ');
}
export function animalRecord(record,assertion,requirement,facts,measure,norm){
 const authored=assertion.animal_context||{},fact=facts[0];
 const applicability=requirement?measure.requirementScopes?.get(requirement.id)?.scope:authored.applicability||'direct';
 const context={...authored,meaning:authored.meaning||fact?.modality||'definition',applicability,
   conditional:!!authored.conditional||(assertion.rule_context||[]).some(c=>c.alternative||['condition','exception','then'].includes(c.branch))};
 // Copy the small derived index, never the factual values into authored data.
 const values=new Map(record._values);
 for(const key of ['modality','species','object','practice'])values.delete(key);
 const add=(key,value,label)=>{if(value&&label){if(!values.has(key))values.set(key,new Map());values.get(key).set(String(value),{value:String(value),label});}};
 for(const [key,field,labels]of [
  ['animalRole','role',ANIMAL_ROLE_LABELS],['animalMeaning','meaning',ANIMAL_MEANING_LABELS],
  ['animalScope','scope',ANIMAL_SCOPE_LABELS],['animalApplicability','applicability',ANIMAL_APPLICABILITY_LABELS],
  ['animalEvidence','evidence_kind',ANIMAL_EVIDENCE_LABELS],['animalMapping','mapping_status',ANIMAL_MAPPING_LABELS],
  ['animalReview','review_status',ANIMAL_REVIEW_LABELS]])add(key,context[field],labels[context[field]]||context[field]);
 add('animalConditional',context.conditional?'conditional':'unconditional',context.conditional?'Bedingt / Alternative':'Keine zusätzliche Bedingung erfasst');
 add('animalMention',norm(context.mention),context.mention);
 for(const source of facts){
  for(const key of ['area_basis','reference_area','assessment_scope']){
   const raw=source.scope?.[key];if(typeof raw==='string')add('animalBasis',raw,BASIS_LABELS[raw]||raw);
  }
 }
 const label=record.label||context.mention,claim=[label,animalContextText(context)].filter(Boolean).join(' · ');
 return {...record,label,code:record.class_id?record.code:'',claim,animalContext:context,
  contextText:animalContextText(context),_values:values,
  facets:[...values].filter(([key])=>key!=='practice').map(([key,v])=>({key,label:ANIMAL_FACET_LABELS[key]||record.facets.find(f=>f.key===key)?.label||key,values:[...v.values()]}))};
}
const reviewIndexes=new WeakMap();
export function animalReviewFor(catalogue,measure){
 const review=catalogue.animal_review;
 if(!review)return {status:'not_reviewed',label:'Tierkontext noch nicht geprüft',issues:[],limited:false};
 let index=reviewIndexes.get(review);
 if(!index){index={groups:new Map(),issues:new Map()};(review.measure_contexts||[]).forEach((group,i)=>{for(const mid of group.measure_ids||[])index.groups.set(mid,{...group,index:i});});(review.open_contexts||[]).forEach((issue,i)=>{for(const mid of issue.measure_ids||[]){if(!index.issues.has(mid))index.issues.set(mid,[]);index.issues.get(mid).push({...issue,index:i});}});reviewIndexes.set(review,index);}
 const group=index.groups.get(measure.id),issues=index.issues.get(measure.id)||[],evidence=(measure._classificationEvidence||[]).filter(e=>e.scheme===ANIMAL_SCHEME);
 const pending=!group||group.status==='not_reviewed',open=issues.length>0||evidence.some(e=>e.animalContext?.mapping_status==='open'),gap=evidence.some(e=>e.animalContext?.mapping_status==='unmapped');
 const status=pending?'not_reviewed':open?'open':gap?'gap':evidence.length?'captured':'no_reference';
 const label={not_reviewed:'Tierkontext noch nicht geprüft',open:'Tierkontext geprüft · Zuordnung oder Geltung offen',gap:'Tierkontext geprüft · Abdeckungslücke vorhanden',captured:'Tierkontext geprüft · Tierbezüge erfasst',no_reference:'Vorhandenen Kontext geprüft · keine Tiernennung erfasst'}[status];
 return {status,label,group,issues,limited:group?.status==='reviewed_available_context_only',evidenceCount:evidence.length};
}
