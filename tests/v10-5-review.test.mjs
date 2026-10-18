import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync,readdirSync} from 'node:fs';
import {REVIEW_SCOPE,validateReview,checkAdoptions,snapshotDescriptor} from '../web/js/review-model.js';
import {methodologyHTML} from '../web/js/review-methodology.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
const load=f=>JSON.parse(readFileSync(new URL('../'+f,import.meta.url),'utf8'));
const review=load('web/data/canonical/review/assignment-review.json');
const dir=new URL('../data/measures/',import.meta.url);const ms=readdirSync(dir).filter(f=>f.endsWith('.json')).map(f=>JSON.parse(readFileSync(new URL(f,dir),'utf8')));
const before=JSON.stringify(ms);
test('Workbook cases and clusters completely and uniquely referenced',()=>{
 assert.equal(validateReview(review),review);assert.equal(review.cases.length,90);assert.equal(review.cases.reduce((n,c)=>n+c.original_records.length,0),115);
 assert.equal(review.groups.length,3);assert.equal(review.groups.flatMap(g=>g.codes.flatMap(c=>c.clusters)).length,108);
 assert.equal(review.cases.filter(c=>c.assessment==='Handzuordnung').length,37);
});
test('Every comparison case points to a real edition, every PDF anchor exists',()=>{
 const mids=new Set(ms.map(m=>m.id)),annotations=new Map(load('data/annotations.json').map(a=>[a.id,a]));
 for(const c of review.cases){assert(mids.has(c.measure_id));assert(c.source_refs.length);for(const r of c.source_refs)assert(annotations.has(r));for(const p of c.cited_pages)assert(p.page>0);}
});
test('Three primary groups preserve original mismatch flags, no-match uses union',()=>{
 for(const g of review.groups)for(const code of g.codes)for(const cluster of code.clusters)for(const index of cluster.case_indices){
  const c=review.cases[index];if(g.id==='no_match')assert(c.no_match);else assert(c[g.id].includes(code.code));
 }
});
test('Hand acceptance: real current catalogue has 37 corrected editions, 75 added and 38 preexisting codes',()=>{
 const a=checkAdoptions(review,ms);assert.equal(a.rows,47);assert.equal(a.measures,37);assert.equal(a.corrected,37);assert.equal(a.already,0);assert.equal(a.missing.length,0);assert.equal(a.addedCodes,75);assert.equal(a.existingCodes,38);assert.equal(a.extra.length,0);
 assert.equal(JSON.stringify(ms),before);
});
test('Adoption checker exposes deliberate missing code without mutating data',()=>{
 const copy=structuredClone(ms);const id=review.cases.find(c=>c.assessment==='Handzuordnung').measure_id;
 copy.find(m=>m.id===id).classifications.find(c=>c.scheme==='jrc_csp').class_ids=[];
 const a=checkAdoptions(review,copy);assert.equal(a.missing.length,1);assert.equal(a.missing[0].case.measure_id,id);assert(a.missing[0].missing.length>0);assert.equal(JSON.stringify(ms),before);
});
test('Additional current codes are not reported as exact acceptance',()=>{
 const copy=structuredClone(ms),id=review.cases.find(c=>c.assessment==='Handzuordnung').measure_id;
 copy.find(m=>m.id===id).classifications.find(c=>c.scheme==='jrc_csp').class_ids.push('jrc-csp:OLIV');
 assert.equal(checkAdoptions(review,copy).extra.length,1);
});
test('Already matching is distinguished from documented correction',()=>{
 const one=structuredClone(review);one.cases=one.cases.filter(c=>c.assessment==='Handzuordnung').slice(0,1);
 one.cases[0].approval.recorded_change.before_codes=one.cases[0].approval.recommended_codes;
 assert.equal(checkAdoptions(one,ms).already,1);assert.equal(checkAdoptions(one,ms).corrected,0);
});
test('Old code buttons use the real analysis record, never an invented current assignment',()=>{
 for(let i=0;i<review.cases.length;i++)for(const f of ['hand_codes','previous_codes'])for(const code of review.cases[i][f]){
  const d=snapshotDescriptor(review,i,f,code);assert.equal(valueAtPointer(review,d.focusPointer),code);assert.equal(valueAtPointer(review,d.pointer).measure_id,d.measureId);assert(d.file.includes('/review/'));
 }
});
test('B20 and B21 original incorrect reasons remain unchanged, with separate PDF contradiction warning',()=>{
 for(const id of ['by-2014-b20-2015','by-2014-b21-2015']){const c=review.cases.find(x=>x.measure_id===id);assert(c.rationale.includes('ausgeschlossen')||c.rationale.includes('nicht förderfähig'));assert.match(c.review_note.text,/Streuwiesen/);assert.match(c.review_note.text,/förderfähiger/);assert(c.source_refs.includes('a-460f846150df124d'));}
});
test('Methodology does not redefine DCOW; includes observations, hypotheses and recommendations',()=>{
 const html=methodologyHTML(review);assert(html.includes('DCOW hat dadurch keine andere Definition'));assert(html.includes('Plausibles Risiko'));assert(html.includes('Diskussionsvorschlag'));assert(html.includes('Raufutterfresser'));assert(html.includes('any_of'));
 const ids=[...html.matchAll(/href="#measure\?id=([^"&]+)/g)].map(m=>decodeURIComponent(m[1]));const all=new Set(ms.map(m=>m.id));for(const id of ids)assert(all.has(id),id);
});
test('Exact JRC scope notice is included and no automatic data change',()=>{
 assert(REVIEW_SCOPE.startsWith('Der bisherige KI-Abgleich konzentriert sich bewusst auf JRC-CSP.'));assert(REVIEW_SCOPE.endsWith('Der eigenständige JRC-Abgleich ist ein nächster Schritt.'));
 const html=readFileSync(new URL('../web/js/review-page.js',import.meta.url),'utf8');assert(!html.includes('Historie'));assert(!html.includes('history'));assert(!html.includes('data-filter='));
});

test('Methodology footnotes do not replace the SPA hash route',()=>{const html=methodologyHTML(review);assert(!html.includes('href="#review-source-'));assert(html.includes('data-review-scroll="review-source-capri"'));});
