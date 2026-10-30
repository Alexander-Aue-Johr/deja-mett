import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = process.env.DEJAMETT_TEST_ROOT || path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const requirementsFile = process.env.MV_DGL_REQUIREMENTS_FILE || path.join(root, 'data/requirements.json');
const requirements = new Map(JSON.parse(fs.readFileSync(requirementsFile, 'utf8')).map(r => [r.id, r]));
const {valueSatisfies, pairState, calculateCombination} = await import(pathToFileURL(path.join(root, 'web/js/model.js')));
const fact = (tag, name) => {
  const source = requirements.get(`req-mv-dgl-${tag}-2026`).structured.facts.find(f => f.subject.id === name);
  return {...source, dimension: source.dimension || source.kind};
};

// Directive 6.2.4.6 (p. 8), 6.3.4 (p. 9), 6.4.2 (p. 10), 6.5.6 (p. 12).
// A match is a date satisfying the recorded restriction, not an approval decision.
test('MV care and wildlife-damage repair windows exclude both boundary days', () => {
  for (const [tag, name, first, last, before, after] of [
    ['6-2-4-6', 'care-window', '03-01', '09-30', '02-28', '10-01'],
    ['6-3-4', 'care-window', '03-15', '07-15', '03-14', '07-16'],
    ['6-4-2', 'repair-window-exclusion', '03-15', '07-15', '03-14', '07-16'],
    ['6-5-6', 'repair-window-exclusion', '03-15', '07-15', '03-14', '07-16'],
    ['6-6-inherits-6-3-4', 'care-window', '03-15', '07-15', '03-14', '07-16'],
    ['6-6-inherits-6-5-6', 'repair-window-exclusion', '03-15', '07-15', '03-14', '07-16'],
  ]) {
    const f = fact(tag, name);
    assert.equal(f.predicate_role, 'prohibited_window', tag);
    for (const date of [first, last]) assert.equal(valueSatisfies(f, date), false, `${tag}: ${date}`);
    for (const date of [before, after]) assert.equal(valueSatisfies(f, date), true, `${tag}: ${date}`);
    assert.equal(valueSatisfies(f, first, 'date', 'threshold_eq'), true, tag);
  }
});

test('MV late-mowing permissions retain strict July 15 versus inclusive August 31', () => {
  for (const prefix of ['', '6-6-inherits-']) {
    const july = fact(`${prefix}6-5-4`, 'strict-start');
    assert.equal(valueSatisfies(july, '07-15'), false);
    assert.equal(valueSatisfies(july, '07-16'), true);
    const august = fact(`${prefix}6-3-1`, 'aftermow-start');
    assert.equal(valueSatisfies(august, '08-30'), false);
    assert.equal(valueSatisfies(august, '08-31'), true);
  }
});

test('MV mowing window remains positive and includes June 15 and August 31', () => {
  const f = fact('6-4-4', 'mow-window');
  assert.equal(valueSatisfies(f, '06-14'), false);
  assert.equal(valueSatisfies(f, '06-15'), true);
  assert.equal(valueSatisfies(f, '08-31'), true);
  assert.equal(valueSatisfies(f, '09-01'), false);
});

test('MV FAQ excludes the FP 525 area without extending that FAQ to FP 526', () => {
  const relations = JSON.parse(fs.readFileSync(path.join(root, 'data/relations.json'), 'utf8'));
  const faqRelations = relations.filter(r => r.id.startsWith('rel-mv-dgl-') && r.to === 'by-2023-oer1d-reference');
  assert.equal(faqRelations.length, 1);
  const relation = faqRelations[0];
  assert.equal(relation.from, 'mv-2023-dgl-6-2-2026');
  assert.equal(relation.scope, 'same_area');
  assert.ok(relation.source_refs.includes('a-mv-76b1b4f3d6653f4af8'));
  assert.equal(pairState([relation]), 'no');
  const result = calculateCombination(relation, null, null);
  assert.equal(result.kind, 'blocked');
  assert.equal(Object.hasOwn(result, 'amount'), false);
});

test('MV organic participation leaves the same-area decision and combined payment undetermined', () => {
  const relations = JSON.parse(fs.readFileSync(path.join(root, 'data/relations.json'), 'utf8'));
  const organic = relations.filter(r => r.id.startsWith('rel-mv-dgl-') && r.target_external?.code === 'FP 528');
  assert.deepEqual(organic.map(r => r.from).sort(), [2, 3, 4, 5, 6, 7, 8].map(n => `mv-2023-dgl-6-${n}-2026`));
  const samplePayment = {id: 'test-payment', amount: 220, currency: 'EUR', unit: 'ha', period: 'year'};
  for (const relation of organic) {
    assert.equal(relation.scope, 'same_operation');
    assert.equal(relation.conditional, true);
    assert.equal(relation.to, null);
    assert.equal(relation.target_external.region, 'MV');
    assert.ok(relation.source_refs.includes('a-mv-4ad764db6f5b950f87'));
    assert.ok(relation.source_refs.includes('a-mv-e1f531172f4eb316da'));
    assert.equal(pairState([relation]), 'conditional');
    const result = calculateCombination(relation, samplePayment, samplePayment);
    assert.equal(result.kind, 'unknown');
    assert.equal(Object.hasOwn(result, 'amount'), false);
    assert.equal(Object.hasOwn(relation.combination, 'adjustment'), false);
  }
});
