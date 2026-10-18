/** Source-grounded requirement applicability, independent of its semantic kind. */
import {isActiveAssignment,isActiveRequirement} from './requirement-lifecycle.js';
export const REQUIREMENT_SCOPE_LABELS = {
 direct:'Diese Maßnahme', parent:'Direkter Parent', common:'Gemeinsame Auflagen',
 unresolved:'Zuordnung prüfen',
};
export const REQUIREMENT_SCOPE_ORDER = ['direct','parent','common','unresolved'];

export function prepareRequirementScopes(catalogue, measures) {
 const model=catalogue.requirement_applicability||{groups:[],assignments:[]};
 const groups=new Map((model.groups||[]).map(g=>[g.id,g]));
 const byMeasure=new Map(measures.map(m=>[m.id,new Map()]));
 (model.assignments||[]).forEach((assignment,index)=>{
  if(!isActiveAssignment(assignment))return;
  for(const mid of assignment.measure_ids||[]){
   const entries=byMeasure.get(mid);if(!entries)continue;
   if(entries.has(assignment.requirement_id))throw new Error(`Doppelte Auflagenzuordnung: ${mid} / ${assignment.requirement_id}`);
   entries.set(assignment.requirement_id,{...assignment,index,group:groups.get(assignment.group_id)});
  }
 });
 for(const m of measures)m.requirementScopes=byMeasure.get(m.id);
 return {groups,byMeasure};
}

export function requirementScope(measure, requirement) {
 const explicit=measure.requirementScopes?.get(requirement.id);
 if(explicit)return explicit;
 // Legacy/imported data is never silently promoted to a proven direct rule.
 return {requirement_id:requirement.id,scope:requirement.kind==='general'?'common':'unresolved',
  label:requirement.kind==='general'?'Allgemeine Bedingungen':'Geltungsbereich noch nicht zugeordnet',
  reason:'Für diesen importierten Eintrag fehlt eine gesonderte Zuordnung des Geltungsbereichs.',
  method:'legacy_fallback',source_refs:requirement.source_refs||[]};
}

export function partitionRequirements(measure) {
 const result=Object.fromEntries(REQUIREMENT_SCOPE_ORDER.map(scope=>[scope,[]]));
 for(const requirement of measure.requirements||[]){
  if(!isActiveRequirement(requirement))continue;
  const assignment=requirementScope(measure,requirement);
  const scope=REQUIREMENT_SCOPE_ORDER.includes(assignment.scope)?assignment.scope:'unresolved';
  result[scope].push({requirement,assignment});
 }
 return result;
}

/** Only one list is visible; hidden panels remain addressable for PDF links. */
export function activateRequirementTab(root, scope, {focus=false}={}) {
 if(!root||!REQUIREMENT_SCOPE_ORDER.includes(scope))return false;
 const panels=[...root.querySelectorAll('[data-requirement-panel]')].filter(n=>n.dataset.requirementPanel);
 if(!panels.some(n=>n.dataset.requirementPanel===scope))return false;
 for(const panel of panels)panel.hidden=panel.dataset.requirementPanel!==scope;
 for(const button of root.querySelectorAll('[data-requirement-tab]')){
  const selected=button.dataset.requirementTab===scope;
  button.setAttribute('aria-selected',String(selected));button.setAttribute('tabindex',selected?'0':'-1');
  if(selected&&focus)button.focus?.({preventScroll:true});
 }
 return true;
}
