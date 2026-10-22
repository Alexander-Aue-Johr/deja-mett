import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {factText,paymentText,convertUnit,UNIT_LABELS,prepareCatalogue,requirementStructuredView} from '../web/js/model.js';
import {factSegments} from '../web/js/fact-segments.js';
import {createDetailIndex} from '../web/js/detail-locator.js';

test('Source Werktage remain distinct from existing Arbeitstage and calendar days',()=>{
  assert.equal(UNIT_LABELS.workday,'Werktage');
  assert.equal(UNIT_LABELS.working_day,'Arbeitstage');
  assert.match(factText({kind:'duration',subject:{label:'Anzeigefrist'},operator:'lte',value:10,unit:'workday',modality:'obligation'}),/10 Werktage/);
  assert.equal(convertUnit(10,'workday','working_day'),null);
  assert.equal(convertUnit(10,'workday','day'),null);
});

test('C1 litter and C2 hectare-times-variety remain their source denominators',()=>{
  assert.match(paymentText({amount:80,unit:'litter',period:'year'}),/80 € \/ Wurf \/ Jahr/);
  assert.match(paymentText({amount:300,unit:'ha_variety',period:'year'}),/300 € \/ \(ha × Sorte\/Art\) \/ Jahr/);
  assert.equal(convertUnit(80,'litter','head'),null);
  assert.equal(convertUnit(300,'ha_variety','ha'),null);
});

test('The B1 daily irrigation depth is displayed without a false volume conversion',()=>{
  assert.match(factText({kind:'quantity',subject:{label:'Beregnung'},operator:'lte',value:20,unit:'mm/day',modality:'obligation'}),/20 mm\/Tag/);
  assert.equal(convertUnit(20,'mm/day','mm'),null);
});

test('A2 keeps four indicator groups per section distinct from the survey parcel, using controlled basis labels',()=>{
  const read=name=>JSON.parse(readFileSync(new URL('../data/'+name,import.meta.url),'utf8'));
  const vocabularies=read('vocabularies.json'),requirements=read('requirements.json');
  const measure=read('measures/bb-2007-kulap-a2-2007.json');
  const method=requirements.find(r=>r.id==='req-bb-kulap-2007-a2-supp-method');
  const survey=requirements.find(r=>r.id==='req-bb-kulap-2007-a2-supp-survey-scope');
  assert.ok(measure.requirement_ids.includes(method.id)&&measure.requirement_ids.includes(survey.id));
  prepareCatalogue({vocabularies,requirements:[method,survey],measures:[],documents:[],annotations:[],relations:[]});
  const section=requirementStructuredView(method).facts.find(f=>f.id==='fact-bb-kulap-2007-a2-supp-method-default-four');
  const parcel=requirementStructuredView(survey).facts.find(f=>f.id==='fact-bb-kulap-2007-a2-supp-survey-scope-reference-parcel');
  assert.equal(section.scope.basis,'each_transect_section');
  assert.equal(parcel.scope.area_basis,'land_use_parcel');
  assert.equal(section.value,4);
  assert.equal(section.operator,'gte');
  for(const fact of [section,parcel]){
    const key=fact.scope.basis?'basis':'area_basis';
    const basis=vocabularies.subject_model.bases.find(term=>term.id===fact.scope[key]);
    assert.ok(basis?.label);
    assert.ok(fact.label.includes(basis.label));
    assert.ok(!fact.label.includes(basis.id));
    assert.ok(fact.conditional);
    const segment=factSegments(fact).find(part=>part.pointer==='/scope/'+key);
    assert.ok(segment.text.includes(basis.label));
    assert.ok(!segment.text.includes(basis.id));
    assert.equal(fact.scope[key],basis.id,'The displayed label must retain the original addressable JSON value.');
  }
  assert.notEqual(section.scope.basis,parcel.scope.area_basis);
});

function canonicalCommonDetails(code){
  const read=name=>JSON.parse(readFileSync(new URL('../data/'+name,import.meta.url),'utf8'));
  const requirements=read('requirements.json'),measure=read(`measures/bb-2007-kulap-${code}-2007.json`);
  const catalogue=prepareCatalogue({requirements,measures:[measure],vocabularies:read('vocabularies.json'),requirement_applicability:read('requirement_applicability.json'),documents:[],annotations:[],relations:[]});
  return {requirements,measure,index:createDetailIndex(catalogue)};
}

function checkCanonicalFactPointer({requirements,measure,index},suffix,local){
  const rid='req-bb-kulap-2007-common-'+suffix,fieldId='fact-'+rid.slice(4)+'-'+local;
  const ri=requirements.findIndex(r=>r.id===rid),requirement=requirements[ri];
  assert.ok(requirement&&measure.requirement_ids.includes(rid));
  const fi=requirement.structured.facts.findIndex(f=>f.id===fieldId),fact=requirement.structured.facts[fi];
  assert.ok(fact,'The source row needs its own stable requirement-prefixed field ID.');
  const detail=index.get(measure.id,fact.id);
  assert.equal(detail.requirementId,rid);
  assert.equal(detail.file,'data/requirements.json');
  assert.equal(detail.pointer,`/${ri}/structured/facts/${fi}`);
  assert.deepEqual(detail.refs,requirementStructuredView(requirement).facts[fi].source_refs);
  assert.equal(index.resolve({measureId:measure.id,fieldId:fact.id}).pointer,detail.pointer);
  return {fact,detail};
}

test('RGV and GVE calf conversion rows navigate to their own canonical facts and original source marks',()=>{
  const data=canonicalCommonDetails('a2');
  const rgv=checkCanonicalFactPointer(data,'annex-3-rgv','calves');
  const gve=checkCanonicalFactPointer(data,'annex-4-gve','calves');
  for(const row of [rgv,gve])assert.match(row.fact.subject.label,/^Kälber \(außer Mastkälber\) und Jungvieh unter 6 Monate/);
  assert.equal(rgv.fact.value,0.3);assert.equal(gve.fact.value,0.3);
  assert.equal(rgv.fact.unit,'rgv');assert.equal(gve.fact.unit,'gv');
  assert.notEqual(rgv.fact.id,gve.fact.id);
  assert.notEqual(rgv.detail.pointer,gve.detail.pointer);
  assert.notDeepEqual(rgv.detail.refs,gve.detail.refs);
});

test('C2 historic variety rows with the same predicate retain separate JSON and PDF destinations',()=>{
  const data=canonicalCommonDetails('c2');
  const first=checkCanonicalFactPointer(data,'annex-5-variety-01','eligible-variety');
  const second=checkCanonicalFactPointer(data,'annex-5-variety-02','eligible-variety');
  assert.equal(first.fact.value,'Berkners Schlesische Wintergerste');
  assert.equal(second.fact.value,'Janetzkis Rotbart, syn. Janetzkis Frühe Wintergerste');
  assert.notEqual(first.fact.id,second.fact.id);
  assert.notEqual(first.detail.pointer,second.detail.pointer);
  assert.notDeepEqual(first.detail.refs,second.detail.refs);
});
