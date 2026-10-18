import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {ReviewFeedback,reviewEndpoint} from '../web/js/review-feedback.js';
import {validateReview} from '../web/js/review-model.js';
import {methodologyHTML} from '../web/js/review-methodology.js';
const review=JSON.parse(readFileSync(new URL('../web/data/canonical/review/assignment-review.json',import.meta.url),'utf8'));
const groups=review.preference_groups, clusters=groups.flatMap(p=>p.groups.flatMap(g=>g.codes.flatMap(c=>c.clusters)));
const storage=new Map();
globalThis.localStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)};
globalThis.window={addEventListener(){}};globalThis.document={baseURI:'https://example.org/deja-mett/'};
const root={addEventListener(){},querySelector(){return null;}};

test('API resolves under existing proxy prefix, independent of SPA hash',()=>{
 for(const base of ['https://example.org/deja-mett/','https://example.org/deja-mett/index.html#reconciliation'])assert.equal(reviewEndpoint(base).href,'https://example.org/deja-mett/api/review/comments');
 assert.equal(reviewEndpoint('http://localhost:8765/').href,'http://localhost:8765/api/review/comments');
});
test('Injected native-style fetch is called with the global receiver, never ReviewFeedback as this',async()=>{
 let receiver;
 const f=new ReviewFeedback({root,notify(){},fetchImpl:function(url){receiver=this;return Promise.resolve(new Response(JSON.stringify({clusters:{}})));}});
 await f.load();assert.equal(receiver,globalThis);assert.equal(f.loadError,'');
});
test('Backend JSON errors retain useful diagnosis rather than falsely declaring missing backend',async()=>{
 const f=new ReviewFeedback({root,notify(){},fetchImpl:async()=>new Response(JSON.stringify({error:'Die öffentliche Dashboard-Adresse ist noch nicht hinterlegt.'}),{status:403})});
 await f.load();assert.match(f.loadError,/Dashboard-Adresse/);assert(!f.loadError.includes('API-Backends'));
});
test('Preference grouping retains the original verdict and 115 source rows',()=>{
 assert.deepEqual(groups.map(p=>p.assessment),['Deja METT','Handzuordnung','Beide zu korrigieren','Nicht eindeutig entscheidbar']);
 assert.deepEqual(groups.map(p=>p.case_count),[42,37,9,2]);assert.deepEqual(groups.map(p=>p.row_count),[51,47,14,3]);
 for(const p of groups){assert.deepEqual(p.groups.map(g=>g.id),['missing_hand','missing_deja','no_match']);for(const g of p.groups)for(const co of g.codes)for(const c of co.clusters)for(const i of c.case_indices)assert.equal(review.cases[i].assessment,p.assessment);}
 assert.equal(validateReview(review),review);
});
test('Only the mixed cluster is split; prior identifiers can be mapped safely',()=>{
 assert.equal(clusters.length,109);assert.equal(new Set(clusters.map(c=>c.id)).size,109);
 const aliases=clusters.filter(c=>c.legacy_id);assert.equal(aliases.length,2);
 assert(aliases.every(c=>c.legacy_id==='no_match--gras--partial_title'));
 const oldIds=new Set(review.groups.flatMap(g=>g.codes.flatMap(c=>c.clusters.map(c=>c.id))));assert.equal(clusters.filter(c=>oldIds.has(c.id)).length,107);
});
test('All discussion cases retain actual measure editions and exact PDF evidence',()=>{
 const refs=new Map(JSON.parse(readFileSync(new URL('../data/annotations.json',import.meta.url))).map(a=>[a.id,a]));
 for(const c of review.consistency_analysis.cases){
  const measure=JSON.parse(readFileSync(new URL('../data/measures/'+c.measure_id+'.json',import.meta.url),'utf8'));
  assert.equal(measure.id,c.measure_id);assert(c.source_refs.length);
  for(const r of c.source_refs)assert(refs.has(r));
  for(const e of c.evidence){const source=refs.get(e.id);assert(source);for(const field of ['doc','page','quote'])assert.equal(e[field],source[field]);}
 }
});
test('Recalled sheep-only counterexample is not claimed as found; matched B40 is included',()=>{
 const a=review.consistency_analysis;assert.equal(a.checked_scope.exact_optional_sheep_only_counterexample_confirmed,false);
 const b40=a.cases.find(c=>c.code==='B40');assert.deepEqual(b40.hand_codes,['GRAS']);assert(b40.source_refs.includes('a-df6ebd35ba81bfcf'));
 assert.deepEqual(a.checked_scope.divergent_hand_sets_same_matched_edition,[]);
});
test('Discussion preserves year uncertainty, original suffixes and documented AI counterevidence',()=>{
 const all=JSON.stringify(review.consistency_analysis);for(const s of ['2018','2022','OPRMo','Streuwiesen','B40'])assert(all.includes(s));assert.equal(review.consistency_analysis.findings.length,8);
});
test('Surrounding page copy does not mention meetings or the rejected disclaimer',()=>{
 const texts=[methodologyHTML(review),...clusters.map(c=>[c.title,c.observation,c.question,c.relation,c.evidence,c.scope].join(' '))].join(' ');
 assert(!/meeting|jour fixe|im gespräch|im meeting|wurde.*besprochen|Umsetzungsprüfung|fachliche Freigabe/i.test(texts));
 const page=readFileSync(new URL('../web/js/review-page.js',import.meta.url),'utf8');assert(!/Historie|history|Umsetzungsprüfung|fachliche Freigabe|data-filter=/i.test(page));
});
test('Local drafts from the only split cluster remain available without overwriting newer draft',()=>{
 storage.clear();storage.set('deja-mett.review.draft.old',JSON.stringify({author:'Anna',comment:'Originalentwurf',revision:2}));
 const f=new ReviewFeedback({root,notify(){}});f.clusterAliases={next:'old',other:'old'};
 assert.equal(f.editor('next').comment,'Originalentwurf');
 storage.set('deja-mett.review.draft.other',JSON.stringify({author:'Ben',comment:'Neuer Entwurf',revision:3}));assert.equal(f.editor('other').comment,'Neuer Entwurf');
});
