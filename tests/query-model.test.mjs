/** Scientific query regressions execute real SQLite, not SQL string snapshots. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {createQueryState, createQueryBlock, compileQuery, compileEvidenceQuery, getQueryPresets,
  normalizeQueryState, queryOptions, QueryValidationError, renderSQL, suggestSQL, SQL_EXAMPLES} from '../web/js/query-model.js';
import {prepareCatalogue, filterMeasures} from '../web/js/model.js';
import {createDetailIndex} from '../web/js/detail-locator.js';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const PYTHON = process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
const PYTHON_RUN = `import json,sys,sqlite3
from tools.relational_projection import SCHEMA,open_projection_database
p=json.loads(sys.stdin.readline())
if p.get('actual'):
 with open('web/data/query-projection.json',encoding='utf-8') as f: payload=json.load(f)
 c=open_projection_database(payload)
else:
 c=sqlite3.connect(':memory:')
 for name,label,description,columns,conditions in SCHEMA:
  c.execute('CREATE TABLE '+name+' ('+columns+','+conditions+')')
 for name,rows in p['rows'].items():
  for row in rows:
   c.execute('INSERT INTO '+name+' ('+','.join(row)+') VALUES ('+','.join('?' for _ in row)+')',list(row.values()))
c.row_factory=sqlite3.Row
results=[]
for q in p['queries']:
 params={k.lstrip(':@$'):v for k,v in q.get('params',{}).items()}
 results.append([dict(r) for r in c.execute(q['sql'],params).fetchall()])
print(json.dumps(results,ensure_ascii=False))
`;
function execute(queries, rows = fixture(), actual = false) {
  const result = spawnSync(PYTHON, ['-c', PYTHON_RUN], {cwd: ROOT, input: JSON.stringify({queries, rows, actual}) + '\n', encoding: 'utf8', maxBuffer: 20 * 1024 * 1024, timeout: 30000});
  assert.equal(result.status, 0, result.stderr || String(result.error));
  return JSON.parse(result.stdout);
}
const state = (...groups) => createQueryState({groups});
const ids = rows => rows.map(r => r.measure_id);
const factBlock = overrides => ({kind: 'fact', action: 'fertilise', modality: 'prohibition', ...overrides});

function fixture() {
  const rows = {regions: [{id: 'BY', name: 'Bayern'}], periods: [{id: 'old', label: 'Alt', start_year: 2014, end_year: 2020}, {id: 'new', label: 'Neu', start_year: 2023, end_year: 2027}],
    measures: [], requirements: [], facts: [], fact_subjects: [], measure_facts: [], exceptions: [], exception_subjects: [], fact_sources: [],
    exception_sources: [], fact_positions: [], sources: [{id: 'main-source', document_id: 'doc-main', page: 1, quote: 'Hauptaussage'}, {id: 'exception-source', document_id: 'doc-extra', page: 4, quote: 'Ausnahme'}, {id: 'date-source', document_id: 'doc-date', page: 8, quote: 'Termin'}],
    documents: [{id: 'doc-main', title: 'Hauptquelle'}, {id: 'doc-extra', title: 'Anlage'}, {id: 'doc-date', title: 'Zeitangabe'}],
    measure_sources: [], measure_documents: [], measure_requirements: [], requirement_sources: [], payments: [], payment_sources: [], fact_links: [],
    assertions: [], measure_classes: [], classes: [], assertion_sources: [], land_use_codes: [], relations: [], relation_sources: []};
  function measure(id, extras = {}) { rows.measures.push({id, code: id, title: id, region: 'BY', period_id: 'old', edition: 'Fassung', program: 'P', family_id: id, status: 'extracted', ...extras}); }
  for (const id of ['direct', 'split', 'siblings', 'excluded', 'unreviewed', 'conditional', 'no_exception', 'linked', 'unlinked', 'wrong_target']) measure(id);
  function fact(mid, id, {action = 'fertilise', modality = 'prohibition', material = null, subject = id, indexable = 1, applicability = 'applicable', ...extra} = {}) {
    const requirement_id = 'r-' + mid;
    if (!rows.requirements.some(r => r.id === requirement_id)) {
      rows.requirements.push({id: requirement_id, text: 'Testauflage ' + mid});
      rows.measure_requirements.push({measure_id: mid, requirement_id, origin: 'measure', applicability: 'applicable'});
    }
    rows.facts.push({requirement_id, id, kind: 'action', modality, subject_label: id, indexable, mapping_status: 'mapped', exception_status: 'unreviewed', quote: 'Quote ' + id, ...extra});
    rows.fact_subjects.push({requirement_id, fact_id: id, subject_id: subject, member_index: 0, label: subject, action, material, mapping_status: 'mapped'});
    rows.measure_facts.push({measure_id: mid, requirement_id, fact_id: id, origin: 'measure', applicability, conditional: applicability === 'conditional' ? 1 : 0});
    rows.fact_sources.push({requirement_id, fact_id: id, source_id: 'main-source'});
    return {requirement_id, fact_id: id, subject_id: subject};
  }
  fact('direct', 'main', {material: 'organic'});
  fact('split', 'prohibition', {action: 'mow'}); fact('split', 'fertilise', {modality: 'permission'});
  fact('siblings', 'compound', {material: 'organic', subject: 'organic-part'});
  rows.fact_subjects.push({requirement_id: 'r-siblings', fact_id: 'compound', subject_id: 'mineral-part', member_index: 1, label: 'Mineralteil', action: 'apply_pesticides', material: 'mineral', mapping_status: 'mapped'});
  fact('excluded', 'main', {applicability: 'not_applicable'});
  fact('unreviewed', 'main', {indexable: 0});
  fact('conditional', 'main', {applicability: 'conditional'});
  fact('no_exception', 'main', {exception_status: 'reviewed_none'});
  for (const id of ['linked', 'unlinked', 'wrong_target']) {
    fact(id, 'activity', {action: 'mow', modality: 'obligation', applicability: id === 'wrong_target' ? 'not_applicable' : 'applicable'});
    fact(id, 'date', {action: null, modality: 'obligation', kind: 'date', dimension: 'date', value_text: '06-15', unit: 'date'});
    rows.fact_sources.push({requirement_id: 'r-' + id, fact_id: 'date', source_id: 'date-source'});
    if (id !== 'unlinked') rows.fact_links.push({requirement_id: 'r-' + id, source_fact_id: 'date', target_fact_id: 'activity', relation: 'time_constrains_action'});
  }
  for (const [mid, fid, target] of [['direct', 'main', 'main'], ['siblings', 'compound', 'mineral-part']]) {
    rows.exceptions.push({requirement_id: 'r-' + mid, fact_id: fid, id: 'lime-exception', label: 'Kalkung', origin: 'inline', conditional: 0, concept_role: 'action', concept_id: 'lime'});
    rows.exception_subjects.push({requirement_id: 'r-' + mid, fact_id: fid, exception_id: 'lime-exception', subject_id: target});
    rows.exception_sources.push({requirement_id: 'r-' + mid, fact_id: fid, exception_id: 'lime-exception', source_id: 'exception-source'});
  }
  rows.fact_positions.push({requirement_id: 'r-direct', fact_id: 'main', rule_id: 'alt', branch: 'body', path: '/body/args/0', alternative: 1, negated: 0});
  return rows;
}

test('The same fact and subject member must satisfy the whole scientific card', () => {
  const queries = [compileQuery(state(factBlock())), compileQuery(state(factBlock({material: 'mineral'}))),
    compileQuery(state(factBlock({material: 'organic'})))];
  const [base, mineral, organic] = execute(queries);
  assert.deepEqual(ids(base), ['conditional', 'direct', 'no_exception', 'siblings']);
  assert.deepEqual(ids(mineral), [], 'A mineral sibling or permission on another fact must not satisfy the ban.');
  assert.deepEqual(ids(organic), ['direct', 'siblings']);
});

test('Missing measure status remains visible; only explicit placeholder and external records are excluded', () => {
  const rows = fixture();
  delete rows.measures.find(m => m.id === 'direct').status;
  rows.measures.find(m => m.id === 'conditional').status = null;
  rows.measures.find(m => m.id === 'no_exception').status = '';
  rows.measures.find(m => m.id === 'split').status = 'placeholder';
  rows.measures.find(m => m.id === 'siblings').status = 'external';
  rows.measure_regions = rows.measures.map(m => ({measure_id: m.id, region: m.region}));
  const [all, bans, totals, banTotals] = execute([
    compileQuery(state()), compileQuery(state(factBlock())), SQL_EXAMPLES[0], SQL_EXAMPLES[1]
  ], rows);
  const live = rows.measures.filter(m => m.status !== 'placeholder' && m.status !== 'external');
  assert.deepEqual(ids(all).sort(), live.map(m => m.id).sort());
  assert.deepEqual(ids(bans), ['conditional', 'direct', 'no_exception']);
  assert.equal(totals[0].massnahmenfassungen, live.length);
  assert.equal(banTotals[0].massnahmen_mit_duengungsverbot, bans.length);
});

test('An exception is bound to its local subject and never becomes the main material', () => {
  const q = state(factBlock({exceptionRole: 'action', exceptionId: 'lime', exceptionMode: 'has'}));
  const [hits, evidence, noException] = execute([compileQuery(q), compileEvidenceQuery(q, 'direct'),
    compileQuery(state(factBlock({exceptionMode: 'reviewed_none'})))]);
  assert.deepEqual(ids(hits), ['direct'], 'The sibling-only liming exception is not an exception to organic fertilisation.');
  assert.deepEqual(JSON.parse(evidence[0].source_refs_json).sort(), ['exception-source', 'main-source']);
  assert.equal(evidence[0].alternative, 1);
  assert.equal(evidence[0].field_id, 'main');
  assert.deepEqual(ids(noException), ['no_exception'], 'An unreviewed empty exception list proves nothing.');
});

test('AND and OR operate between distinct statement cards, without joins multiplying measures', () => {
  const all = createQueryState({combine: 'all', groups: [{kind: 'fact', action: 'mow', modality: 'prohibition'}, {kind: 'fact', action: 'fertilise', modality: 'permission'}]});
  const any = createQueryState({...all, combine: 'any'});
  const [a, b] = execute([compileQuery(all), compileQuery(any)]);
  assert.deepEqual(ids(a), ['split']); assert.deepEqual(ids(b), ['split']);
  assert.equal(new Set(ids(b)).size, b.length);
});

test('Date and action combine only over an explicit time edge and both applicable facts', () => {
  const q = state({kind: 'fact', action: 'mow', modality: 'obligation', dateFrom: '06-01', dateTo: '06-30'});
  const [hits, evidence] = execute([compileQuery(q), compileEvidenceQuery(q, 'linked')]);
  assert.deepEqual(ids(hits), ['linked']);
  assert.equal(evidence[0].fact_id, 'date');
  assert.equal(evidence[0].label, 'activity');
  assert.ok(JSON.parse(evidence[0].source_refs_json).includes('date-source'));
  const rows = fixture(); rows.fact_links[0].relation = 'time_constrains_fact';
  assert.deepEqual(ids(execute([compileQuery(q)], rows)[0]), [], 'A time-to-quantity edge is not an action.');
});

test('A timed activity retains only its explicitly linked alternative and source-level rule positions', () => {
  const rows = fixture();
  rows.fact_positions.push({requirement_id: 'r-linked', fact_id: 'activity', rule_id: 'activity-choice', branch: 'args', path: '/args/0', alternative: 1, negated: 0});
  const q = state({kind: 'fact', action: 'mow', modality: 'obligation', dateFrom: '06-01', dateTo: '06-30', rulePosition: 'alternative'});
  const [hits, ev] = execute([compileQuery(q), compileEvidenceQuery(q, 'linked')], rows);
  assert.deepEqual(ids(hits), ['linked']);
  assert.equal(ev[0].fact_id, 'date'); assert.equal(ev[0].subject_fact_id, 'activity'); assert.equal(ev[0].alternative, 1);
  const body = state({kind: 'fact', action: 'mow', rulePosition: 'body'});
  assert.deepEqual(ids(execute([compileQuery(body)], rows)[0]), ['linked'], 'Top-level rule args are a rule body too.');
  rows.facts.find(f => f.requirement_id === 'r-no_exception' && f.id === 'main').modality = 'exception';
  const standalone = state({kind: 'fact', rulePosition: 'statement'});
  assert.ok(!ids(execute([compileQuery(standalone)], rows)[0]).includes('no_exception'), 'An unruled exception is not an ordinary standalone statement.');
});

test('Conditional exception badges reflect the selected exception without changing the main fact', () => {
  const rows = fixture(); rows.exceptions[0].conditional = 1;
  const exception = state(factBlock({exceptionRole: 'action', exceptionId: 'lime'}));
  const main = state(factBlock());
  const [selected, plain] = execute([compileEvidenceQuery(exception, 'direct'), compileEvidenceQuery(main, 'direct')], rows);
  assert.equal(selected[0].conditional, 1, 'The selected exception depends on its own source condition.');
  assert.equal(plain[0].conditional, 0, 'The unconditionally stated prohibition must remain unchanged.');
});

test('An excluded rule exception cannot supply an apparently positive exception', () => {
  const rows = fixture();
  rows.exceptions[0].exception_fact_id = 'unreviewed-exception';
  rows.facts.push({requirement_id: 'r-direct', id: 'unreviewed-exception', indexable: 0});
  rows.measure_facts.push({measure_id: 'direct', requirement_id: 'r-direct', fact_id: 'unreviewed-exception', applicability: 'applicable'});
  const q = state(factBlock({exceptionRole: 'action', exceptionId: 'lime'}));
  assert.deepEqual(execute([compileQuery(q)], rows)[0], []);
});

test('Payment cards separate base/variant amounts, caps and deductions by default', () => {
  const rows = fixture();
  rows.payments.push({id: 'base', measure_id: 'direct', label: 'Grundprämie', amount: 350, currency: 'EUR', unit: 'ha', basis: 'area', period: 'year', kind: 'base'},
    {id: 'cap', measure_id: 'split', label: 'Obergrenze', amount: 900, currency: 'EUR', unit: 'ha', basis: 'area', period: 'year', kind: 'cap'},
    {id: 'deduction', measure_id: 'siblings', label: 'Abzug', amount: 350, currency: 'EUR', unit: 'ha', basis: 'area', period: 'year', kind: 'deduction'},
    {id: 'animal', measure_id: 'conditional', label: 'Tier', amount: 350, currency: 'EUR', unit: 'animal', basis: 'animal', period: 'year', kind: 'base'});
  const base = state({kind: 'payment', min: '300', unit: 'ha', basis: 'area'});
  const all = state({...base.groups[0], paymentKind: 'all'});
  const [a, b] = execute([compileQuery(base), compileQuery(all)], rows);
  assert.deepEqual(ids(a), ['direct']); assert.deepEqual(ids(b), ['direct', 'siblings', 'split']);
});

test('Classification facets must match one assertion and their JSON field keeps the canonical prefix', () => {
  const rows = fixture();
  rows.classes.push({scheme: 'jrc', id: 'jrc:F14', label: 'Düngeverzicht'});
  rows.assertions.push({id: 'a1', scheme: 'jrc', class_id: 'jrc:F14', rationale: 'Beleg 1'}, {id: 'a2', scheme: 'jrc', class_id: 'jrc:F14', rationale: 'Beleg 2'});
  rows.measure_classes.push({measure_id: 'direct', assertion_id: 'a1', origin: 'measure', role: 'management', meaning: 'prohibition', applicability: 'applicable', conditional: 0},
    {measure_id: 'split', assertion_id: 'a1', origin: 'shared_rule', role: 'management', meaning: 'prohibition', applicability: 'applicable', conditional: 0},
    {measure_id: 'split', assertion_id: 'a2', origin: 'measure', role: 'input_origin', meaning: 'description', applicability: 'applicable', conditional: 0});
  rows.assertion_sources.push({assertion_id: 'a1', source_id: 'main-source'});
  const q = state({kind: 'classification', scheme: 'jrc', classId: 'jrc:F14', origin: 'measure', role: 'management'});
  const [hits, ev] = execute([compileQuery(q), compileEvidenceQuery(q, 'direct')], rows);
  assert.deepEqual(ids(hits), ['direct']); assert.equal(ev[0].field_id, 'classification-assertion:a1');
});

test('Nutzcodes distinguish eligibility, exclusion and mere mention in that same statement', () => {
  const rows = fixture();
  rows.land_use_codes.push({measure_id: 'direct', code: '451', applicability: 'applicable', role: 'eligible_land_use', meaning: 'eligibility'},
    {measure_id: 'split', code: '451', applicability: 'applicable', role: 'eligible_land_use', meaning: 'eligibility_exclusion'},
    {measure_id: 'siblings', code: '451', applicability: 'applicable', role: 'mention', meaning: 'description'});
  const reference = state({kind: 'usecode', code: '451', matchMode: 'reference'}), eligible = state({kind: 'usecode', code: '451', matchMode: 'eligible'});
  const [a, b] = execute([compileQuery(reference), compileQuery(eligible)], rows);
  assert.deepEqual(ids(a), ['direct', 'siblings', 'split']); assert.deepEqual(ids(b), ['direct']);
});

test('Supplement-only sources are discoverable and evidence stays in the chosen PDF', () => {
  const rows = fixture();
  rows.fact_sources.push({requirement_id: 'r-direct', fact_id: 'main', source_id: 'exception-source'});
  const q = state({kind: 'source', documentId: 'doc-extra'});
  const [hits, ev] = execute([compileQuery(q), compileEvidenceQuery(q, 'direct')], rows);
  assert.deepEqual(ids(hits), ['direct', 'siblings'], 'The sibling measure also has its own bound exception source in this PDF.');
  assert.equal(ev[0].field_id, 'main'); assert.deepEqual(JSON.parse(ev[0].source_refs_json), ['exception-source']);
});

test('Fact origin and chosen PDF stay bound to the exact assertion and exception', () => {
  const rows = fixture();
  rows.measure_facts.find(v => v.measure_id === 'conditional').origin = 'shared_rule';
  const own = state(factBlock({origin: 'measure'}));
  const wrong = state(factBlock({documentId: 'doc-extra'}));
  const exception = state(factBlock({exceptionRole: 'action', exceptionId: 'lime', documentId: 'doc-extra'}));
  const [ownRows, wrongRows, hits, evidence] = execute([compileQuery(own), compileQuery(wrong), compileQuery(exception), compileEvidenceQuery(exception, 'direct')], rows);
  assert.deepEqual(ids(ownRows), ['direct', 'no_exception', 'siblings']);
  assert.deepEqual(wrongRows, [], 'A PDF containing only a different exception is not the main fact source.');
  assert.deepEqual(ids(hits), ['direct']);
  assert.deepEqual(JSON.parse(evidence[0].source_refs_json), ['exception-source'], 'The PDF button must open the PDF that satisfied the card.');
});

test('Later-period absence uses a declared family and never identifies reused codes as a successor', () => {
  const rows = fixture();
  rows.measures = [
    {id: 'old-a', code: 'A1', title: 'A', region: 'BY', period_id: 'old', program: 'P', family_id: 'family-a', status: 'extracted'},
    {id: 'new-a', code: 'B4', title: 'A neu', region: 'BY', period_id: 'new', program: 'P', family_id: 'family-a'},
    {id: 'old-b', code: 'X1', title: 'B', region: 'BY', period_id: 'old', program: 'P', family_id: 'family-b', status: 'extracted'},
    {id: 'new-c', code: 'X1', title: 'C', region: 'BY', period_id: 'new', program: 'P', family_id: 'unrelated', status: 'extracted'},
  ];
  const q = compileQuery(state({kind: 'later_absence', laterPeriod: 'new'}));
  assert.deepEqual(ids(execute([q], rows)[0]), ['old-b'], 'A later edition with missing status still disproves absence.');
  assert.match(q.warnings.join(' '), /nicht abgeschafft/);
});

test('Unknown concepts, impossible dates and unit-free numeric comparisons fail visibly', () => {
  assert.throws(() => compileQuery(state({kind: 'fact', action: 'typo'}), {concepts: []}), QueryValidationError);
  assert.throws(() => compileQuery(state({kind: 'fact', dateFrom: '02-31'})), /gültigen Kalendertermin/);
  assert.throws(() => compileQuery(state({kind: 'fact', dateFrom: '2023-02-29'})), /gültigen Kalendertermin/);
  assert.doesNotThrow(() => compileQuery(state({kind: 'fact', dateFrom: '2024-02-29'})));
  assert.throws(() => compileQuery(state({kind: 'fact', quantityMin: '5'})), /Merkmal und Einheit/);
  assert.throws(() => normalizeQueryState({version: 77}), /Version|version/);
  assert.equal(createQueryState({groups: [{kind: 'payment', min: '3,5', unit: 'ha'}]}).groups[0].min, '3.5');
  assert.equal(createQueryBlock('payment').paymentKind, 'base_variant');
  assert.doesNotThrow(() => compileQuery(state({kind: 'payment', paymentPeriod: 'unspecified'})));
  const cleared = createQueryState({groups: [{kind: 'payment', paymentPeriod: '', paymentKind: ''}]});
  assert.equal(cleared.groups[0].paymentPeriod, '');
  assert.ok(!compileQuery(cleared).sql.includes('pay.period ='));
  assert.ok(!compileQuery(cleared).sql.includes('pay.kind IN'));
});

test('SQL presentation quotes values and never replaces parameters inside comments or strings', () => {
  const q = compileQuery(createQueryState({program: "x' OR 1=1 --"}));
  assert.ok(!q.sql.includes("x' OR"));
  assert.ok(q.displaySQL.includes("'x'' OR 1=1 --'"));
  assert.equal(renderSQL("SELECT ':p1' AS literal, :p1 -- :p1\n", {':p1': "a'b"}), "SELECT ':p1' AS literal, 'a''b' -- :p1\n");
});

test('SQL assistance respects the current clause, alias and role-local concept values', () => {
  const dictionary = [{name: 'measures', label: 'Maßnahmen', columns: [{name: 'id'}, {name: 'code'}, {name: 'title'}]},
    {name: 'fact_subjects', label: 'Bezüge', columns: [{name: 'action'}, {name: 'material'}]},
    {name: 'land_use_codes', label: 'Nutzcodes', columns: [{name: 'code'}]}];
  const facets = {concepts: [{role: 'action', id: 'fertilise', label: 'Düngen', aliases: ['Düngung']}], landUseCodes: [{id: '451', label: '451'}]};
  let sql = 'SELECT * FROM ';
  assert.ok(suggestSQL(sql, sql.length, dictionary).options.some(v => v.insertText === 'measures '));
  sql = 'SELECT * FROM measures m WHERE m.';
  assert.deepEqual(suggestSQL(sql, sql.length, dictionary).options.map(v => v.label), ['id', 'code', 'title']);
  sql = 'SELECT * FROM measures m WHERE m.code ';
  assert.ok(suggestSQL(sql, sql.length, dictionary).options.some(v => v.insertText === '= '));
  sql = "SELECT * FROM fact_subjects fs WHERE fs.action = 'Düng";
  const result = suggestSQL(sql, sql.length, dictionary, facets);
  assert.equal(result.options[0].insertText, "'fertilise'");
  assert.equal(sql.slice(0, result.from) + result.options[0].insertText, "SELECT * FROM fact_subjects fs WHERE fs.action = 'fertilise'");
  sql = "SELECT * FROM measures m WHERE m.code = '";
  assert.ok(!suggestSQL(sql, sql.length, dictionary, facets).options.some(v => v.insertText === "'451'"));
  sql = "SELECT * FROM land_use_codes lc WHERE lc.code = '";
  assert.ok(suggestSQL(sql, sql.length, dictionary, facets).options.some(v => v.insertText === "'451'"));
  sql = 'SELECT * FROM measures -- WHERE';
  assert.deepEqual(suggestSQL(sql, sql.length, dictionary, facets).options, []);
});

test('Every example executes against the current projection; actual matching sources resolve to canonical JSON', () => {
  const payload = JSON.parse(fs.readFileSync(new URL('../web/data/query-projection.json', import.meta.url), 'utf8'));
  const presets = getQueryPresets(payload.facets);
  const queries = presets.map(p => compileQuery(p.state, payload.facets));
  const results = execute([...queries, ...SQL_EXAMPLES], {}, true);
  assert.ok(results.slice(0, presets.length).every(rows => rows.length > 0), 'Starter cards are grounded in current data.');
  const raw = JSON.parse(fs.readFileSync(new URL('../web/data/catalog.json', import.meta.url), 'utf8'));
  const model = prepareCatalogue(raw), index = createDetailIndex(model);
  const expected = filterMeasures(model.measures, {rules: [{action: 'fertilise', modality: 'prohibition'}]}).map(m => m.id).sort();
  assert.deepEqual(ids(results[0]).sort(), expected, 'Existing and relational statement searches agree.');
  const classOption = queryOptions('classId', payload.facets, {scheme: 'jrc'}).find(v => v.id === 'jrc:F14');
  assert.ok(classOption);
  const classState = state({kind: 'classification', scheme: 'jrc', classId: classOption.id});
  const classRows = execute([compileQuery(classState, payload.facets)], {}, true)[0];
  const examples = [0, 1, 3, 5, 6].map(i => ({q: presets[i].state, mid: results[i][0].measure_id}));
  examples.push({q: classState, mid: classRows[0].measure_id});
  const evidence = execute(examples.map(v => compileEvidenceQuery(v.q, v.mid, payload.facets)), {}, true);
  for (const [i, rows] of evidence.entries()) {
    assert.ok(rows.length, presets[i]?.id);
    for (const row of rows) if (row.field_id) {
      const descriptor = index.get(examples[i].mid, row.field_id);
      assert.ok(descriptor, `${examples[i].mid}: ${row.field_id} must resolve without a fallback to an unrelated claim.`);
    }
  }
});

test('Canonical successor direction is newer from to older to and inferred status remains visible', () => {
  const payload = JSON.parse(fs.readFileSync(new URL('../web/data/query-projection.json', import.meta.url), 'utf8'));
  const canonical = JSON.parse(fs.readFileSync(new URL('../data/relations.json', import.meta.url), 'utf8'));
  const edge = canonical.find(r => r.type === 'successor' && r.from === 'by-2023-g31' && r.to === 'by-2007-g31-2012');
  assert.ok(edge, 'The regression is grounded in an actual canonical relationship.');
  const outgoing = state({kind: 'successor', type: 'successor', direction: 'outgoing'});
  const incoming = state({kind: 'successor', type: 'successor', direction: 'incoming'});
  const outQuery = compileQuery(outgoing, payload.facets), inQuery = compileQuery(incoming, payload.facets);
  const [outRows, inRows, evidence] = execute([outQuery, inQuery, compileEvidenceQuery(outgoing, edge.from, payload.facets)], {}, true);
  assert.ok(ids(outRows).includes(edge.from)); assert.ok(ids(inRows).includes(edge.to));
  assert.match(outQuery.summary, /neuere Fassung mit gespeichertem Vorgänger/);
  assert.match(inQuery.summary, /ältere Fassung mit gespeichertem Nachfolger/);
  const exact = evidence.find(r => r.field_id === edge.id);
  assert.equal(exact.relation_status, edge.status);
  assert.ok(exact.reason.includes(edge.status));
  assert.match(exact.reason, /Gespeicherte Beziehung/);
  assert.doesNotMatch(inQuery.summary, /Belegte Beziehung/);
  assert.equal(getQueryPresets(payload.facets).find(p => p.id === 'successors').state.groups[0].direction, 'incoming');
});
