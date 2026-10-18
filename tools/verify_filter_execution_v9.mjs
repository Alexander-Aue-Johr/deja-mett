#!/usr/bin/env node
/** All 28 codes: execute actual app handlers using real, UI-valid query batches. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {matchingRequirements, normalizeRule, animalMatches, requirementScope} from '../web/js/model.js';
import {createFilterHarness} from '../tests/helpers/filter-harness.mjs';

const args = process.argv.slice(2);
const value = (key, fallback) => args.includes(key) ? args[args.indexOf(key) + 1] : fallback;
const baseURL = value('--url', 'http://127.0.0.1:8789/'), stage = value('--stage', 'final');
if (!['initial', 'final'].includes(stage)) throw new Error('Use --stage initial or --stage final.');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const target = path.join(root, 'docs', 'audit_v9');fs.mkdirSync(target, {recursive: true});
const land = JSON.parse(fs.readFileSync(path.join(target, 'land_ui_queries.json'), 'utf8')).categories;
const h = await createFilterHarness({baseURL});
const union = (...sets) => [...new Set(sets.flat())].sort();
const animalProbes = {
  SHGT: ['goat', 'sheep'], SHEP: ['sheep'], GOAT: ['goat'], CATT: ['cattle'],
  EUQI: ['horse', 'donkey'], BUFF: ['water_buffalo'], DCOW: ['dairy_cow'],
  OCAT: ['suckler_cow', 'water_buffalo'], PIGS: ['pig'], HENS: ['laying_hen'],
  OPOU: ['broiler', 'turkey', 'goose', 'duck', 'ostrich'],
  OANI: ['horse', 'donkey', 'camel', 'fish', 'bee'],
  ANIT: ['sheep', 'goat', 'cattle', 'horse', 'donkey', 'water_buffalo', 'camel', 'fish', 'bee', 'pig'],
};
function snapshot(render = true) {
  const result = {state: h.state(), hash: h.hash(), ids: h.ids()};
  if (render) {result.rendered_ids = h.renderedIds();assert.deepEqual(result.ids, result.rendered_ids);}
  return result;
}
const unfiltered = snapshot();
function cleanReset() {
  h.reset();const reset = snapshot(false);
  assert.deepEqual(reset.ids, unfiltered.ids, 'Reset must restore the complete unfiltered set.');
  assert.equal(reset.hash, '#measures');assert.deepEqual(reset.state.rules, []);assert.deepEqual(reset.state.classFacets, {});
  for (const schema of ['capri', 'jrc', 'jrc_csp']) assert.equal(reset.state[schema], '');
  return reset;
}
function evidence(mid, animals = []) {
  const m = h.catalogue.byId.get(mid), rules = animals.map(animal => normalizeRule({animal}));
  const requirements = new Map(rules.flatMap(rule => matchingRequirements(m, rule)).map(req => [req.id, req]));
  return {
    id: mid, code: m.code, title: m.title, region: m.region, period_id: m.period_id,
    metadata: animals.length ? {animal_types: m.animal_types || [], animal_source_refs: m.animal_source_refs || {}} : undefined,
    matching_requirements: animals.length ? [...requirements.values()].map(req => ({
      id: req.id, text: req.text, source_refs: req.source_refs || [], scope: requirementScope(m, req).scope,
      is_measure_metadata_fallback: req.id === mid + '-animal-facet',
      facts: (req.structured?.facts || []).filter(f => rules.some(r => animalMatches(f, r.animal))).map(f => ({
        id: f.id, subject: f.subject?.label, modality: f.modality, operator: f.operator,
        animal_types: f.animal_types || [], applies_to: f.applies_to || {}, evidence: f.evidence || {},
      })),
    })) : undefined,
  };
}
const comparisons = [];
for (const scheme of ['jrc_csp', 'capri']) {
  for (const definition of h.catalogue.vocabularies[scheme]) {
    const code = definition.code, classId = definition.id, animalInputs = animalProbes[code];
    const landProbe = animalInputs ? null : land[code];
    if (!animalInputs && !landProbe) throw new Error('Missing explicit comparison probe for ' + classId);
    cleanReset();
    const availableAnimals = animalInputs ? h.availableAnimals() : [];
    const selectedAnimals = (animalInputs || []).filter(animal => availableAnimals.includes(normalizeRule({animal}).animal));
    const omittedAnimals = (animalInputs || []).filter(animal => !selectedAnimals.includes(animal));
    const originalBatches = animalInputs
      ? (selectedAnimals.length ? [{id: code.toLowerCase() + '-animals', filters: {rules: selectedAnimals.map((animal, index) => ({animal, connector: index ? 'or' : 'and'}))}}] : [])
      : landProbe.batches;
    const batches = [];
    for (const inputBatch of originalBatches) {
      cleanReset();
      assert.ok(inputBatch.filters.rules.length <= 20, 'Every actual UI state obeys the 20-condition limit.');
      const steps = inputBatch.filters.rules.map(rule => h.addRule(rule, {skipUnavailable: stage === 'final'}));
      const empty = !h.state().rules.length;
      const query = empty ? {state: h.state(), hash: h.hash(), ids: [], rendered_ids: [],
        empty_data_probe: true, reason: 'All original alternatives became unavailable; no unrestricted query was counted.'} : snapshot();
      const restored = h.readFilters(new URLSearchParams(query.hash.split('?')[1] || ''));
      assert.deepEqual(restored.rules, query.state.rules, 'URL readFilters preserves every executed condition.');
      assert.ok(query.state.rules.length <= 20);
      if (stage === 'initial' && inputBatch.expected_ids) assert.deepEqual(query.ids, inputBatch.expected_ids, inputBatch.id + ': independently inventoried IDs');
      batches.push({id: inputBatch.id, requested_filters: inputBatch.filters, actual_steps: steps, query});
    }
    const sourceIds = union(...batches.map(batch => batch.query.ids));
    if (stage === 'initial' && landProbe) assert.deepEqual(sourceIds, landProbe.expected_union_ids, code + ': source-inventory union');
    const reset = cleanReset();
    h.change('filter', scheme, classId);
    const classificationQuery = snapshot();
    assert.deepEqual(classificationQuery.state.rules, []);
    const A = new Set(sourceIds), B = new Set(classificationQuery.ids);
    const common = sourceIds.filter(id => B.has(id));
    const onlySource = sourceIds.filter(id => !B.has(id)), onlyClass = classificationQuery.ids.filter(id => !A.has(id));
    const emptyProbe = originalBatches.length === 0;
    if (emptyProbe) assert.equal(classificationQuery.ids.length, 0, 'A presently unfilled category has no invented matches: ' + classId);
    comparisons.push({
      id: scheme + '-' + code.toLowerCase(), scheme, code: classId, short_code: code, label: definition.label,
      probe_kind: animalInputs ? 'animal_species' : 'land_subject_inventory',
      execution: emptyProbe ? 'empty_data_probe' : batches.length > 1 ? 'union_of_ui_valid_batches' : 'single_ui_query',
      original_animal_values: animalInputs, selected_animal_values: animalInputs ? selectedAnimals : undefined,
      unavailable_animal_values: animalInputs ? omittedAnimals : undefined,
      available_animal_dropdown_values: animalInputs ? availableAnimals : undefined,
      empty_data_probe: emptyProbe, batches, reset, classification_query: classificationQuery,
      source_query: {ids: sourceIds, rendered_ids: union(...batches.map(batch => batch.query.rendered_ids))},
      counts: {source: A.size, classification: B.size, common: common.length, only_source: onlySource.length, only_classification: onlyClass.length},
      common_ids: common, only_source_ids: onlySource, only_classification_ids: onlyClass,
      differing_measures: [...onlySource.map(id => ({side: 'source_only', ...evidence(id, animalInputs)})),
        ...onlyClass.map(id => ({side: 'classification_only', ...evidence(id, animalInputs)}))],
    });
    console.log(JSON.stringify({stage, scheme, code, source: A.size, classification: B.size, common: common.length, batches: batches.length}));
  }
}
assert.equal(comparisons.length, 28);
const independentPath = path.join(target, stage === 'initial' ? 'comparison_before.json' : 'comparison_after.json');
let independentVerification = null;
if (fs.existsSync(independentPath)) {
  const independentBytes = fs.readFileSync(independentPath), independent = JSON.parse(independentBytes);
  const entries = new Map(independent.results.map(row => [row.scheme + ':' + row.code, row]));
  assert.equal(entries.size, comparisons.length);
  for (const actual of comparisons) {
    const expected = entries.get(actual.scheme + ':' + actual.short_code);
    assert.ok(expected, actual.code);
    assert.deepEqual(actual.source_query.ids, expected.condition_ids, actual.code + ': independent source-filter inventory');
    assert.deepEqual(actual.classification_query.ids, expected.classification_ids, actual.code + ': independent classification inventory');
  }
  const deliveredRequirements = h.delivered.find(file => file.url.endsWith('/data/canonical/requirements.json'));
  if (deliveredRequirements) assert.equal(deliveredRequirements.sha256, independent.requirements_sha256, 'Both comparisons refer to exactly the same requirement bytes.');
  independentVerification = {file: path.relative(root, independentPath),
    sha256: crypto.createHash('sha256').update(independentBytes).digest('hex'),
    categories: entries.size, every_source_and_classification_id_equal: true};
}
const report = {
  stage, run_utc: new Date().toISOString(), method: 'original_app_boot_and_event_handlers_with_explicit_DOM_fixture',
  native_browser_used: false,
  description: 'app.js und Katalog stammen vom gestarteten lokalen HTTP-Server. Original-boot, Change-, Add-, OR-, Reset- und Seitenwechsel-Handler wurden ausgeführt. Alle IDs nichtleerer Abfragen wurden zusätzlich aus sämtlichen vom App-Code erzeugten Ergebnisseiten gelesen. DOM und PDF-Workspace sind Test-Fixtures; keine Aussage zur nativen Browserdarstellung. Jede Auswahl verwendet eine tatsächlich angebotene Dropdownoption. Breite Inventuren sind Vereinigungen getrennter UI-Zustände mit jeweils höchstens 20 Bedingungen. Leere Kategorien erzeugen keine fiktiven UI-Auswahlen.',
  server_url: baseURL, delivered_files: h.delivered, total_visible_measures: unfiltered.ids.length,
  no_persisting_reset_filter_state: true, category_count: comparisons.length,
  independent_result_verification: independentVerification,
  executed_nonempty_batch_count: comparisons.reduce((sum, item) => sum + item.batches.filter(batch => !batch.query.empty_data_probe).length, 0),
  comparisons,
};
const filename = 'filter_execution_review_' + (stage === 'initial' ? 'initial' : 'final');
const output = path.join(target, filename + '.json');
if (stage === 'initial' && fs.existsSync(output)) {
  const prior = JSON.parse(fs.readFileSync(output, 'utf8'));
  if (prior.comparisons.length < 28) fs.writeFileSync(path.join(target, 'filter_execution_review_animals_initial.json'), JSON.stringify(prior, null, 2) + '\n');
}
fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
const table = comparisons.map(c => `| ${c.scheme === 'capri' ? 'CAPRI' : 'JRC-CSP'} ${c.short_code} | ${c.counts.source} | ${c.counts.classification} | ${c.counts.common} | ${c.counts.only_source} | ${c.counts.only_classification} | ${c.batches.length} |`).join('\n');
fs.writeFileSync(path.join(target, filename + '.md'),
  `# Technische Filterprüfung (${stage})\n\n${report.description}\n\n` +
  `**Ergebnis:** Alle 28 Kategorien geprüft. Zurücksetzen entfernt Regeln, Codes und Facetten vollständig. Die Listenunterschiede entstehen in diesen Läufen durch Daten/Zuordnungssemantik; es blieb kein vorheriger Filterzustand aktiv.\n\n` +
  `| Vergleich | Detailfilter | Klasse | Gemeinsam | Nur Detailfilter | Nur Klasse | UI-Teilabfragen |\n|---|---:|---:|---:|---:|---:|---:|\n${table}\n\n` +
  `Die JSON-Datei enthält sämtliche Zustände, URLs, IDs, tatsächlich ausgewählten Dropdownwerte und alle Teilabfragen. Eine Inventur mit mehreren Teilabfragen ist ausdrücklich keine einzelne UI-Abfrage. Nicht mehr vorhandene Originalalternativen werden im Nachherlauf als leere Teilmenge protokolliert und niemals durch eine unbeschränkte Suche ersetzt. Bei leeren Datenproben wurden nur der leere Codefilter und die Abwesenheit passender Detailoptionen geprüft.\n\n` +
  `## Grenzen der Vergleichbarkeit\n\n` +
  `Tierarten und Landbezüge können auch in Verboten, Ausnahmen, allgemeinen Regeln oder als begünstigte Arten vorkommen. Eine Flächen-/Tierklassifikation darf daraus keine unbelegte positive Hauptpraxis machen. Die fachliche Bewertung einzelner Unterschiede steht im Korrekturbericht.\n\n` +
  `## Reproduktion\n\n${stage === 'initial' ? 'Dieser Vorherlauf verwendete den unveränderten V8-Katalog. Sein vollständiger Zustand lässt sich aus dem überprüften Änderungsledger rückwärts rekonstruieren. Der folgende Befehl prüft den aktuell gelieferten V9-Stand:\n\n' : ''}~~~bash\npython tools/run_filter_execution_v9.py --stage final\n~~~\n`);
console.log(JSON.stringify({stage, category_count: comparisons.length, report: path.relative(root, output)}));
