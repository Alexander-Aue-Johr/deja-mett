#!/usr/bin/env node
/** Original HTTP-delivered app boot/events with explicit DOM and workspace fixtures. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {createFilterHarness} from '../tests/helpers/filter-harness.mjs';
import {valueAtPointer} from '../web/js/json-viewer.js';
import {CSV_COLUMNS,measuresToCSV} from '../web/js/csv-export.js';

const args=process.argv.slice(2);
function argument(name,fallback){const index=args.indexOf(name);return index<0?fallback:args[index+1];}
const baseURL=argument('--url');
if(!baseURL)throw new Error('Use --url with the running application; use run_v10_interactions.py to start it.');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.resolve(argument('--report',path.join(root,'docs/qa/interactions-v10.json')));
const h=await createFilterHarness({baseURL});
const checks=[],union=(...lists)=>[...new Set(lists.flat())].sort();
const snapshot=()=>({state:h.state(),url:h.hash(),ids:h.ids()});
const fields=()=>[...h.panel().matchAll(/data-class-facet-group="([^"]*)"/g)].map(match=>match[1]);
const decodeHTML=value=>value.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>');
function renderMatches(){const ids=h.ids();assert.deepEqual(h.renderedIds(),ids,'All original rendered result pages must match the executed selection.');return ids;}
function query(scheme,code){h.setRoute('measures');h.change('filter',scheme,code);return renderMatches();}
function saveCheck(name,details={}){const item={name,result:'passed',...details};checks.push(item);console.log(JSON.stringify({name,result:'passed',...Object.fromEntries(Object.entries(details).filter(([key])=>key.endsWith('_count')))}));}
function restoreRoute(route,url,ids){h.setRoute(route,url.split('?').slice(1).join('?'));assert.deepEqual(route==='combinations'?h.comboIds():h.ids(),ids);}

assert.equal(h.catalogue.release_version,'10.0.0');
const unfiltered=renderMatches(),live=new Set(unfiltered);
assert.ok(unfiltered.length>400,'The full supplied catalogue must have booted.');
assert.deepEqual(h.state().classFacets,{});
saveCheck('original_http_boot_and_all_result_pages',{measure_count:unfiltered.length});

// These are genuine offered checkbox values and original delegated change events.
const f112=query('jrc','jrc:F112');
assert.ok(f112.length>10);
assert.deepEqual(fields().sort(),['exception','material']);
const exceptionValue='exception:documented:solid_manure_hoof_cloven_dcecbe32';
const offeredExceptions=h.classificationControls('jrc','exception').map(option=>option.value);
assert.ok(offeredExceptions.includes(exceptionValue));
assert.ok(offeredExceptions.includes('exception:reviewed_none'));
h.classificationCheckbox('jrc','exception',exceptionValue);
const manure=snapshot();renderMatches();
assert.ok(manure.ids.includes('by-2023-p22'));
assert.ok(manure.ids.length<f112.length&&manure.ids.length<10);
h.classificationCheckbox('jrc','exception',exceptionValue,false);
h.classificationCheckbox('jrc','exception','exception:reviewed_none');
const reviewedNone=snapshot();renderMatches();
assert.ok(reviewedNone.ids.length>0&&reviewedNone.ids.length<10);
assert.ok(!reviewedNone.ids.includes('by-2023-p22'));
assert.ok(!reviewedNone.ids.some(id=>manure.ids.includes(id)));
saveCheck('f112_source_specific_exceptions',{category_count:f112.length,documented_exception_count:manure.ids.length,
  reviewed_no_exception_count:reviewedNone.ids.length,offered_exception_values:offeredExceptions,documented_query:manure,
  reviewed_no_exception_query:reviewedNone,meaning_of_none:'Explicitly reviewed absence; never inferred from an unreviewed or missing list.'});

const oani=query('jrc_csp','jrc-csp:OANI');
assert.deepEqual(fields().sort(),['action','species']);
h.classificationCheckbox('jrc_csp','species','species:horse');
const horses=snapshot();renderMatches();
h.classificationCheckbox('jrc_csp','species','species:horse',false);
h.classificationCheckbox('jrc_csp','species','species:camelid');
const camelids=snapshot();renderMatches();
h.classificationCheckbox('jrc_csp','species','species:horse');
const either=snapshot();renderMatches();
assert.ok(horses.ids.length&&camelids.ids.length);
assert.deepEqual(either.ids,union(horses.ids,camelids.ids),'Checkboxes in one facet use OR.');
assert.deepEqual([...either.state.classFacets.jrc_csp.species].sort(),['species:camelid','species:horse']);
const restoredFacets=h.readFilters(either.url.split('?')[1]).classFacets;
assert.deepEqual(restoredFacets,either.state.classFacets);
restoreRoute('measures',either.url,either.ids);renderMatches();
h.classificationCheckbox('jrc_csp','species','species:horse',false);
assert.deepEqual(h.ids(),camelids.ids,'Removing one checkbox keeps the other value active.');
saveCheck('oani_species_or_and_url_roundtrip',{category_count:oani.length,horse_count:horses.ids.length,camelid_count:camelids.ids.length,
  union_count:either.ids.length,horses,camelids,either,offered_facets:['species','action']});

// Hierarchy expectation uses the explicit parent graph and direct record memberships,
// independently of the application's descendant-matching helper.
const parentOf=new Map(h.catalogue.classification_filter_policy.hierarchy.jrc.nodes.map(node=>[node.id,node.parent]));
function isDescendant(code,parent){const seen=new Set();while(code&&!seen.has(code)){if(code===parent)return true;seen.add(code);code=parentOf.get(code);}return false;}
function directCodes(measure){return union(...(measure.classifications||[]).filter(row=>row.scheme==='jrc').map(row=>row.class_ids||[]),
  (measure._classificationEvidence||[]).filter(row=>row.scheme==='jrc').map(row=>row.class_id));}
const expectedDirect=h.catalogue.measures.filter(m=>live.has(m.id)&&directCodes(m).includes('jrc:P21X')).map(m=>m.id).sort();
const expectedDescendants=h.catalogue.measures.filter(m=>live.has(m.id)&&directCodes(m).some(code=>isDescendant(code,'jrc:P21X'))).map(m=>m.id).sort();
const p21=query('jrc','jrc:P21X');
assert.deepEqual(p21,expectedDescendants);
assert.equal(h.state().classHierarchy.jrc,'descendants');
assert.deepEqual(h.classificationControls('jrc').map(option=>option.value),['descendants','direct']);
h.classificationHierarchy('jrc','direct');
const direct=snapshot();renderMatches();
assert.deepEqual(direct.ids,expectedDirect);assert.ok(direct.ids.length<p21.length);
assert.equal(h.readFilters(direct.url.split('?')[1]).classHierarchy.jrc,'direct');
restoreRoute('measures',direct.url,direct.ids);
h.classificationHierarchy('jrc','descendants');assert.deepEqual(h.ids(),p21);
const leaf=query('jrc','jrc:P211');assert.ok(leaf.length&&leaf.length<11);assert.deepEqual(fields(),[]);
assert.ok(leaf.every(id=>p21.includes(id)));
saveCheck('jrc_explicit_hierarchy',{descendants_count:p21.length,direct_count:direct.ids.length,leaf_count:leaf.length,
  descendants_ids:p21,direct_query:direct,leaf_ids:leaf,expectation:'Union of explicit parent-graph descendants and direct canonical memberships; no string-prefix approximation.'});

const g24=query('jrc','jrc:G24');
assert.ok(g24.length>0);assert.deepEqual(fields(),[]);
assert.deepEqual(h.classificationControls('jrc'),[]);
saveCheck('g24_no_unhelpful_subfilters',{measure_count:g24.length,ids:g24,
  expectation:'The category has no differentiating policy-approved fields; no generic modality/time/context menu is manufactured.'});

// Existing conditions are still accessible, retain the blank first characteristic,
// and can use the original AND/OR connector separately from category checkboxes.
h.setRoute('measures');h.click('action','add-rule');
assert.equal(h.state().rules[0].dimension,'');h.click('remove',0);
h.addAnimal('goat');const goatIds=renderMatches();
h.reset();h.addAnimal('sheep');const sheepIds=renderMatches();
h.reset();h.addAnimal('goat');h.addAnimal('sheep','or');
const animalAlternative=snapshot();renderMatches();
assert.deepEqual(animalAlternative.ids,union(goatIds,sheepIds));
assert.deepEqual(h.readFilters(animalAlternative.url.split('?')[1]).rules,animalAlternative.state.rules);
saveCheck('existing_condition_filters_and_connectors',{goat_count:goatIds.length,sheep_count:sheepIds.length,
  union_count:animalAlternative.ids.length,query:animalAlternative,first_characteristic_is_all:true});

// Actual CSV action creates a Blob and clicks an anchor. The fixture captures that
// download; row/column contents are checked independently and against the formatter.
function parseCSV(text){
  assert.ok(text.startsWith('\uFEFF'));return text.slice(1).trimEnd().split('\r\n').map(line=>{
    assert.match(line,/^"/);const cells=[...line.matchAll(/"((?:[^"]|"")*)"(?:;|$)/g)].map(match=>match[1].replace(/""/g,'"'));
    assert.equal(cells.length,CSV_COLUMNS.length);return cells;
  });
}
async function verifyCSV(ids,name){
  h.click('action','export-csv');const download=(await h.downloads()).at(-1);
  assert.ok(download.clicked);assert.equal(download.filename,'deja-mett-massnahmen.csv');
  const text=download.bytes.toString('utf8'),rows=parseCSV(text),expectedSet=new Set(ids);
  assert.deepEqual(rows[0],CSV_COLUMNS.map(column=>column.label));
  assert.equal(rows.length,ids.length+1);
  assert.deepEqual(rows.slice(1).map(row=>row[0]).sort(),ids);
  assert.ok(CSV_COLUMNS.every(column=>!['requirements','facets','facts'].includes(column.key)));
  const actualOrdered=rows.slice(1).map(row=>h.catalogue.byId.get(row[0]));
  assert.ok(actualOrdered.every(measure=>expectedSet.has(measure.id)));
  assert.equal(text,measuresToCSV(actualOrdered,h.catalogue));
  const result={context:name,row_count:ids.length,column_count:rows[0].length,
    sha256:crypto.createHash('sha256').update(download.bytes).digest('hex'),ids};
  return result;
}
const selectedCSV=await verifyCSV(animalAlternative.ids,'measures: existing OR conditions');
h.reset();assert.deepEqual(renderMatches(),unfiltered);
assert.equal(h.hash(),'#measures');assert.deepEqual(h.state().classFacets,{});
assert.deepEqual(h.state().rules,[]);assert.equal(h.state().classHierarchy.jrc,'descendants');
for(const scheme of ['capri','jrc','jrc_csp'])assert.equal(h.state()[scheme],'');
const allCSV=await verifyCSV(unfiltered,'measures: no active filters, all pages');
saveCheck('actual_csv_download_and_reset',{selected_count:selectedCSV.row_count,all_count:allCSV.row_count,columns:CSV_COLUMNS.map(column=>column.label),exports:[selectedCSV,allCSV]});

// Validate short code labels from actual catalogue-row HTML and the detail hero.
h.click('page',1);
const articles=[...h.html('catalogue-results').matchAll(/<article class="measure-grid measure-row">([\s\S]*?)<\/article>/g)];
let tagCount=0;
for(const [,article] of articles){
  const id=decodeURIComponent(article.match(/class="measure-title" href="#measure\?id=([^"&]+)/)[1]);
  const measure=h.catalogue.byId.get(id);
  for(const scheme of ['capri','jrc','jrc_csp']){
    const expected=union(...(measure.classifications||[]).filter(row=>row.scheme===scheme).map(row=>row.class_ids||[]),
      (measure._classificationEvidence||[]).filter(row=>row.scheme===scheme).map(row=>row.class_id)).map(code=>code.split(':').at(-1)).sort();
    const spans=[...article.matchAll(new RegExp('<span class="tag class-code class-code-'+scheme+'"([^>]*)>([^<]*)<\\/span>','g'))];
    assert.deepEqual(spans.map(match=>decodeHTML(match[2])).sort(),expected,id+' '+scheme);
    for(const span of spans){assert.match(span[1],/title="[^"]+"/);assert.match(span[1],/aria-label="[^"]+"/);}
    tagCount+=spans.length;
  }
}
h.setRoute('measure','id=by-2023-p22');
const detailHeader=h.html().split('<div class="detail-grid"')[0];
assert.match(detailHeader,/class-code-jrc"[^>]*>F112<\/span>/);
saveCheck('short_classification_tags_in_original_html',{rendered_page_measure_count:articles.length,short_tag_count:tagCount,
  detail_measure_id:'by-2023-p22',scope:'One full original catalogue page plus P22 detail hero; titles/ARIA retain full classification context.'});

// Fetch the canonical JSON itself; segment targets are verified against these bytes,
// not a substituted view-model fact. The workspace records actual handler routing.
const canonicalResponse=await fetch(new URL('data/canonical/requirements.json',baseURL));assert.ok(canonicalResponse.ok);
const canonicalBytes=Buffer.from(await canonicalResponse.arrayBuffer());
assert.ok(canonicalBytes.equals(fs.readFileSync(path.join(root,'data/requirements.json'))));
const canonical=JSON.parse(canonicalBytes);
function checkSegment(factId,absolutePointer,expectedValue,event='click'){
  const callsBefore=h.sourceCalls().length;h.factSegment(factId,absolutePointer,event);
  const calls=h.sourceCalls();assert.equal(calls.length,callsBefore+1);
  const {kind,descriptor}=calls.at(-1);
  assert.equal(kind,event==='click'?'open-json':'preview-json-field');
  assert.equal(descriptor.file,'data/requirements.json');assert.equal(descriptor.fieldId,factId);
  assert.equal(descriptor.focusPointer,absolutePointer);
  assert.equal(valueAtPointer(canonical,descriptor.pointer).id,factId);
  assert.deepEqual(valueAtPointer(canonical,absolutePointer),expectedValue);
  assert.ok(absolutePointer.startsWith(descriptor.pointer+'/'),'Focus stays below the whole canonical fact.');
  return {event,kind,measure_id:descriptor.measureId,fact_id:factId,pointer:descriptor.pointer,focus_pointer:absolutePointer,value:expectedValue};
}
const groupId='fact-379760478b782ec7',groupButtons=h.factButtons(groupId);
assert.equal(groupButtons.length,6);
const groupBase=groupButtons[0]['data-fact-focus'].replace(/\/modality$/,'');
const groupRoutes=[];
for(const [suffix,expected] of [['/modality','prohibition'],['/subject/items/0/label','Mineraldünger ausbringen'],
  ['/subject/items/1/label','Organische Düngemittel ausbringen'],['/exceptions/0/label','Festmist'],
  ['/exceptions/0/qualifier','von Huf- und Klauentieren'],['/exceptions/1/label','Kalkung']]){
  groupRoutes.push(checkSegment(groupId,groupBase+suffix,expected));
}
const conditional=groupButtons.find(button=>button['data-fact-focus'].endsWith('/exceptions/1/label'));
assert.match(conditional.class,/fact-segment-conditional/);assert.match(conditional.title,/Bedingung/);
groupRoutes.push(checkSegment(groupId,groupBase+'/subject/items/0/label','Mineraldünger ausbringen','pointerover'));
groupRoutes.push(checkSegment(groupId,groupBase+'/exceptions/0/qualifier','von Huf- und Klauentieren','focusin'));

let quantity;
for(const measure of h.catalogue.measures.filter(m=>live.has(m.id))){
  for(const requirement of measure.requirements||[]){for(const fact of requirement.structured?.facts||[]){
    if(fact.value===66&&fact.unit==='percent'&&fact.subject?.label==='Getreideanteil')quantity={measure,fact};
  }if(quantity)break;}if(quantity)break;
}
assert.ok(quantity,'The user example must exist in the supplied canonical catalogue.');
h.setRoute('measure','id='+encodeURIComponent(quantity.measure.id));
const quantityButtons=h.factButtons(quantity.fact.id),quantityBase=quantityButtons.find(b=>b['data-fact-focus'].endsWith('/unit'))['data-fact-focus'].replace(/\/unit$/,'');
const quantityRoutes=[];
for(const [suffix,value] of [['/subject/label','Getreideanteil'],['/operator','lte'],['/value',66],['/unit','percent']])quantityRoutes.push(checkSegment(quantity.fact.id,quantityBase+suffix,value));
quantityRoutes.push(checkSegment(quantity.fact.id,quantityBase+'/unit','percent','pointerover'));
saveCheck('fact_segments_dispatch_whole_fact_and_exact_field',{group_segment_count:groupButtons.length,quantity_segment_count:quantityButtons.length,
  group_routes:groupRoutes,quantity_routes:quantityRoutes,
  scope:'Original HTML buttons and click/pointerover/focusin app handlers, recorded by an explicit workspace fixture. Real JsonViewer lazy expansion/no-fetch/no-global-scroll guards are tested separately in tests/v10-fact-segments.test.mjs.'});

// The same facet handler drives both axes and the CSV of the combinations page.
h.setRoute('combinations','region=BY&period=p2023');
const combinationBaseline=h.comboIds();assert.ok(combinationBaseline.length>10);
h.change('filter','jrc','jrc:F112');
const combinationCategory=h.comboIds();assert.ok(combinationCategory.length>0);
// Current BY/2023 F112 selection is below the automatic subfilter threshold. A
// real, saved selection is still visible/removable and must continue to work.
const combinationURL=new URLSearchParams({region:'BY',period:'p2023',jrc:'jrc:F112',
  classFacets:JSON.stringify({jrc:{exception:[exceptionValue]}})});
h.setRoute('combinations',combinationURL.toString());
const matrixIds=h.comboIds();assert.ok(matrixIds.length>0&&matrixIds.includes('by-2023-p22'));
assert.ok(h.classificationControls('jrc','exception').some(control=>control.value===exceptionValue&&Object.hasOwn(control,'checked')));
const matrixHTML=h.html('combo-body');
const columns=[...matrixHTML.matchAll(/<a class="th-link"[^>]*href="#measure\?id=([^"&]+)"/g)].map(match=>decodeURIComponent(match[1])).sort();
const rows=[...matrixHTML.matchAll(/<th scope="row"><a href="#measure\?id=([^"&]+)"/g)].map(match=>decodeURIComponent(match[1])).sort();
assert.deepEqual(columns,matrixIds);assert.deepEqual(rows,matrixIds);
assert.equal([...matrixHTML.matchAll(/data-pair="/g)].length,matrixIds.length**2);
const matrixURL=h.hash();restoreRoute('combinations',matrixURL,matrixIds);
const matrixCSV=await verifyCSV(matrixIds,'combinations: both axes with saved reviewed exception');
h.classificationCheckbox('jrc','exception',exceptionValue,false);
assert.deepEqual(h.comboIds(),combinationCategory);
h.reset();assert.deepEqual(h.comboIds(),combinationBaseline);assert.equal(h.state().region,'BY');assert.equal(h.state().period,'p2023');
assert.equal(h.state().jrc,'');assert.deepEqual(h.state().classFacets,{});assert.deepEqual(h.state().rules,[]);
saveCheck('combination_matrix_url_removable_saved_filter_and_csv',{baseline_count:combinationBaseline.length,category_count:combinationCategory.length,
  filtered_count:matrixIds.length,row_and_column_ids:matrixIds,url:matrixURL,csv:matrixCSV,
  selection_method:'Original saved URL readFilters plus original offered checkbox removal; low-count context intentionally creates no new automatic facets.'});

const report={release:h.catalogue.release_version,result:'passed',run_utc:new Date().toISOString(),
  method:'original_http_app_boot_and_selected_original_delegated_handlers_with_explicit_DOM_fixture',
  native_browser_used:false,server_url:baseURL,
  scope:{real_http_delivery:true,original_app_source:true,original_runtime_model_modules:true,
    original_html_renderers:true,original_selected_event_handlers:true,all_routes_or_all_controls_exhaustively_executed:false,
    native_DOM:false,workspace:'explicit routing fixture; real viewer behavior covered by focused module tests',
    CSV:'actual app Blob/anchor action captured by fixture; downloaded bytes, fields and all row IDs checked',
    PDF_canvas_rendering:false,visual_layout:false,performance_trace_replay:false},
  requirements_sha256:crypto.createHash('sha256').update(canonicalBytes).digest('hex'),
  delivered_files:h.delivered,check_count:checks.length,checks,
  limitations:['No native browser, screenshot, pointer geometry, canvas rendering or assistive-technology certification.',
    'DOM nodes and workspace are minimal explicit fixtures; they execute real app logic but cannot certify native browser event behavior.',
    'The selected scenarios are representative regression probes; they do not replace the full source/data audit or exhaustive classifier tests.',
    'Viewer lazy-load, repeated-open, focus and scroll behavior is independently checked in the real JsonViewer module tests.']};
fs.mkdirSync(path.dirname(output),{recursive:true});fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({release:report.release,result:report.result,check_count:checks.length,requirements_sha256:report.requirements_sha256,report:path.relative(root,output)}));
