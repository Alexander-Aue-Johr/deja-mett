/** Eurostat selection conveniences; all statement contexts use the shared model. */
import {classificationContextText} from './classification-context.js';
export const ANIMAL_SCHEME='eurostat_animals';
// Search token only, never a taxonomy node or a canonical class ID.
export const UNMAPPED_ANIMAL='@unmapped';
export const ANIMAL_VIEW_LABELS=Object.freeze({husbandry:'Tierhaltung & Bewirtschaftung',other:'Weitere fachliche Bezüge',all:'Alle Nennungen'});
export function normalizeAnimalView(value,fallback='all'){return Object.hasOwn(ANIMAL_VIEW_LABELS,value)?value:fallback;}
export function selectedAnimalClasses(value){return [...new Set((Array.isArray(value)?value:value?[value]:[]).filter(v=>typeof v==='string'&&v.length<=200&&v.trim()).map(v=>v.trim()))].slice(0,64);}
export function animalViewMatches(record,view,policy){
 if(record.scheme!==ANIMAL_SCHEME)return false;
 const selected=normalizeAnimalView(view);if(selected==='all')return true;
 const roles=(policy?.views?.husbandry?.roles||['funding_object','management','stocking_requirement','payment_variant']).map(role=>role==='husbandry'?'funding_object':role);
 const practical=roles.includes((record.context||record.animalContext)?.role);
 return selected==='husbandry'?practical:!practical;
}
// Public compatibility helper for an imported older catalogue. It reads the
// same context object and never writes an animal-specific context model.
export function animalContextText(context,options){return classificationContextText(context,options);}

const reviewIndexes = new WeakMap();

function reviewIndex(review) {
  if (reviewIndexes.has(review)) return reviewIndexes.get(review);
  const groups = new Map();
  const issues = new Map();
  (review.measure_contexts || []).forEach((group, index) => {
    for (const id of group.measure_ids || []) groups.set(id, {...group, index});
  });
  (review.open_contexts || []).forEach((issue, index) => {
    for (const id of issue.measure_ids || []) {
      if (!issues.has(id)) issues.set(id, []);
      issues.get(id).push({...issue, index});
    }
  });
  const result = {groups, issues};
  reviewIndexes.set(review, result);
  return result;
}

export function animalReviewFor(catalogue, measure) {
  const review = catalogue.animal_review;
  if (!review) {
    return {status: 'not_reviewed', label: 'Tierkontext noch nicht geprüft', issues: [], limited: false};
  }
  const index = reviewIndex(review);
  const group = index.groups.get(measure.id);
  const issues = index.issues.get(measure.id) || [];
  const evidence = (measure._classificationEvidence || []).filter(item => item.scheme === ANIMAL_SCHEME);
  const pending = !group || group.status === 'not_reviewed';
  const open = issues.length > 0 || evidence.some(item => item.animalContext?.mapping_status === 'open');
  const gap = evidence.some(item => item.animalContext?.mapping_status === 'unmapped');
  let status = 'no_reference';
  if (pending) status = 'not_reviewed';
  else if (open) status = 'open';
  else if (gap) status = 'gap';
  else if (evidence.length) status = 'captured';

  const labels = {
    not_reviewed: 'Tierkontext noch nicht geprüft',
    open: 'Tierkontext geprüft · Zuordnung oder Geltung offen',
    gap: 'Tierkontext geprüft · Abdeckungslücke vorhanden',
    captured: 'Tierkontext geprüft · Tierbezüge erfasst',
    no_reference: 'Vorhandenen Kontext geprüft · keine Tiernennung erfasst',
  };
  return {
    status, label: labels[status], group, issues,
    limited: group?.status === 'reviewed_available_context_only',
    evidenceCount: evidence.length,
  };
}
