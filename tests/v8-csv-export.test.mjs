/** Independent CSV acceptance using a parser rather than string splitting. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as model from '../web/js/model.js';
import {measuresToCSV} from '../web/js/csv-export.js';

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
  assert.equal(result.rows.length, 453);
  assert.deepEqual(result.rows.map(row => row.ID).sort(), live.map(m => m.id).sort());
  assert.ok(!result.rows.some(row => row.ID.includes('placeholder')));
  assert.equal(csv.split('\n').length, 455, 'One physical CSV line per record plus header and trailing newline');
});

test('Only compact fields and one comma-separated code column per system are exported', () => {
  const result = parse(measuresToCSV([catalogue.byId.get('nw-2023-vns-5121')], catalogue));
  assert.deepEqual(result.headers, ['ID','Titel','Bundesland','Förderperiode','Maßnahmencode','Programm','Dokumentfassung',
    'CAPRI – Modellkategorien','JRC – Landwirtschaftliche Praktiken','JRC-CSP – Flächen- und Tierkategorien','Eurostat – Tierkategorien']);
  const row = result.rows[0];
  assert.equal(row.Bundesland, 'Nordrhein-Westfalen');
  assert.equal(row.Maßnahmencode, '5121');
  assert.ok(row['JRC – Landwirtschaftliche Praktiken'].split(', ').includes('G24'), 'Source-bound prohibition reference remains discoverable in its code column');
  assert.ok(row['CAPRI – Modellkategorien'].split(', ').includes('GRAS'));
  assert.ok(row['JRC-CSP – Flächen- und Tierkategorien'].split(', ').includes('GRAS'));
  assert.ok(!Object.values(row).some(value => /\[object Object\]|"facets"|Verzicht auf Nachsaat und Pflegeumbruch|prohibition/.test(value)));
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
  assert.equal(empty.headers.length, 11);
  const one = live[0];
  const repeated = parse(measuresToCSV([one, {...one}], catalogue));
  assert.equal(repeated.rows.length, 1);
});
