/** Presentation preferences are intentionally separate from query/URL state. */
import {CONTEXT_ORIGIN_LABELS,CONTEXT_DISPLAY_GROUP_LABELS} from './classification-context.js';
export const CLASSIFICATION_LABEL_STORAGE_KEY='deja-mett.classification-labels';
const systems={capri:'CAPRI',jrc:'JRC',jrc_csp:'JRC-CSP',eurostat_animals:'Eurostat-Tierkategorien'};
export function defaultClassificationLabelPreferences(){return {systems:Object.keys(systems),origins:['measure','direct_parent'],contexts:['characteristic']};}
export function normalizeClassificationLabelPreferences(value){
  const defaults=defaultClassificationLabelPreferences();
  if(!value||typeof value!=='object'||Array.isArray(value))return defaults;
  for(const [key,allowed]of [['systems',systems],['origins',CONTEXT_ORIGIN_LABELS],['contexts',CONTEXT_DISPLAY_GROUP_LABELS]]){
    if(Array.isArray(value[key]))defaults[key]=[...new Set(value[key].filter(item=>typeof item==='string'&&Object.hasOwn(allowed,item)))];
  }
  return defaults;
}
export function readClassificationLabelPreferences(storage){
  try{return normalizeClassificationLabelPreferences(JSON.parse((storage===undefined?globalThis.localStorage:storage)?.getItem(CLASSIFICATION_LABEL_STORAGE_KEY)||'null'));}catch{return defaultClassificationLabelPreferences();}
}
export function saveClassificationLabelPreferences(preferences,storage){
  try{(storage===undefined?globalThis.localStorage:storage)?.setItem(CLASSIFICATION_LABEL_STORAGE_KEY,JSON.stringify(normalizeClassificationLabelPreferences(preferences)));return true;}catch{return false;}
}
export function isDefaultClassificationLabelPreferences(preferences){
  const a=normalizeClassificationLabelPreferences(preferences),b=defaultClassificationLabelPreferences();
  return Object.keys(b).every(key=>a[key].length===b[key].length&&a[key].every(value=>b[key].includes(value)));
}
const originOrder={measure:0,direct_parent:1,ancestor:2,shared_rule:3,linked_source:4,unresolved:5};
export function compareClassificationEvidence(a,b){
  const ac=a.context||{},bc=b.context||{};
  return (originOrder[ac.origin]??6)-(originOrder[bc.origin]??6)||
    Number(bc.default_visible===true)-Number(ac.default_visible===true)||
    Number(!!b.source_refs?.length)-Number(!!a.source_refs?.length)||String(a.id||'').localeCompare(String(b.id||''));
}
export function classificationLabelMatches(record,preferences){
  const c=record.context;if(!c||!record.class_id)return false;
  const p=preferences||defaultClassificationLabelPreferences();
  const origin=c.applicability==='unresolved'?'unresolved':c.origin;
  return p.systems.includes(record.scheme)&&p.origins.includes(origin)&&p.contexts.includes(c.display_group||'unresolved')&&
    (c.applicability!=='not_applicable'||p.contexts.includes('unresolved'))&&c.review?.human!=='rejected';
}
/** Class is visible if at least one complete assertion matches. Pick its own
 * evidence first; never join facets or attach an unrelated main-assignment PDF.
 */
export function selectClassificationLabels(records,preferences){
  const p=normalizeClassificationLabelPreferences(preferences),selected=new Map();
  for(const record of records||[]){
    if(!classificationLabelMatches(record,p))continue;
    const key=record.scheme+'\0'+record.class_id,current=selected.get(key);
    if(!current||compareClassificationEvidence(record,current)<0)selected.set(key,record);
  }
  const order=Object.keys(systems);
  return [...selected.values()].sort((a,b)=>order.indexOf(a.scheme)-order.indexOf(b.scheme)||String(a.code).localeCompare(String(b.code),'de',{numeric:true}));
}

export function classificationLabelSettingsHTML(preferences,{escapeHTML,icon=''}={}){
  const h=escapeHTML||((value)=>String(value).replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]))),p=normalizeClassificationLabelPreferences(preferences);
  const group=(key,title,entries)=>`<fieldset><legend>${title}</legend><div class="classification-label-options">${Object.entries(entries).map(([value,label])=>`<label><input type="checkbox" data-class-label-setting="${key}" value="${h(value)}" ${p[key].includes(value)?'checked':''}><span>${h(label)}</span></label>`).join('')}</div></fieldset>`;
  return `<details class="classification-label-settings" data-class-label-settings><summary title="Sichtbare Klassifikationslabels einstellen">${icon}<span>Klassifikationslabels</span><span class="classification-label-preset-name">${isDefaultClassificationLabelPreferences(p)?'Prägend':'Individuell'}</span></summary><div class="classification-label-popover"><div class="classification-label-popover-head"><strong>Sichtbare Labels</strong><button type="button" data-class-label-close aria-label="Labeleinstellungen schließen">×</button></div><p>Diese Einstellung ändert die Beschriftungen. Maßnahmenfilter, Ergebnisanzahl und CSV-Auswahl bleiben davon unabhängig.</p><div class="classification-label-presets"><button type="button" class="btn small" data-class-label-preset="characteristic">Prägende Zuordnungen</button><button type="button" class="link-button" data-class-label-preset="reset">Zurücksetzen</button></div>${group('systems','Klassifikationssysteme',systems)}${group('origins','Herkunft',CONTEXT_ORIGIN_LABELS)}${group('contexts','Fachlicher Kontext',CONTEXT_DISPLAY_GROUP_LABELS)}<p class="help">Prägend: belegter Fördergegenstand, geregelte Bewirtschaftung oder Besatzanforderung aus der Maßnahme oder ihrem direkten Parent. Alternativen und Verbote bleiben gekennzeichnet. Alle Zuordnungen stehen in den Maßnahmendetails.</p></div></details>`;
}
