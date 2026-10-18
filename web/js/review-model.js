/** Read-only operations: no classification, catalogue or version is changed. */
export const REVIEW_FILE = 'data/review/assignment-review.json';
export const REVIEW_URL = 'data/canonical/review/assignment-review.json';
export const REVIEW_SCOPE = 'Der bisherige KI-Abgleich konzentriert sich bewusst auf JRC-CSP. Zwar enthält die Excel-Datei auch JRC-Abweichungen, die KI-Begründungen beziehen sich jedoch ausschließlich auf JRC-CSP. Ziel war es, zunächst mit einem begrenzten Aufgabenpaket die Vollständigkeit und Nachvollziehbarkeit der KI-Prüfung zu testen, bevor die wesentlich umfangreichere JRC-Klassifikation bearbeitet wird. Der eigenständige JRC-Abgleich ist ein nächster Schritt.';
const sorted = xs => [...new Set(xs)].sort((a,b)=>a.localeCompare(b,'de',{numeric:true}));
export function currentCSP(measure) {
 return sorted((measure?.classifications||[]).filter(c=>c.scheme==='jrc_csp').flatMap(c=>c.class_ids||[]).map(id=>id.split(':').at(-1)));
}
export function checkAdoptions(review, measures) {
 const byId = measures instanceof Map ? measures : new Map(measures.map(m=>[m.id,m]));
 const entries = review.cases.filter(c=>c.assessment==='Handzuordnung').map(c=>{
  const approval=c.approval, measure=byId.get(c.measure_id);
  const expected=sorted(approval?.recommended_codes||c.hand_codes), actual=currentCSP(measure);
  const old=sorted(approval?.recorded_change?.before_codes || c.previous_codes);
  const proof=approval?.recorded_change;
  const missing=expected.filter(code=>!actual.includes(code)),extra=actual.filter(code=>!expected.includes(code));
  const already=expected.filter(code=>old.includes(code)&&actual.includes(code));
  const added=expected.filter(code=>!old.includes(code)&&actual.includes(code));
  const proven = !!proof && expected.every(code=>proof.after_codes.includes(code));
  const status=!measure?'measure_missing':missing.length?'missing':extra.length?'extra':
      !added.length?'already':proven?'corrected':'matching_without_proof';
  return {case:c,expected,actual,old,missing,extra,already,added,proven,status,
    conditional:approval?.conditional_codes||[]};
 });
 return {entries,measures:entries.length,rows:entries.reduce((n,e)=>n+e.case.original_records.length,0),
  missing:entries.filter(e=>['missing','measure_missing'].includes(e.status)),
  already:entries.filter(e=>e.status==='already').length,
  corrected:entries.filter(e=>e.status==='corrected').length,
  unproven:entries.filter(e=>e.status==='matching_without_proof').length,
  extra:entries.filter(e=>e.extra.length),
  existingCodes:entries.reduce((n,e)=>n+e.already.length,0),
  addedCodes:entries.reduce((n,e)=>n+e.added.length,0)};
}
export function validateReview(review) {
 if(review?.schema_version!=='1.0'||!Array.isArray(review.cases)||!Array.isArray(review.groups))throw new Error('Unbekanntes Format des Zuordnungsabgleichs.');
 const clusters=new Set(),seen=new Set();
 for(const g of review.groups)for(const code of g.codes)for(const c of code.clusters){
  if(!/^[a-z0-9_-]{1,150}$/.test(c.id)||clusters.has(c.id))throw new Error('Ungültige Clusterkennung.');
  clusters.add(c.id);
  for(const i of c.case_indices){if(!Number.isInteger(i)||!review.cases[i])throw new Error('Ungültiger Maßnahmenverweis.');seen.add(i);}
 }
 if(seen.size!==review.cases.length)throw new Error('Nicht alle Abweichungen sind einem Cluster zugeordnet.');
 if(review.preference_groups){
  const displayed=new Set(), ids=new Set();
  for(const p of review.preference_groups)for(const g of p.groups)for(const co of g.codes)for(const cl of co.clusters){
   if(!/^[a-z0-9_-]{1,150}$/.test(cl.id)||ids.has(cl.id))throw new Error('Ungültige Anzeigegruppe.');ids.add(cl.id);
   for(const i of cl.case_indices){if(!review.cases[i]||review.cases[i].assessment!==p.assessment)throw new Error('Bewertung und Gruppe passen nicht zusammen.');displayed.add(i);}
  }
  if(displayed.size!==review.cases.length)throw new Error('Nicht alle Bewertungen werden angezeigt.');
 }
 return review;
}
/** Snapshot codes stay on the snapshot; they are never made current assignments. */
export function snapshotDescriptor(review,index,field,code) {
 const c=review.cases[index];if(!c||!['hand_codes','previous_codes'].includes(field))return null;
 const pos=c[field].indexOf(code);if(pos<0)return null;
 return {file:REVIEW_FILE,pointer:'/cases/'+index,focusPointer:`/cases/${index}/${field}/${pos}`,
  measureId:c.measure_id,fieldId:`review-${c.id}-${field}-${code}`,label:`${field==='hand_codes'?'Handzuordnung':'Deja METT im Excel-Vergleich'}: ${code} · ${c.code}`,
  refs:c.source_refs||[],kind:'review_snapshot'};
}
