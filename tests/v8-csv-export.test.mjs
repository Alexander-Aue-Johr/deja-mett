/** Independent CSV acceptance using a parser rather than string splitting. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as model from '../web/js/model.js';
import {measuresToCSV} from '../web/js/csv-export.js';
import {selectClassificationLabels,defaultClassificationLabelPreferences} from '../web/js/classification-labels.js';
import {classificationContextFixture} from './helpers/classification-context-fixture.mjs';

const read = path => JSON.parse(fs.readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const input = read('web/data/catalog.json');
for (const field of ['requirements','vocabularies','classification_assertions']) input[field] = read(`data/${field}.json`);
input.measures = fs.readdirSync(new URL('../data/measures/', import.meta.url)).filter(name => name.endsWith('.json')).sort().map(name => read('data/measures/' + name));
const catalogue = model.prepareCatalogue(input);
const live = catalogue.measures.filter(m => !['placeholder','external'].includes(m.status));

function parse(csv) {
  assert.ok(csv.startsWith('\uFEFF'), 'UTF-8 BOM assists German spreadsheet imports');
  const data = csv.slice(1), rows = [];
  let row = [], cell = '', quoted = false;
  for (let i = 0; i < data.length; i++) {
    const c = data[i];
    if (c === '"') {
      if (quoted && data[i + 1] === '"') {cell += '"'; i++;}
      else quoted = !quoted;
    } else if (c === ';' && !quoted) {row.push(cell); cell = '';}
    else if (c === '\n' && !quoted) {row.push(cell.replace(/\r$/, '')); rows.push(row); row = []; cell = '';}
    else cell += c;
  }
  assert.equal(quoted, false, 'All quoted fields close');
  if (cell || row.length) {row.push(cell); rows.push(row);}
  const [headers, ...body] = rows;
  assert.equal(new Set(headers).size, headers.length);
  assert.ok(body.every(r => r.length === headers.length), 'Every record has the header field count');
  return {headers, rows: body.map(r => Object.fromEntries(headers.map((header, i) => [header, r[i]])))};
}

test('Without filters the CSV contains every regular measure once, including all document editions', () => {
  const csv = measuresToCSV(model.filterMeasures(live, {}), catalogue);
  const result = parse(csv);
  assert.equal(result.rows.length, live.length);
  assert.deepEqual(result.rows.map(row => row.ID).sort(), live.map(m => m.id).sort());
  assert.ok(!result.rows.some(row => row.ID.includes('placeholder')));
  assert.equal(csv.split('\n').length, live.length + 2, 'One physical CSV line per record plus header and trailing newline');
});

test('Original fields and code columns retain their order, with four context/source columns appended', () => {
  const result = parse(measuresToCSV([catalogue.byId.get('nw-2023-vns-5121')], catalogue));
  assert.deepEqual(result.headers, ['ID','Titel','Bundesland','Förderperiode','Maßnahmencode','Programm','Dokumentfassung',
    'CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien','Eurostat – Tierkategorien',
    'CAPRI – Kontext und Belege','JRC – Kontext und Belege','JRC-CSP – Kontext und Belege','Eurostat – Kontext und Belege']);
  const row = result.rows[0];
  assert.equal(row.Bundesland, 'Nordrhein-Westfalen');
  assert.equal(row.Maßnahmencode, '5121');
  assert.ok(row['JRC – Landwirtschaftliche Praktiken'].split(', ').includes('G24'), 'Source-bound prohibition reference remains discoverable in its code column');
  assert.ok(row['CAPRI – Modellkategorien'].split(', ').includes('GRAS'));
  assert.ok(row['JRC-CSP – Flächen- und Tierkategorien'].split(', ').includes('GRAS'));
  assert.ok(!Object.values(row).some(value => /\[object Object\]|"facets"|Verzicht auf Nachsaat und Pflegeumbruch|prohibition/.test(value)));
});

test('An animal prohibition and an allowed alternative retain separate meanings and PDF evidence for the same exported code', () => {
  const raw=classificationContextFixture(),banned=raw.measures.find(m=>m.id==='banned');
  const source=raw.classification_assertions.assertions.find(a=>a.id==='banned-cattle');
  const requirement=structuredClone(raw.requirements.find(r=>r.id===source.requirement_id));
  requirement.id='requirement-permitted-cattle';requirement.source_refs=['quote-permitted-cattle'];
  requirement.structured.facts[0]={...requirement.structured.facts[0],id:'fact-permitted-cattle',modality:'permission',
    evidence:{source_refs:['quote-permitted-cattle']}};
  raw.requirements.push(requirement);banned.requirement_ids.push(requirement.id);
  raw.annotations.push({id:'quote-permitted-cattle',doc:'source-own',page:2,quote:'Ausdrücklich geregelte Testalternative'});
  raw.classification_assertions.assertions.push({...structuredClone(source),id:'permitted-cattle',requirement_id:requirement.id,
    fact_id:'fact-permitted-cattle',source_refs:['quote-permitted-cattle'],context:{...source.context,meaning:'permission'}});
  raw.classification_context_index.by_measure.banned['permitted-cattle']={
    ...raw.classification_context_index.by_measure.banned['banned-cattle'],meaning:'permission',position:'alternative',
    positions:['fact','alternative'],conditional:true,applicability:'conditional',source_refs:['quote-permitted-cattle'],marker:'alternative'};
  // These candidates share the code, but cannot attach their sources to its
  // established CSV statements merely because another statement is valid.
  for(const [id,context,projection] of [
    ['open-cattle',{mapping_status:'open'},{}],
    ['nonapplicable-cattle',{}, {applicability:'not_applicable'}],
  ]){
    raw.classification_assertions.assertions.push({...structuredClone(source),id,context:{...source.context,...context}});
    raw.classification_context_index.by_measure.banned[id]={...raw.classification_context_index.by_measure.banned['banned-cattle'],...projection};
  }
  const fixture=model.prepareCatalogue(raw),row=parse(measuresToCSV([fixture.byId.get('banned')],fixture)).rows[0];
  assert.equal(row['Eurostat – Tierkategorien'],'A2000','Multiple meanings never duplicate the existing code');
  const statements=row['Eurostat – Kontext und Belege'].split(' || ');
  assert.equal(statements.length,2);
  const negative=statements.find(text=>text.includes('Aussage banned-cattle |'));
  const alternative=statements.find(text=>text.includes('Aussage permitted-cattle |'));
  assert.match(negative,/Verboten/);assert.match(negative,/Maßnahme selbst/);
  assert.match(negative,/PDF-Seite 1 · Annotation quote-banned-cattle/);
  assert.doesNotMatch(negative,/Ausdrücklich erlaubt|quote-permitted-cattle/);
  assert.match(alternative,/Ausdrücklich erlaubt/);assert.match(alternative,/Alternative/);
  assert.match(alternative,/Anwendbar bei genannter Bedingung/);
  assert.match(alternative,/PDF-Seite 2 · Annotation quote-permitted-cattle/);
  assert.doesNotMatch(alternative,/Verboten|quote-banned-cattle/);
  assert.match(negative,/PDF-Text und Layout geprüft/);
  assert.match(negative,/Taxonomische Passung maschinell geprüft/);
  assert.match(negative,/Nicht menschlich freigegeben/);
  assert.doesNotMatch(row['Eurostat – Kontext und Belege'],/open-cattle|nonapplicable-cattle|mapping_status|prohibition/);
});

test('CSV preserves own, inherited and shared evidence and concrete usage codes independently of label preferences', () => {
  const fixture=model.prepareCatalogue(classificationContextFixture()),own=fixture.byId.get('own');
  const selected=['own','land','banned','open','unused'].map(id=>fixture.byId.get(id));
  const before=measuresToCSV(selected,fixture);
  const normal=selectClassificationLabels(model.classificationEvidence(own));
  const expanded=selectClassificationLabels(model.classificationEvidence(own),{
    ...defaultClassificationLabelPreferences(),origins:['shared_rule'],contexts:['characteristic','input_origin']});
  assert.equal(normal.find(row=>row.class_id==='capri:GRAS').id,'own-grass');
  assert.equal(expanded.find(row=>row.class_id==='capri:GRAS').id,'shared-grass');
  assert.equal(measuresToCSV(selected,fixture),before,'Choosing different visible evidence never changes the CSV');
  const rows=parse(before).rows,contexts=rows.find(row=>row.ID==='own')['CAPRI – Kontext und Belege'].split(' || ');
  const local=contexts.find(text=>text.includes('Aussage own-grass |'));
  const shared=contexts.find(text=>text.includes('Aussage shared-grass |'));
  const inherited=contexts.find(text=>text.includes('Aussage inherited-grass |'));
  assert.match(local,/Maßnahme selbst/);assert.match(local,/source-own/);assert.doesNotMatch(local,/source-shared/);
  assert.match(shared,/Allgemeine \/ gemeinsame Vorschrift/);assert.match(shared,/source-shared/);
  assert.match(inherited,/Direkter Maßnahmen-Parent/);assert.match(inherited,/Ursprungsmaßnahme: parent/);
  assert.match(inherited,/Vererbung: own → parent/);
  assert.match(rows.find(row=>row.ID==='land')['Eurostat – Kontext und Belege'],/Förderfähige Nutzungsart \/ Nutzcode.*Nutzcode 422/);
  assert.match(rows.find(row=>row.ID==='banned')['Eurostat – Kontext und Belege'],/Verboten/);
  assert.equal(rows.find(row=>row.ID==='open')['CAPRI – Kontext und Belege'],'');
  assert.equal(rows.find(row=>row.ID==='unused')['CAPRI – Kontext und Belege'],'');
  own._classificationEvidence.push(own._classificationEvidence.find(record=>record.id==='own-grass'));
  assert.equal(measuresToCSV(selected,fixture),before,'A repeated runtime record cannot multiply an assertion in the export');
});

test('Large context exports use continuation columns without truncating evidence or creating extra measure rows', () => {
  const fixture=model.prepareCatalogue(classificationContextFixture()),own=fixture.byId.get('own');
  const original=model.classificationEvidence(own,'capri').find(record=>record.id==='own-grass');
  for(let i=0;i<40;i++)own._classificationEvidence.push({...original,id:'extensive-evidence-'+i,
    context:{...original.context,qualification:'Eigenständige ausführlich begründete Einschränkung '+i+': '+'Testkontext '.repeat(100)}});
  const {headers,rows}=parse(measuresToCSV([own,fixture.byId.get('land')],fixture));
  const contextHeaders=headers.filter(header=>header.startsWith('CAPRI – Kontext und Belege'));
  assert.ok(contextHeaders.length>1);
  assert.equal(contextHeaders[1],'CAPRI – Kontext und Belege (Fortsetzung 2)');
  assert.equal(rows.length,2,'Continuation columns do not duplicate a measure row');
  const full=contextHeaders.map(header=>rows[0][header]).join(' || ');
  for(const header of contextHeaders)assert.ok(rows[0][header].length<=30000,'Every cell stays within spreadsheet capacity');
  for(let i=0;i<40;i++)assert.equal(full.split('Aussage extensive-evidence-'+i+' |').length-1,1,'Every distinct assertion is retained exactly once');
  assert.ok(contextHeaders.slice(1).every(header=>rows[1][header]===''),'Other measures retain the same column count');
});

test('Export respects combined classification facets, semantic OR, region and premium filters', () => {
  const state = {region: 'NW', period: 'p2023', jrc: 'jrc:G24', classFacets: {jrc: {modality: 'prohibition'}},
    rules: [{animal: 'goat'}, {dimension: 'date', connector: 'or'}], payUnit: 'ha'};
  const selected = model.filterMeasures(live, state);
  assert.ok(selected.length > 0 && selected.length < live.length);
  const result = parse(measuresToCSV(selected, catalogue));
  assert.deepEqual(result.rows.map(row => row.ID).sort(), selected.map(m => m.id).sort());
  assert.ok(result.rows.every(row => row.Bundesland === 'Nordrhein-Westfalen'));
});

test('Semicolons, commas, quotes, German letters and line breaks cannot break the table', () => {
  const row = {id: 'qa-csv', title: 'Ökologie; "Wiesen", Äcker\r\nund Ziegen', region: 'BY', period_id: 'p2023', code: 'QA',
    program: 'A;B', edition: 'Fassung "2026"', classifications: []};
  const csv = measuresToCSV([row], catalogue);
  const result = parse(csv);
  assert.equal(result.rows.length, 1);
  assert.equal(result.rows[0].Titel, 'Ökologie; "Wiesen", Äcker und Ziegen');
  assert.equal(result.rows[0].Programm, 'A;B');
  assert.equal(result.rows[0].Dokumentfassung, 'Fassung "2026"');
  assert.equal(result.rows[0].Bundesland, 'Bayern');
  assert.equal(Buffer.from(csv, 'utf8').subarray(0, 3).toString('hex'), 'efbbbf');
});

test('Spreadsheet formulas in any short text field are neutralized, including leading whitespace', () => {
  const examples = ['=1+1', '+SUM(1;2)', '-1+2', '@SUM(1)', '   =1+1', '\t=1+1', '\n=1+1', '\uFEFF=1+1'];
  const rows = examples.map((title, i) => ({id: 'formula-' + i, title, code: '@CMD', region: 'BY', period_id: 'p2023', program: '+TEXT', edition: '=YEAR(0)', classifications: []}));
  const result = parse(measuresToCSV(rows, catalogue));
  assert.equal(result.rows.length, examples.length);
  for (const row of result.rows) for (const field of ['Titel','Maßnahmencode','Programm','Dokumentfassung']) {
    assert.ok(row[field].startsWith("'"), field + ': ' + JSON.stringify(row[field]));
  }
});

test('An empty selection produces a valid header-only file; duplicates never multiply measure rows', () => {
  const empty = parse(measuresToCSV([], catalogue));
  assert.equal(empty.rows.length, 0);
  assert.equal(empty.headers.length, 15);
  const one = live[0];
  const repeated = parse(measuresToCSV([one, {...one}], catalogue));
  assert.equal(repeated.rows.length, 1);
});
