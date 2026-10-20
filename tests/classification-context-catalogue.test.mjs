/** The complete built catalogue must carry every projected statement through
 * the common frontend model and point back to its original canonical evidence.
 * These checks assess coverage and navigation, not a substitute PDF review.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {prepareCatalogue,classificationEvidence,matchingClassificationEvidence,selectClassificationLabels,compareClassificationEvidence} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';
import {valueAtPointer} from '../web/js/json-viewer.js';
import {classificationContextFixture} from './helpers/classification-context-fixture.mjs';

const read=path=>JSON.parse(readFileSync(new URL('../'+path,import.meta.url),'utf8'));
const raw=read('web/data/catalog.json'),canonical=read('data/classification_assertions.json');
const catalogue=prepareCatalogue(raw),detail=createDetailIndex(catalogue);
const assertions=new Map(canonical.assertions.map(row=>[row.id,row]));
const annotations=new Map(raw.annotations.map(row=>[row.id,row]));
const coverage=raw.classification_coverage;

test('Every projected assertion and measure edition reaches the common frontend exactly once',()=>{
  assert.deepEqual(new Set(coverage.measures.map(row=>row.measure_id)),new Set(raw.measures.map(row=>row.id)));
  for(const measure of catalogue.measures){
    const projected=raw.classification_context_index.by_measure[measure.id]||{};
    const rows=classificationEvidence(measure);
    assert.equal(rows.length,new Set(rows.map(row=>row.id)).size,measure.id+' has duplicate statements');
    assert.deepEqual(new Set(rows.map(row=>row.id)),new Set(Object.keys(projected)),measure.id);
    for(const record of rows){
      const source=assertions.get(record.id);assert.ok(source,record.id);
      assert.ok(source.context&&!Object.hasOwn(source,'animal_context'),record.id+' uses the single canonical context model');
      assert.equal(record.context.origin,projected[record.id].origin);
      assert.deepEqual(record.context.review,source.context.review,'Projection does not promote source, taxonomy or human review');
    }
  }
});

test('F26 retains excluded facts from its own coordinated EA section without making them applicable class matches',()=>{
  const measure=catalogue.byId.get('by-2014-f26-2015');
  // doc-04 physical p.37 (printed p.14), section 2.1, EA bullet:
  // the PDF itself names F22–F26 and separately requires annual complete
  // mowing for F26. Sharing this paragraph is not a general-program origin.
  const source=annotations.get('a-0d3488d574304666');
  assert.equal(source.doc,'doc-04');
  assert.equal(source.page,37);
  assert.match(source.quote.replace(/\s+/g,' '),/Erschwernisausgleich \(F22 – F26\)/);
  assert.match(source.quote,/Meldepflicht entfällt bei F26/);
  const expected=canonical.assertions.filter(assertion=>assertion.measure_ids.includes(measure.id)&&
    assertion.requirement_id==='req-ae19716b07b1d99e'&&assertion.context.applicability==='not_applicable');
  assert.ok(expected.length>0,'The reviewed EA exception contains documented exclusions for F26');
  const byId=new Map(classificationEvidence(measure).map(record=>[record.id,record]));
  for(const assertion of expected){
    const record=byId.get(assertion.id);assert.ok(record,'An excluded rule remains inspectable: '+assertion.id);
    assert.equal(record.context.applicability,'not_applicable');
    assert.equal(record.context.origin,'measure');
    assert.equal(record.context.origin_measure_id,measure.id);
    const ordinary=matchingClassificationEvidence(measure,{[record.scheme]:record.class_id},record.scheme);
    assert.ok(!ordinary.some(row=>row.id===record.id),'Exclusion cannot satisfy an ordinary class search');
    const explicit=matchingClassificationEvidence(measure,{[record.scheme]:record.class_id,
      classFacets:{[record.scheme]:{contextApplicability:['not_applicable']}}},record.scheme);
    assert.ok(explicit.some(row=>row.id===record.id),'Explicit non-applicability search reaches the same source');
    assert.ok(!selectClassificationLabels([record]).length,'Excluded statements cannot become default labels');
    const descriptor=detail.get(measure.id,record.fieldId);
    assert.equal(valueAtPointer(canonical,descriptor.pointer).id,record.id);
    assert.deepEqual(descriptor.refs,assertion.source_refs);
  }
});

test('Legacy imports without a build projection retain the explicit fact applicability guard',()=>{
  const input=classificationContextFixture();delete input.classification_context_index;
  const assertion=input.classification_assertions.assertions.find(row=>row.id==='nonapplicable-poultry');
  const requirement=input.requirements.find(row=>row.id===assertion.requirement_id);
  requirement.structured.facts[0].applies_to={excluded_measure_ids:['unused']};
  const imported=prepareCatalogue(input);
  assert.deepEqual(classificationEvidence(imported.byId.get('unused')),[]);
});

test('Original G223 mulching prohibitions are searchable through build-derived main-fact activity terms',()=>{
  for(const id of ['cla-source-ec6809ec155d496252','cla-source-ff7affc9d2c61a3e07']){
    const source=assertions.get(id);assert.ok(source,id);
    assert.equal(source.class_id,'jrc:G223');
    assert.equal(source.context.meaning,'prohibition');
    assert.ok(!source.facet_terms?.action,'The canonical assertion does not duplicate a derivable activity facet');
    assert.deepEqual(raw.classification_context_index.fact_terms[id]?.action,[{id:'action:mulch',label:'Mulchen'}]);
    for(const mid of source.measure_ids){
      const measure=catalogue.byId.get(mid),record=classificationEvidence(measure).find(row=>row.id===id);
      assert.ok(record._values.get('action')?.has('action:mulch'),mid+'/'+id);
      const matching=matchingClassificationEvidence(measure,{jrc:'jrc:G223',classFacets:{jrc:{
        action:['action:mulch'],contextMeaning:['prohibition']}}},'jrc');
      assert.ok(matching.some(row=>row.id===id),'The class, activity and prohibition bind to the same original statement');
      assert.deepEqual(detail.get(mid,record.fieldId).refs,source.source_refs);
    }
  }
});

test('Explicitly reviewed activity terms take precedence over an imported derived fallback',()=>{
  const input=classificationContextFixture(),assertion=input.classification_assertions.assertions.find(row=>row.id==='own-grass');
  assertion.facet_terms={action:[{id:'action:reviewed',label:'Geprüfte Tätigkeit'}]};
  input.classification_context_index.fact_terms={'own-grass':{action:[{id:'action:mulch',label:'Mulchen'}]}};
  const imported=prepareCatalogue(input),record=classificationEvidence(imported.byId.get('own')).find(row=>row.id==='own-grass');
  assert.deepEqual([...record._values.get('action').keys()],['action:reviewed']);
});

test('Every classification PDF and JSON action uses the same statement and exact existing source references',()=>{
  for(const measure of catalogue.measures)for(const record of classificationEvidence(measure)){
    const descriptor=detail.get(measure.id,record.fieldId);
    assert.ok(descriptor,measure.id+'/'+record.id);
    assert.equal(descriptor.file,'data/classification_assertions.json');
    const source=valueAtPointer(canonical,descriptor.pointer);
    assert.equal(source.id,record.id);
    assert.deepEqual(descriptor.refs,record.source_refs,record.id);
    assert.deepEqual(record.source_refs,source.source_refs,record.id);
    for(const ref of descriptor.refs)assert.ok(annotations.has(ref),record.id+' → '+ref);
    const context=detail.get(measure.id,record.fieldId+':context');
    assert.deepEqual(valueAtPointer(canonical,context.pointer),source.context);
  }
});

test('Default labels match the build policy, deduplicate classes and select a preferred matching source',()=>{
  for(const measure of catalogue.measures){
    const records=classificationEvidence(measure),labels=selectClassificationLabels(records);
    const expected=records.filter(row=>row.class_id&&row.context.default_visible);
    const key=row=>row.scheme+'\0'+row.class_id;
    assert.deepEqual(new Set(labels.map(key)),new Set(expected.map(key)),measure.id);
    assert.equal(labels.length,new Set(labels.map(key)).size,measure.id);
    for(const record of labels){
      const candidates=expected.filter(row=>key(row)===key(record)).sort(compareClassificationEvidence);
      assert.equal(record.id,candidates[0].id,measure.id+'/'+record.class_id);
      assert.ok(['measure','direct_parent'].includes(record.context.origin));
      assert.ok(!['unresolved','not_applicable'].includes(record.context.applicability));
      assert.ok(!['open','unmapped'].includes(record.context.mapping_status));
    }
  }
});

test('Document and measure coverage stays complete while original-PDF review limits remain explicit',()=>{
  assert.deepEqual(new Set(coverage.documents.map(row=>row.document_id)),new Set(raw.documents.map(row=>row.id)));
  assert.equal(coverage.summary.document_count,raw.documents.length);
  assert.equal(coverage.summary.measure_count,raw.measures.length);
  assert.equal(coverage.summary.expected_pages,coverage.documents.reduce((sum,row)=>sum+row.expected_pages,0));
  assert.equal(coverage.summary.pdf_reviewed_pages,coverage.documents.reduce((sum,row)=>sum+row.pdf_reviewed_pages,0));
  for(const document of coverage.documents){
    assert.ok(document.pdf_reviewed_pages>=0&&document.pdf_reviewed_pages<=document.expected_pages,document.document_id);
    assert.ok(catalogue.classificationCoverageByDocument.has(document.document_id));
    if(['missing_original','unreadable'].includes(document.source_status))assert.equal(document.pdf_reviewed_pages,0);
    for(const mid of document.measure_ids)assert.ok(catalogue.byId.has(mid),document.document_id+' → '+mid);
  }
  for(const measure of coverage.measures){
    assert.ok(catalogue.classificationCoverageByMeasure.has(measure.measure_id));
    assert.equal(measure.assertion_count,classificationEvidence(catalogue.byId.get(measure.measure_id)).length);
    if(measure.original_pdf_review_complete)for(const id of measure.document_ids){
      const document=catalogue.classificationCoverageByDocument.get(id);
      assert.equal(document.pdf_reviewed_pages,document.expected_pages,id);
    }
  }
  if(coverage.documents.some(row=>row.pdf_reviewed_pages<row.expected_pages))assert.equal(coverage.summary.original_pdf_review_complete,false);
});

test('Reviewed NW practices retain own provenance and only the actual G parent supplies inherited Z18',()=>{
  // doc-15 p.16: 20 cm in G; doc-16 p.2/doc-18 p.14: packages5026/5027;
  // doc-16 p.9/doc-18 p.21: package5500. Supplementary definitions do not
  // replace the existing original measure/requirement anchors.
  for(const [mid,id,code,origin] of [
    ['nw-2023-aum-g','cla-context-5171fa0a118a7d08','jrc:Z18','measure'],
    ['nw-2023-aum-g-stoppel','cla-context-5171fa0a118a7d08','jrc:Z18','direct_parent'],
    ['nw-2023-vns-5026','cla-context-228c6d01d5322634','jrc:Z18','measure'],
    ['nw-2023-vns-5027','cla-context-62745fdec580afa0','jrc:Z18','measure'],
    ['nw-2023-vns-5500','cla-context-813436f4878e4de2','jrc:G11','measure'],
  ]){
    const measure=catalogue.byId.get(mid);
    const record=classificationEvidence(measure).find(row=>row.id===id);
    assert.ok(record,mid);
    assert.equal(record.class_id,code);
    assert.equal(record.context.origin,origin,mid);
    assert.equal(record.context.applicability,'applicable',mid);
    assert.equal(record.context.mapping_status,'qualified');
    assert.equal(record.context.default_visible,true,mid);
    assert.equal(selectClassificationLabels(classificationEvidence(measure))
      .filter(row=>row.class_id===code).length,1,mid);
    const descriptor=detail.get(mid,record.fieldId);
    assert.equal(valueAtPointer(canonical,descriptor.pointer).id,id);
    assert.deepEqual(descriptor.refs,record.source_refs);
    assert.ok(['doc-15','doc-16','doc-18'].includes(annotations.get(descriptor.refs[0]).doc),
      'The default PDF action starts at the actual measure source');
    if(origin==='direct_parent'){
      assert.equal(record.context.origin_measure_id,'nw-2023-aum-g');
      assert.deepEqual(record.context.inheritance_path,['nw-2023-aum-g-stoppel','nw-2023-aum-g']);
      assert.equal(assertions.get(id).requirement_id,'req-e82ffab299ac7a87');
      assert.equal(assertions.get(id).fact_id,'fact-81837218d2f4b261');
    }
  }
});

test('NW equid OANI evidence stays conditional GVE calculation and never becomes a default husbandry label',()=>{
  // Original GVE tables: doc-05 p.1; doc-16 p.13/doc-18 p.25.
  const mids=['nw-2014-aum-b',...[
    5131,5132,5133,5134,5135,5136,5141,5142,5143,5144,5145,5146,5170
  ].map(code=>'nw-2023-vns-'+code)];
  for(const mid of mids){
    const measure=catalogue.byId.get(mid),records=classificationEvidence(measure);
    const equids=records.filter(row=>row.scheme==='jrc_csp'&&row.class_id==='jrc-csp:OANI');
    assert.equal(equids.length,1,mid);
    const record=equids[0];
    assert.equal(record.context.role,'calculation');
    assert.equal(record.context.meaning,'definition');
    assert.equal(record.context.origin,'linked_source');
    assert.equal(record.context.applicability,'conditional');
    assert.equal(record.context.mapping_status,'qualified');
    assert.equal(record.context.evidence_kind,'justified_inference');
    assert.equal(record.context.default_visible,false);
    assert.equal(record.context.review.human,'not_reviewed');
    assert.ok(!selectClassificationLabels(records).some(row=>row.id===record.id));
    assert.ok(matchingClassificationEvidence(measure,{jrc_csp:'jrc-csp:OANI',
      classFacets:{jrc_csp:{contextRole:['calculation'],contextOrigin:['linked_source']}}},'jrc_csp')
      .some(row=>row.id===record.id));
    assert.ok(!matchingClassificationEvidence(measure,{jrc_csp:'jrc-csp:OANI',
      classFacets:{jrc_csp:{contextRole:['management']}}},'jrc_csp')
      .some(row=>row.id===record.id));
    assert.deepEqual(detail.get(mid,record.fieldId).refs,record.source_refs);
  }
});

test('A resolved equid detail does not close the NW cervid scope or the individual 5560 decision',()=>{
  const historical=catalogue.byId.get('nw-2014-aum-b');
  const csp=classificationEvidence(historical).filter(row=>row.scheme==='jrc_csp');
  const open=csp.filter(row=>row.context.mapping_status==='open');
  assert.equal(open.length,1);
  assert.equal(open[0].id,'cla-8eb4c4d764561c8b');
  assert.equal(open[0].class_id,null);
  assert.equal(open[0].context.mention,'Damtiere und Rotwild');
  assert.equal(open[0].context.role,'calculation');
  assert.equal(open[0].context.default_visible,false);
  assert.ok(csp.some(row=>row.id==='cla-supp-nw2014-gve-equids-oani'&&
    row.class_id==='jrc-csp:OANI'&&row.context.mapping_status==='qualified'));
  assert.ok(csp.some(row=>row.class_id===null&&row.context.mapping_status==='unmapped'),
    'An explicitly unrepresentable generic cattle line is not silently promoted or counted as the open cervid question');
  const addition=classificationEvidence(catalogue.byId.get('nw-2023-vns-5560'))
    .find(row=>row.id==='cla-context-343a4977382e539f');
  assert.equal(addition.class_id,null);
  assert.equal(addition.context.mapping_status,'open');
  assert.equal(addition.context.origin,'measure');
  assert.equal(addition.context.applicability,'conditional');
  assert.equal(addition.context.default_visible,false);
  const question=raw.classification_review.open_contexts
    .find(row=>row.id==='classification-open-nrw-5560-jrc');
  assert.equal(question.status,'case_dependent');
  assert.ok(question.secured&&question.dependency&&question.resolution);
});
