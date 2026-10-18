#!/usr/bin/env node
/** Validate actual render functions against canonical V8 data; no browser painting. */
import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import vm from 'node:vm';
import * as model from '../web/js/model.js';
import * as locator from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const files=new Map(), errors=[];
const check=(ok,message)=>{if(!ok)errors.push(message);};
const catalogue={...read('data/metadata.json')};
for(const key of ['regions','periods','requirements','relations','annotations','documents','vocabularies','requirement_applicability','classification_assertions']) {
 const file=`data/${key}.json`,raw=read(file);files.set(file,raw);catalogue[key]=raw;
}
catalogue.measures=fs.readdirSync('data/measures').filter(f=>f.endsWith('.json')).sort().map(f=>{const file='data/measures/'+f,raw=read(file);files.set(file,raw);return raw;});
catalogue.canonicalFiles=[...files.keys()];
const prepared=model.prepareCatalogue(catalogue),index=locator.createDetailIndex(prepared);
const retired=new Set(catalogue.requirements.filter(r=>r.lifecycle?.status==='superseded').map(r=>r.id));
const counters={canonical_descriptors:0,classification_assertion_pointers:0,active_scope_pointers:0,history_pointers:0,pdf_reference_checks:0,rendered_measures:0,rendered_detail_anchors:0,rendered_json_buttons:0,retired_measure_link_redirects:0};
for(const entry of index.entries.values()) {
 counters.canonical_descriptors++;
 let actual;
 try{actual=valueAtPointer(files.get(entry.file),entry.pointer);}catch(error){errors.push(`${entry.measureId}/${entry.fieldId}: invalid pointer ${entry.file}#${entry.pointer}: ${error.message}`);continue;}
 if(['requirement','source_context','structured_fact','structured_rule','payment','relation'].includes(entry.kind))check(actual?.id===entry.fieldId,`${entry.fieldId}: canonical object mismatch`);
 if(entry.kind==='classification_assertion'){counters.classification_assertion_pointers++;check(actual?.id===entry.fieldId.slice('classification-assertion:'.length)&&actual.measure_ids.includes(entry.measureId),`${entry.fieldId}: classification pointer or owner mismatch`);}
 if(entry.kind==='requirement_scope') {counters.active_scope_pointers++;check(actual.requirement_id===entry.requirementId&&actual.measure_ids.includes(entry.measureId)&&actual.scope===entry.requirementTab&&actual.lifecycle?.status!=='superseded',`${entry.fieldId}: scope pointer mismatch`);}
 if(entry.kind==='requirement_history') {counters.history_pointers++;check(actual.id===entry.historyRequirementId&&retired.has(actual.id)&&!entry.refs.length,`${entry.fieldId}: history pointer not retired record`);}
 else check(!retired.has(entry.fieldId)&&!retired.has(entry.requirementId),`${entry.fieldId}: retired active descriptor`);
 for(const ref of entry.refs){counters.pdf_reference_checks++;const ann=prepared.annotationById.get(ref);check(ann&&!ann.historical_only,`${entry.fieldId}: missing or historical-only active PDF ref ${ref}`);}
}
for(const m of prepared.measures){
 check(m.requirements.every(r=>!retired.has(r.id)),`${m.id}: retired active requirement`);
 for(const [old,targets]of m.retiredRequirementTargets){counters.retired_measure_link_redirects++;const d=index.resolve({measureId:m.id,fieldId:old});check(d?.redirectedFrom===old&&targets.includes(d.fieldId)&&m.requirements.some(r=>r.id===d.fieldId)&&model.requirementScope(m,m.requirements.find(r=>r.id===d.fieldId)).scope===d.requirementTab,`${m.id}/${old}: bad scoped redirect`);}
}
const appSource=fs.readFileSync('web/js/app.js','utf8').replace(/^import .*;\s*$/gm,'').replace(/^boot\(\);\s*$/gm,'');
const context=vm.createContext({...model,...locator,h:model.escapeHTML,URLSearchParams,console,setTimeout,clearTimeout,catalogInput:catalogue,document:{getElementById:()=>({addEventListener(){}}),querySelector:()=>null},window:{addEventListener(){}},history:{replaceState(){}}});
vm.runInContext(appSource+`\ndata=prepareCatalogue(catalogInput);detailIndex=createDetailIndex(data);globalThis.ui={measureHTML(id,field='',tab=''){route={name:'measure',params:new URLSearchParams({id,field,tab})};renderMeasure();return app.innerHTML;}};`,context);
for(const m of prepared.measures) {
 const html=context.ui.measureHTML(m.id),anchors=new Set([...html.matchAll(/data-detail-anchor="([^"]+)"/g)].map(x=>x[1]));counters.rendered_measures++;counters.rendered_detail_anchors+=anchors.size;
 for(const entry of index.byMeasure.get(m.id)||[])if(entry.refs.length)check(anchors.has(model.escapeHTML(entry.anchorField||entry.fieldId)),`${m.id}/${entry.fieldId}: missing actual rendered source anchor`);
 for(const tag of html.matchAll(/<button\b[^>]*class="json-button"[^>]*>/g)) {
  counters.rendered_json_buttons++;const attrs=Object.fromEntries([...tag[0].matchAll(/([\w-]+)="([^"]*)"/g)].map(x=>[x[1],x[2]]));
  const d=index.get(attrs['data-measure'],attrs['data-json-field']);check(d&&attrs.title===model.escapeHTML(d.file+' #'+d.pointer),`${m.id}: JSON button points to wrong canonical descriptor ${attrs['data-json-field']}`);
 }
 check(![...retired].some(id=>anchors.has(id)),`${m.id}: retired requirement rendered as normal anchor`);
}
const mid='by-2014-h33-2015',old='req-de8697ea62044144',current='req-34b3acb45b33fb9d',h33=prepared.byId.get(mid),resolved=index.resolve({measureId:mid,fieldId:old});
const html=context.ui.measureHTML(mid,old,'direct');
check(resolved?.fieldId===current&&resolved.pointer==='/1302'&&resolved.requirementTab==='common','H33 old route did not resolve current common requirement');
check(/data-requirement-tab="common"[^>]*aria-selected="true"/.test(html),'H33 requested direct tab incorrectly overrode old-link common target');
check(/<div role="tabpanel"[^>]*data-requirement-panel="common"[^>]*>/.test(html)&&!/<div role="tabpanel"[^>]*data-requirement-panel="common"[^>]*\shidden/.test(html),'H33 common panel hidden');
check(html.includes('Der verlinkte ältere Datensatz wurde abgelöst.'),'H33 redirect disclosure absent');
check(!html.includes(`data-detail-anchor="${old}"`),'H33 retired rule rendered');
check(html.includes(`data-json-field="history:${old}"`)&&html.includes('data/requirements.json #/1305'),'H33 old source JSON inaccessible');
check(model.partitionRequirements(h33).common.filter(x=>x.requirement.id===current).length===1,'H33 0.05ha source not exactly once in common list');
check(model.filterMeasures([h33],{q:'Trägerkriterien und Teich-Sonderbestimmungen'}).length===0,'H33 unsupported retired qualifier remains searchable');
const reviewedFiles=['web/js/classification-model.js','web/js/csv-export.js','tools/validate_classification_assertions.py','web/js/filter-model.js','web/js/requirement-lifecycle.js','web/js/model.js','web/js/requirement-scope.js','web/js/detail-locator.js','web/js/app.js','web/js/json-viewer.js','web/js/source-workspace.js','tools/validate_requirement_lifecycle.py','tools/validate_applicability.py','tools/validate_subject_model.py'];
const report={status:errors.length?'failed':'passed',method:'actual_detail_render_and_pointer_review_v8',reviewed_at:'2026-10-08',...counters,h33:{measure_id:mid,old_requirement_id:old,old_pointer:'/1305',current_requirement_id:current,current_pointer:'/1302',target_tab:resolved?.requirementTab,explicit_conflicting_tab_test:'direct',retired_text_excluded_from_search:true},source_interpretation:{editorial_lifecycle_independent_of_funding_period:true,no_additional_full_source_audit:true},limitations:['Actual render functions and DOM fixture were checked, not native browser layout, scrolling animation timing, or browser paint performance.'],errors,reviewed_file_sha256:Object.fromEntries(reviewedFiles.map(f=>[f,crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')])),canonical_requirements_sha256:crypto.createHash('sha256').update(fs.readFileSync('data/requirements.json')).digest('hex')};
fs.writeFileSync('docs/audit_v8/all_detail_render_review.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({status:report.status,...counters,errors:errors.slice(0,30),error_count:errors.length}));
process.exitCode=errors.length?1:0;
